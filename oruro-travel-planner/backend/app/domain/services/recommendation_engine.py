"""
Motor de recomendación / generador de itinerarios.

Reglas de negocio:
- Funciona 100% sin IA (determinístico, basado en puntuación).
- No coloca un lugar fuera de su horario de atención.
- No coloca horarios imposibles (fin de un item > inicio del siguiente,
  o fuera del rango hora_inicio/hora_fin indicado por el usuario).
- Prioriza lugares cercanos entre sí cuando hay alternativas con score similar,
  para evitar saltos largos innecesarios entre actividades consecutivas.
- No supera el presupuesto indicado por el usuario salvo que no exista
  ninguna alternativa disponible (en ese caso se documenta en el resultado).

Esta clase es dominio puro: no importa Flask ni SQLAlchemy. Recibe y
devuelve solo objetos de dominio / estructuras simples.
"""
import math
from dataclasses import dataclass
from datetime import date, time, datetime, timedelta
from typing import List, Optional

from app.domain.entities.place import Place
from app.domain.entities.itinerary import Itinerary, ItineraryItem


EARTH_RADIUS_KM = 6371.0

# Categorías -> slugs de interés que puede enviar el usuario desde Flutter
INTEREST_CATEGORY_MAP = {
    "cultura": ["cultura", "museo", "centro_cultural"],
    "historia": ["historia", "monumento", "museo"],
    "naturaleza": ["naturaleza", "mirador", "parque"],
    "gastronomia": ["gastronomia", "restaurante", "mercado"],
    "carnaval": ["carnaval", "folklore", "evento"],
    "compras": ["compras", "mercado", "artesania"],
    "aventura": ["aventura", "naturaleza", "deporte"],
    "descanso": ["descanso", "spa", "parque"],
}

LUNCH_WINDOW = (time(12, 0), time(14, 30))
LUNCH_DURATION_MIN = 60


@dataclass
class PlannerRequest:
    user_id: int
    days: int
    start_date: date
    start_time: time
    end_time: time
    budget_bob: float
    interests: List[str]
    tourism_type: Optional[str]
    origin_lat: Optional[float] = None
    origin_lng: Optional[float] = None


@dataclass
class PlannerWarning:
    day: int
    message: str


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


class RecommendationEngine:
    """Genera un itinerario determinístico a partir de una lista de lugares
    candidatos y las preferencias del usuario."""

    def __init__(self, places: List[Place]):
        self.places = places

    def _score(self, place: Place, interests: List[str], category_slugs_by_id: dict) -> float:
        score = place.rating_avg * 2.0
        place_slugs = {category_slugs_by_id.get(cid, "") for cid in place.category_ids}
        for interest in interests:
            wanted = set(INTEREST_CATEGORY_MAP.get(interest, [interest]))
            if wanted & place_slugs:
                score += 5.0
        if place.rating_count > 0:
            score += min(place.rating_count / 20.0, 3.0)
        return score

    def generate(
        self,
        request: PlannerRequest,
        category_slugs_by_id: dict,
    ) -> (Itinerary, List[PlannerWarning]):
        warnings: List[PlannerWarning] = []
        candidates = sorted(
            self.places,
            key=lambda p: self._score(p, request.interests, category_slugs_by_id),
            reverse=True,
        )

        used_place_ids: set = set()
        items: List[ItineraryItem] = []
        remaining_budget = request.budget_bob

        for day_number in range(1, request.days + 1):
            cursor = datetime.combine(request.start_date, request.start_time)
            day_end = datetime.combine(request.start_date, request.end_time)
            order_index = 0
            last_place: Optional[Place] = None
            lunch_placed = False

            day_pool = [p for p in candidates if p.id not in used_place_ids]

            while cursor < day_end and day_pool:
                # Insertar almuerzo si corresponde y aún no se colocó.
                if (
                    not lunch_placed
                    and LUNCH_WINDOW[0] <= cursor.time() <= LUNCH_WINDOW[1]
                ):
                    lunch_end = cursor + timedelta(minutes=LUNCH_DURATION_MIN)
                    if lunch_end.time() <= request.end_time:
                        items.append(
                            ItineraryItem(
                                id=None,
                                place_id=-1,  # -1 = bloque genérico "almuerzo", sin lugar fijo
                                day_number=day_number,
                                start_time=cursor.time(),
                                end_time=lunch_end.time(),
                                order_index=order_index,
                                notes="Almuerzo",
                            )
                        )
                        cursor = lunch_end
                        order_index += 1
                        lunch_placed = True
                        continue

                # Elegir siguiente lugar: preferimos cercanía al último lugar
                # visitado cuando hay varias opciones con score parecido.
                next_place = self._pick_next(day_pool, last_place)
                if next_place is None:
                    break

                if next_place.price_bob > remaining_budget:
                    day_pool = [p for p in day_pool if p.id != next_place.id]
                    warnings.append(
                        PlannerWarning(
                            day=day_number,
                            message=(
                                f"'{next_place.name}' se excluyó por superar el "
                                f"presupuesto restante (Bs. {remaining_budget:.2f})."
                            ),
                        )
                    )
                    continue

                visit_minutes = next_place.average_visit_minutes
                item_end = cursor + timedelta(minutes=visit_minutes)

                if item_end > day_end:
                    day_pool = [p for p in day_pool if p.id != next_place.id]
                    continue

                if not next_place.is_open_at(cursor.time()) or not next_place.is_open_at(
                    item_end.time()
                ):
                    day_pool = [p for p in day_pool if p.id != next_place.id]
                    warnings.append(
                        PlannerWarning(
                            day=day_number,
                            message=(
                                f"'{next_place.name}' se excluyó: fuera de su horario "
                                f"de atención en el horario propuesto."
                            ),
                        )
                    )
                    continue

                items.append(
                    ItineraryItem(
                        id=None,
                        place_id=next_place.id,
                        day_number=day_number,
                        start_time=cursor.time(),
                        end_time=item_end.time(),
                        order_index=order_index,
                        notes=None,
                    )
                )
                remaining_budget -= next_place.price_bob
                used_place_ids.add(next_place.id)
                day_pool = [p for p in day_pool if p.id != next_place.id]
                last_place = next_place
                cursor = item_end + timedelta(minutes=15)  # traslado/buffer
                order_index += 1

            if order_index == 0:
                warnings.append(
                    PlannerWarning(
                        day=day_number,
                        message="No se encontraron lugares disponibles para este día "
                        "dentro del presupuesto y horario indicados.",
                    )
                )

        itinerary = Itinerary(
            id=None,
            user_id=request.user_id,
            title=f"Viaje a Oruro - {request.days} día(s)",
            start_date=request.start_date,
            days=request.days,
            budget_bob=request.budget_bob,
            interests=request.interests,
            tourism_type=request.tourism_type,
            items=items,
        )
        return itinerary, warnings

    def _pick_next(self, pool: List[Place], last_place: Optional[Place]) -> Optional[Place]:
        if not pool:
            return None
        if last_place is None:
            return pool[0]

        # De los 3 mejores por score (ya viene ordenado por score desc dentro
        # del pool porque se filtró de `candidates`), elegimos el más cercano
        # al último lugar visitado para evitar trayectos largos innecesarios.
        top_candidates = pool[:3]
        best = min(
            top_candidates,
            key=lambda p: haversine_km(
                last_place.latitude, last_place.longitude, p.latitude, p.longitude
            ),
        )
        return best
