from abc import ABC, abstractmethod
from typing import Optional, List
from app.domain.entities.itinerary import Itinerary


class ItineraryRepository(ABC):
    @abstractmethod
    def get_by_id(self, itinerary_id: int) -> Optional[Itinerary]: ...

    @abstractmethod
    def list_by_user(self, user_id: int) -> List[Itinerary]: ...

    @abstractmethod
    def save(self, itinerary: Itinerary) -> Itinerary: ...

    @abstractmethod
    def delete(self, itinerary_id: int) -> None: ...
