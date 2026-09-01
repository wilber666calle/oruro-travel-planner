from typing import Optional
from app.domain.repositories.place_repository import PlaceRepository


class ListPlacesUseCase:
    def __init__(self, place_repository: PlaceRepository):
        self.place_repository = place_repository

    def execute(self, category_id: Optional[int] = None, search: Optional[str] = None):
        return self.place_repository.list_all(category_id=category_id, search=search)


class GetPlaceUseCase:
    def __init__(self, place_repository: PlaceRepository):
        self.place_repository = place_repository

    def execute(self, place_id: int):
        return self.place_repository.get_by_id(place_id)
