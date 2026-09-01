"""Entidades de dominio Itinerary e ItineraryItem."""
from dataclasses import dataclass, field
from datetime import datetime, date, time
from typing import Optional, List


@dataclass
class ItineraryItem:
    id: Optional[int]
    place_id: int
    day_number: int
    start_time: time
    end_time: time
    order_index: int
    notes: Optional[str] = None


@dataclass
class Itinerary:
    id: Optional[int]
    user_id: int
    title: str
    start_date: date
    days: int
    budget_bob: float
    interests: List[str] = field(default_factory=list)
    tourism_type: Optional[str] = None
    items: List[ItineraryItem] = field(default_factory=list)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
