from flask import Blueprint, request, jsonify

from app.infrastructure.db.repositories.place_repository_sqlalchemy import PlaceRepositorySQLAlchemy
from app.application.use_cases.place_use_cases import ListPlacesUseCase, GetPlaceUseCase
from app.infrastructure.db.models.place_model import CategoryModel, EventModel

place_bp = Blueprint("places", __name__, url_prefix="/api/v1/places")
category_bp = Blueprint("categories", __name__, url_prefix="/api/v1/categories")
event_bp = Blueprint("events", __name__, url_prefix="/api/v1/events")

place_repo = PlaceRepositorySQLAlchemy()


def _place_to_json(place) -> dict:
    return {
        "id": place.id,
        "name": place.name,
        "description": place.description,
        "latitude": place.latitude,
        "longitude": place.longitude,
        "address": place.address,
        "category_ids": place.category_ids,
        "average_visit_minutes": place.average_visit_minutes,
        "price_bob": place.price_bob,
        "opening_time": place.opening_time.strftime("%H:%M") if place.opening_time else None,
        "closing_time": place.closing_time.strftime("%H:%M") if place.closing_time else None,
        "rating_avg": place.rating_avg,
        "rating_count": place.rating_count,
        "image_url": place.image_url,
        "is_demo_data": place.is_demo_data,
    }


@place_bp.get("")
def list_places():
    category_id = request.args.get("category_id", type=int)
    search = request.args.get("search", type=str)
    places = ListPlacesUseCase(place_repo).execute(category_id=category_id, search=search)
    return jsonify({"items": [_place_to_json(p) for p in places], "total": len(places)}), 200


@place_bp.get("/<int:place_id>")
def get_place(place_id: int):
    place = GetPlaceUseCase(place_repo).execute(place_id)
    if not place:
        return jsonify({"error": "not_found", "message": "Lugar no encontrado."}), 404
    return jsonify(_place_to_json(place)), 200


@category_bp.get("")
def list_categories():
    categories = CategoryModel.query.all()
    return jsonify(
        {
            "items": [
                {"id": c.id, "name": c.name, "slug": c.slug, "icon": c.icon}
                for c in categories
            ]
        }
    ), 200


@event_bp.get("")
def list_events():
    events = EventModel.query.order_by(EventModel.start_datetime.asc()).all()
    return jsonify(
        {
            "items": [
                {
                    "id": e.id,
                    "name": e.name,
                    "description": e.description,
                    "place_id": e.place_id,
                    "start_datetime": e.start_datetime.isoformat(),
                    "end_datetime": e.end_datetime.isoformat() if e.end_datetime else None,
                    "is_demo_data": e.is_demo_data,
                }
                for e in events
            ]
        }
    ), 200
