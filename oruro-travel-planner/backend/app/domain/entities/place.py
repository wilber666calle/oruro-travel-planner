"""Entidad de dominio Place (lugar turistico)."""
from dataclasses import dataclass, field
from datetime import datetime, time
from typing import Optional, List


@dataclass
class Place:
    id: Optional[int]
    name: str
    description: str
    latitude: float
    longitude: float
    address: str
    category_ids: List[int] = field(default_factory=list)
    average_visit_minutes: int = 60
    price_bob: float = 0.0
    opening_time: Optional[time] = None
    closing_time: Optional[time] = None
    rating_avg: float = 0.0
    rating_count: int = 0
    image_url: Optional[str] = None
    is_demo_data: bool = True
    created_at: Optional[datetime] = None

    def is_open_at(self, moment: time) -> bool:
        if self.opening_time is None or self.closing_time is None:
            return True
        return self.opening_time <= moment <= self.closing_time
