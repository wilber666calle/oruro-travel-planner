"""Tests unitarios del motor de recomendacion (dominio puro, sin BD)."""
from datetime import date, time
from app.domain.entities.place import Place
from app.domain.services.recommendation_engine import (
    RecommendationEngine, PlannerRequest,
)


def make_place(id_, name, lat, lng, price=0, cat_ids=None, open_t=time(8, 0), close_t=time(20, 0)):
    return Place(
        id=id_, name=name, description="", latitude=lat, longitude=lng, address="",
        category_ids=cat_ids or [1], average_visit_minutes=60, price_bob=price,
        opening_time=open_t, closing_time=close_t, rating_avg=4.5, rating_count=10,
    )


def test_generate_respects_budget():
    places = [make_place(1, "A", -17.98, -67.15, price=50), make_place(2, "B", -17.99, -67.16, price=200)]
    engine = RecommendationEngine(places)
    request = PlannerRequest(
        user_id=1, days=1, start_date=date(2026, 9, 1), start_time=time(9, 0),
        end_time=time(18, 0), budget_bob=60, interests=[], tourism_type=None,
    )
    itinerary, warnings = engine.generate(request, {1: "cultura"})
    total_spent = sum(
        p.price_bob for p in places if p.id in {i.place_id for i in itinerary.items}
    )
    assert total_spent <= 60


def test_generate_respects_opening_hours():
    places = [make_place(1, "A", -17.98, -67.15, open_t=time(10, 0), close_t=time(11, 0))]
    engine = RecommendationEngine(places)
    request = PlannerRequest(
        user_id=1, days=1, start_date=date(2026, 9, 1), start_time=time(7, 0),
        end_time=time(8, 0), budget_bob=1000, interests=[], tourism_type=None,
    )
    itinerary, warnings = engine.generate(request, {1: "cultura"})
    assert len(itinerary.items) == 0
    assert len(warnings) >= 1


def test_generate_no_item_ends_after_user_end_time():
    places = [make_place(i, f"Place{i}", -17.98 + i * 0.001, -67.15) for i in range(1, 6)]
    engine = RecommendationEngine(places)
    request = PlannerRequest(
        user_id=1, days=1, start_date=date(2026, 9, 1), start_time=time(9, 0),
        end_time=time(11, 0), budget_bob=1000, interests=[], tourism_type=None,
    )
    itinerary, _ = engine.generate(request, {1: "cultura"})
    for item in itinerary.items:
        assert item.end_time <= time(11, 0)
