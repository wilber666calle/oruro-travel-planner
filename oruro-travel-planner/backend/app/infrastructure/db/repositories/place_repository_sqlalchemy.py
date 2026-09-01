from typing import Optional, List
from app.domain.entities.place import Place
from app.domain.repositories.place_repository import PlaceRepository
from app.infrastructure.db.database import db
from app.infrastructure.db.models.place_model import PlaceModel


class PlaceRepositorySQLAlchemy(PlaceRepository):
    def _to_entity(self, model: PlaceModel) -> Place:
        return Place(
            id=model.id,
            name=model.name,
            description=model.description,
            latitude=model.latitude,
            longitude=model.longitude,
            address=model.address,
            category_ids=[c.id for c in model.categories],
            average_visit_minutes=model.average_visit_minutes,
            price_bob=float(model.price_bob),
            opening_time=model.opening_time,
            closing_time=model.closing_time,
            rating_avg=model.rating_avg,
            rating_count=model.rating_count,
            image_url=model.image_url,
            is_demo_data=model.is_demo_data,
            created_at=model.created_at,
        )

    def get_by_id(self, place_id: int) -> Optional[Place]:
        model = db.session.get(PlaceModel, place_id)
        return self._to_entity(model) if model else None

    def list_all(self, category_id: Optional[int] = None, search: Optional[str] = None) -> List[Place]:
        query = PlaceModel.query
        if category_id:
            query = query.join(PlaceModel.categories).filter_by(id=category_id)
        if search:
            like = f"%{search.lower()}%"
            query = query.filter(db.func.lower(PlaceModel.name).like(like))
        return [self._to_entity(m) for m in query.order_by(PlaceModel.rating_avg.desc()).all()]

    def list_by_ids(self, ids: List[int]) -> List[Place]:
        if not ids:
            return []
        models = PlaceModel.query.filter(PlaceModel.id.in_(ids)).all()
        return [self._to_entity(m) for m in models]
