from app.infrastructure.db.database import db
from app.infrastructure.db.models.itinerary_model import ReviewModel
from app.infrastructure.db.models.place_model import PlaceModel


class CreateReviewUseCase:
    def execute(self, user_id: int, place_id: int, rating: int, comment: str | None):
        place = db.session.get(PlaceModel, place_id)
        if not place:
            raise ValueError("Lugar no encontrado.")
        existing = ReviewModel.query.filter_by(user_id=user_id, place_id=place_id).first()
        if existing:
            raise ValueError("Ya has publicado una reseña para este lugar. Puedes editarla.")

        review = ReviewModel(user_id=user_id, place_id=place_id, rating=rating, comment=comment)
        db.session.add(review)
        db.session.flush()
        self._recalculate_rating(place)
        db.session.commit()
        return review

    def _recalculate_rating(self, place: PlaceModel):
        reviews = ReviewModel.query.filter_by(place_id=place.id).all()
        if reviews:
            place.rating_avg = round(sum(r.rating for r in reviews) / len(reviews), 2)
            place.rating_count = len(reviews)


class UpdateReviewUseCase:
    def execute(self, user_id: int, review_id: int, rating: int, comment: str | None):
        review = db.session.get(ReviewModel, review_id)
        if not review or review.user_id != user_id:
            raise PermissionError("No autorizado para modificar esta reseña.")
        review.rating = rating
        review.comment = comment
        db.session.flush()
        place = db.session.get(PlaceModel, review.place_id)
        CreateReviewUseCase()._recalculate_rating(place)
        db.session.commit()
        return review


class DeleteReviewUseCase:
    def execute(self, user_id: int, review_id: int) -> bool:
        review = db.session.get(ReviewModel, review_id)
        if not review or review.user_id != user_id:
            raise PermissionError("No autorizado para eliminar esta reseña.")
        place = db.session.get(PlaceModel, review.place_id)
        db.session.delete(review)
        db.session.flush()
        CreateReviewUseCase()._recalculate_rating(place)
        if place.rating_count == 0:
            place.rating_avg = 0.0
        db.session.commit()
        return True


class ListReviewsUseCase:
    def execute(self, place_id: int | None = None):
        query = ReviewModel.query
        if place_id:
            query = query.filter_by(place_id=place_id)
        return query.order_by(ReviewModel.created_at.desc()).all()
