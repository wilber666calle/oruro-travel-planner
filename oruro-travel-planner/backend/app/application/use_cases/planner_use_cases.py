"""Casos de uso del Travel Planner: generar, guardar, consultar itinerarios."""
from datetime import date, time
from typing import List, Optional

from app.domain.repositories.place_repository import PlaceRepository
from app.domain.repositories.itinerary_repository import ItineraryRepository
from app.domain.services.recommendation_engine import (
    RecommendationEngine,
    PlannerRequest,
)
from app.infrastructure.ai.ai_service import AIService


class GenerateItineraryUseCase:
    """Orquesta: dominio (motor determinístico) + IA opcional (explicaciones)."""

    def __init__(
        self,
        place_repository: PlaceRepository,
        category_slugs_by_id: dict,
        ai_service: Optional[AIService] = None,
    ):
        self.place_repository = place_repository
        self.category_slugs_by_id = category_slugs_by_id
        self.ai_service = ai_service

    def execute(
        self,
        user_id: int,
        days: int,
        start_date: date,
        start_time: time,
        end_time: time,
        budget_bob: float,
        interests: List[str],
        tourism_type: Optional[str],
        use_ai_explanations: bool = False,
    ) -> dict:
        places = self.place_repository.list_all()
        engine = RecommendationEngine(places)

        request = PlannerRequest(
            user_id=user_id,
            days=days,
            start_date=start_date,
            start_time=start_time,
            end_time=end_time,
            budget_bob=budget_bob,
            interests=interests,
            tourism_type=tourism_type,
        )

        itinerary, warnings = engine.generate(request, self.category_slugs_by_id)

        ai_explanation = None
        if use_ai_explanations and self.ai_service and self.ai_service.is_configured():
            place_names = [
                p.name for p in places if p.id in {i.place_id for i in itinerary.items}
            ]
            ai_explanation = self.ai_service.explain_itinerary(place_names, interests)

        return {
            "itinerary": itinerary,
            "warnings": [{"day": w.day, "message": w.message} for w in warnings],
            "ai_explanation": ai_explanation,
            "ai_used": ai_explanation is not None,
        }


class SaveItineraryUseCase:
    def __init__(self, itinerary_repository: ItineraryRepository):
        self.itinerary_repository = itinerary_repository

    def execute(self, itinerary) -> dict:
        saved = self.itinerary_repository.save(itinerary)
        return saved


class ListUserItinerariesUseCase:
    def __init__(self, itinerary_repository: ItineraryRepository):
        self.itinerary_repository = itinerary_repository

    def execute(self, user_id: int):
        return self.itinerary_repository.list_by_user(user_id)


class GetItineraryUseCase:
    def __init__(self, itinerary_repository: ItineraryRepository):
        self.itinerary_repository = itinerary_repository

    def execute(self, itinerary_id: int, user_id: int):
        itinerary = self.itinerary_repository.get_by_id(itinerary_id)
        if not itinerary or itinerary.user_id != user_id:
            return None
        return itinerary


class DeleteItineraryUseCase:
    def __init__(self, itinerary_repository: ItineraryRepository):
        self.itinerary_repository = itinerary_repository

    def execute(self, itinerary_id: int, user_id: int) -> bool:
        itinerary = self.itinerary_repository.get_by_id(itinerary_id)
        if not itinerary or itinerary.user_id != user_id:
            return False
        self.itinerary_repository.delete(itinerary_id)
        return True
