from flask import Blueprint, request, jsonify, g
from marshmallow import ValidationError

from app.presentation.middleware.auth_middleware import require_auth
from app.presentation.schemas.review_schemas import ReviewSchema
from app.application.use_cases.review_use_cases import (
    CreateReviewUseCase, UpdateReviewUseCase, DeleteReviewUseCase, ListReviewsUseCase,
)

review_bp = Blueprint("reviews", __name__, url_prefix="/api/v1/reviews")


def _review_to_json(review) -> dict:
    return {
        "id": review.id,
        "user_id": review.user_id,
        "place_id": review.place_id,
        "rating": review.rating,
        "comment": review.comment,
        "created_at": review.created_at.isoformat(),
    }


@review_bp.get("")
def list_reviews():
    place_id = request.args.get("place_id", type=int)
    reviews = ListReviewsUseCase().execute(place_id=place_id)
    return jsonify({"items": [_review_to_json(r) for r in reviews]}), 200


@review_bp.post("")
@require_auth
def create_review():
    try:
        data = ReviewSchema().load(request.get_json(force=True) or {})
    except ValidationError as e:
        return jsonify({"error": "validation_error", "details": e.messages}), 422
    try:
        review = CreateReviewUseCase().execute(
            g.current_user_id, data["place_id"], data["rating"], data.get("comment")
        )
        return jsonify(_review_to_json(review)), 201
    except ValueError as e:
        return jsonify({"error": "conflict", "message": str(e)}), 409


@review_bp.put("/<int:review_id>")
@require_auth
def update_review(review_id: int):
    try:
        data = ReviewSchema().load(request.get_json(force=True) or {}, partial=("place_id",))
    except ValidationError as e:
        return jsonify({"error": "validation_error", "details": e.messages}), 422
    try:
        review = UpdateReviewUseCase().execute(
            g.current_user_id, review_id, data["rating"], data.get("comment")
        )
        return jsonify(_review_to_json(review)), 200
    except PermissionError as e:
        return jsonify({"error": "forbidden", "message": str(e)}), 403


@review_bp.delete("/<int:review_id>")
@require_auth
def delete_review(review_id: int):
    try:
        DeleteReviewUseCase().execute(g.current_user_id, review_id)
        return "", 204
    except PermissionError as e:
        return jsonify({"error": "forbidden", "message": str(e)}), 403
