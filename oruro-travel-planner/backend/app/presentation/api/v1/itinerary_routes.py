from flask import Blueprint, jsonify, g

from app.presentation.middleware.auth_middleware import require_auth
from app.infrastructure.db.repositories.itinerary_repository_sqlalchemy import (
    ItineraryRepositorySQLAlchemy,
)
from app.application.use_cases.planner_use_cases import (
    ListUserItinerariesUseCase, GetItineraryUseCase, DeleteItineraryUseCase,
)

itinerary_bp = Blueprint("itineraries", __name__, url_prefix="/api/v1/itineraries")
itinerary_repo = ItineraryRepositorySQLAlchemy()


def _itinerary_to_json(itinerary) -> dict:
    return {
        "id": itinerary.id,
        "user_id": itinerary.user_id,
        "title": itinerary.title,
        "start_date": itinerary.start_date.isoformat(),
        "days": itinerary.days,
        "budget_bob": itinerary.budget_bob,
        "interests": itinerary.interests,
        "tourism_type": itinerary.tourism_type,
        "items": [
            {
                "id": i.id,
                "place_id": i.place_id if i.place_id != -1 else None,
                "day_number": i.day_number,
                "start_time": i.start_time.strftime("%H:%M"),
                "end_time": i.end_time.strftime("%H:%M"),
                "order_index": i.order_index,
                "notes": i.notes,
            }
            for i in itinerary.items
        ],
        "created_at": itinerary.created_at.isoformat() if itinerary.created_at else None,
    }


@itinerary_bp.get("")
@require_auth
def list_itineraries():
    itineraries = ListUserItinerariesUseCase(itinerary_repo).execute(g.current_user_id)
    return jsonify({"items": [_itinerary_to_json(i) for i in itineraries]}), 200


@itinerary_bp.get("/<int:itinerary_id>")
@require_auth
def get_itinerary(itinerary_id: int):
    itinerary = GetItineraryUseCase(itinerary_repo).execute(itinerary_id, g.current_user_id)
    if not itinerary:
        return jsonify({"error": "not_found", "message": "Itinerario no encontrado."}), 404
    return jsonify(_itinerary_to_json(itinerary)), 200


@itinerary_bp.delete("/<int:itinerary_id>")
@require_auth
def delete_itinerary(itinerary_id: int):
    deleted = DeleteItineraryUseCase(itinerary_repo).execute(itinerary_id, g.current_user_id)
    if not deleted:
        return jsonify({"error": "not_found", "message": "Itinerario no encontrado."}), 404
    return "", 204
