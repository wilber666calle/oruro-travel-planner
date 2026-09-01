from abc import ABC, abstractmethod
from typing import Optional, List
from app.domain.entities.place import Place


class PlaceRepository(ABC):
    @abstractmethod
    def get_by_id(self, place_id: int) -> Optional[Place]: ...

    @abstractmethod
    def list_all(self, category_id: Optional[int] = None, search: Optional[str] = None) -> List[Place]: ...

    @abstractmethod
    def list_by_ids(self, ids: List[int]) -> List[Place]: ...
