from flask import Blueprint, request, jsonify, g, current_app
from marshmallow import ValidationError

from app.presentation.middleware.auth_middleware import require_auth
from app.presentation.schemas.planner_schemas import PlannerGenerateSchema
from app.presentation.api.v1.itinerary_routes import _itinerary_to_json
from app.infrastructure.db.repositories.place_repository_sqlalchemy import PlaceRepositorySQLAlchemy
from app.infrastructure.db.repositories.itinerary_repository_sqlalchemy import (
    ItineraryRepositorySQLAlchemy,
)
from app.infrastructure.db.models.place_model import CategoryModel
from app.infrastructure.ai.ai_service import build_ai_service
from app.application.use_cases.planner_use_cases import GenerateItineraryUseCase, SaveItineraryUseCase

planner_bp = Blueprint("planner", __name__, url_prefix="/api/v1/planner")

place_repo = PlaceRepositorySQLAlchemy()
itinerary_repo = ItineraryRepositorySQLAlchemy()


def _category_slugs_by_id() -> dict:
    return {c.id: c.slug for c in CategoryModel.query.all()}


@planner_bp.post("/generate")
@require_auth
def generate():
    """Genera un itinerario. Funciona SIEMPRE con el motor local, aunque
    no exista ningún proveedor de IA configurado. Si `use_ai_explanations`
    es true y hay un proveedor de IA configurado en el .env, se agrega una
    explicación en lenguaje natural, pero nunca es requisito para generar."""
    try:
        data = PlannerGenerateSchema().load(request.get_json(force=True) or {})
    except ValidationError as e:
        return jsonify({"error": "validation_error", "details": e.messages}), 422

    if data["end_time"] <= data["start_time"]:
        return jsonify(
            {"error": "validation_error", "message": "La hora final debe ser mayor a la hora inicial."}
        ), 422

    ai_service = build_ai_service(
        current_app.config["AI_PROVIDER"],
        current_app.config["AI_API_KEY"],
        current_app.config["AI_MODEL"],
    )

    use_case = GenerateItineraryUseCase(place_repo, _category_slugs_by_id(), ai_service)
    result = use_case.execute(
        user_id=g.current_user_id,
        days=data["days"],
        start_date=data["start_date"],
        start_time=data["start_time"],
        end_time=data["end_time"],
        budget_bob=data["budget_bob"],
        interests=data["interests"],
        tourism_type=data.get("tourism_type"),
        use_ai_explanations=data["use_ai_explanations"],
    )

    itinerary = result["itinerary"]

    if data["save"]:
        itinerary = SaveItineraryUseCase(itinerary_repo).execute(itinerary)
        itinerary_json = _itinerary_to_json(itinerary)
    else:
        # Respuesta de previsualización sin persistir en BD.
        itinerary_json = {
            "id": None,
            "user_id": itinerary.user_id,
            "title": itinerary.title,
            "start_date": itinerary.start_date.isoformat(),
            "days": itinerary.days,
            "budget_bob": itinerary.budget_bob,
            "interests": itinerary.interests,
            "tourism_type": itinerary.tourism_type,
            "items": [
                {
                    "id": None,
                    "place_id": i.place_id if i.place_id != -1 else None,
                    "day_number": i.day_number,
                    "start_time": i.start_time.strftime("%H:%M"),
                    "end_time": i.end_time.strftime("%H:%M"),
                    "order_index": i.order_index,
                    "notes": i.notes,
                }
                for i in itinerary.items
            ],
        }

    return jsonify(
        {
            "itinerary": itinerary_json,
            "warnings": result["warnings"],
            "ai_used": result["ai_used"],
            "ai_explanation": result["ai_explanation"],
        }
    ), 200


@planner_bp.post("/optimize")
@require_auth
def optimize():
    """Re-optimiza un itinerario existente re-ejecutando el motor con los
    mismos parámetros guardados (día(s), presupuesto e intereses)."""
    body = request.get_json(force=True) or {}
    itinerary_id = body.get("itinerary_id")
    if not itinerary_id:
        return jsonify({"error": "validation_error", "message": "itinerary_id es requerido."}), 422

    existing = itinerary_repo.get_by_id(itinerary_id)
    if not existing or existing.user_id != g.current_user_id:
        return jsonify({"error": "not_found", "message": "Itinerario no encontrado."}), 404

    from datetime import time as time_cls

    use_case = GenerateItineraryUseCase(place_repo, _category_slugs_by_id())
    result = use_case.execute(
        user_id=g.current_user_id,
        days=existing.days,
        start_date=existing.start_date,
        start_time=time_cls(9, 0),
        end_time=time_cls(19, 0),
        budget_bob=existing.budget_bob,
        interests=existing.interests,
        tourism_type=existing.tourism_type,
    )
    itinerary_repo.delete(itinerary_id)
    new_itinerary = SaveItineraryUseCase(itinerary_repo).execute(result["itinerary"])

    return jsonify(
        {"itinerary": _itinerary_to_json(new_itinerary), "warnings": result["warnings"]}
    ), 200
