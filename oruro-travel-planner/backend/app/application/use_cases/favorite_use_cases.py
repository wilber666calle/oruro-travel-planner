from app.infrastructure.db.database import db
from app.infrastructure.db.models.itinerary_model import FavoriteModel
from app.infrastructure.db.models.place_model import PlaceModel


class AddFavoriteUseCase:
    def execute(self, user_id: int, place_id: int):
        place = db.session.get(PlaceModel, place_id)
        if not place:
            raise ValueError("Lugar no encontrado.")
        existing = FavoriteModel.query.filter_by(user_id=user_id, place_id=place_id).first()
        if existing:
            return existing
        fav = FavoriteModel(user_id=user_id, place_id=place_id)
        db.session.add(fav)
        db.session.commit()
        return fav


class RemoveFavoriteUseCase:
    def execute(self, user_id: int, place_id: int) -> bool:
        fav = FavoriteModel.query.filter_by(user_id=user_id, place_id=place_id).first()
        if not fav:
            return False
        db.session.delete(fav)
        db.session.commit()
        return True


class ListFavoritesUseCase:
    def execute(self, user_id: int):
        return FavoriteModel.query.filter_by(user_id=user_id).all()
