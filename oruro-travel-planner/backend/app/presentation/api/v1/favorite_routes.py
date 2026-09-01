from flask import Blueprint, request, jsonify, g

from app.presentation.middleware.auth_middleware import require_auth
from app.application.use_cases.favorite_use_cases import (
    AddFavoriteUseCase, RemoveFavoriteUseCase, ListFavoritesUseCase,
)

favorite_bp = Blueprint("favorites", __name__, url_prefix="/api/v1/favorites")


@favorite_bp.get("")
@require_auth
def list_favorites():
    favorites = ListFavoritesUseCase().execute(g.current_user_id)
    return jsonify(
        {
            "items": [
                {
                    "place_id": f.place_id,
                    "place_name": f.place.name if f.place else None,
                    "place_image_url": f.place.image_url if f.place else None,
                    "created_at": f.created_at.isoformat(),
                }
                for f in favorites
            ]
        }
    ), 200


@favorite_bp.post("")
@require_auth
def add_favorite():
    body = request.get_json(force=True) or {}
    place_id = body.get("place_id")
    if not place_id:
        return jsonify({"error": "validation_error", "message": "place_id es requerido."}), 422
    try:
        AddFavoriteUseCase().execute(g.current_user_id, place_id)
        return jsonify({"message": "Agregado a favoritos."}), 201
    except ValueError as e:
        return jsonify({"error": "not_found", "message": str(e)}), 404


@favorite_bp.delete("/<int:place_id>")
@require_auth
def remove_favorite(place_id: int):
    removed = RemoveFavoriteUseCase().execute(g.current_user_id, place_id)
    if not removed:
        return jsonify({"error": "not_found", "message": "Favorito no encontrado."}), 404
    return "", 204
