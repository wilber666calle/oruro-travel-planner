from typing import Optional, List
from app.domain.entities.itinerary import Itinerary, ItineraryItem
from app.domain.repositories.itinerary_repository import ItineraryRepository
from app.infrastructure.db.database import db
from app.infrastructure.db.models.itinerary_model import ItineraryModel, ItineraryItemModel


class ItineraryRepositorySQLAlchemy(ItineraryRepository):
    def _to_entity(self, model: ItineraryModel) -> Itinerary:
        return Itinerary(
            id=model.id,
            user_id=model.user_id,
            title=model.title,
            start_date=model.start_date,
            days=model.days,
            budget_bob=float(model.budget_bob),
            interests=model.interests or [],
            tourism_type=model.tourism_type,
            items=[
                ItineraryItem(
                    id=i.id,
                    place_id=i.place_id if i.place_id is not None else -1,
                    day_number=i.day_number,
                    start_time=i.start_time,
                    end_time=i.end_time,
                    order_index=i.order_index,
                    notes=i.notes,
                )
                for i in model.items
            ],
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def get_by_id(self, itinerary_id: int) -> Optional[Itinerary]:
        model = db.session.get(ItineraryModel, itinerary_id)
        return self._to_entity(model) if model else None

    def list_by_user(self, user_id: int) -> List[Itinerary]:
        models = (
            ItineraryModel.query.filter_by(user_id=user_id)
            .order_by(ItineraryModel.created_at.desc())
            .all()
        )
        return [self._to_entity(m) for m in models]

    def save(self, itinerary: Itinerary) -> Itinerary:
        model = ItineraryModel(
            user_id=itinerary.user_id,
            title=itinerary.title,
            start_date=itinerary.start_date,
            days=itinerary.days,
            budget_bob=itinerary.budget_bob,
            interests=itinerary.interests,
            tourism_type=itinerary.tourism_type,
        )
        db.session.add(model)
        db.session.flush()  # obtener model.id sin commitear aún

        for item in itinerary.items:
            db.session.add(
                ItineraryItemModel(
                    itinerary_id=model.id,
                    place_id=None if item.place_id == -1 else item.place_id,
                    day_number=item.day_number,
                    start_time=item.start_time,
                    end_time=item.end_time,
                    order_index=item.order_index,
                    notes=item.notes,
                )
            )
        db.session.commit()
        return self._to_entity(model)

    def delete(self, itinerary_id: int) -> None:
        model = db.session.get(ItineraryModel, itinerary_id)
        if model:
            db.session.delete(model)
            db.session.commit()
