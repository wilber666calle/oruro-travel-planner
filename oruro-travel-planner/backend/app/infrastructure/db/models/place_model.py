from datetime import datetime
from app.infrastructure.db.database import db


place_categories = db.Table(
    "place_categories",
    db.Column("place_id", db.Integer, db.ForeignKey("places.id"), primary_key=True),
    db.Column("category_id", db.Integer, db.ForeignKey("categories.id"), primary_key=True),
)


class CategoryModel(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    icon = db.Column(db.String(50), nullable=True)

    places = db.relationship("PlaceModel", secondary=place_categories, back_populates="categories")


class PlaceModel(db.Model):
    __tablename__ = "places"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False, default="")
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    address = db.Column(db.String(255), nullable=False, default="")
    average_visit_minutes = db.Column(db.Integer, nullable=False, default=60)
    price_bob = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    opening_time = db.Column(db.Time, nullable=True)
    closing_time = db.Column(db.Time, nullable=True)
    rating_avg = db.Column(db.Float, nullable=False, default=0.0)
    rating_count = db.Column(db.Integer, nullable=False, default=0)
    image_url = db.Column(db.String(500), nullable=True)
    is_demo_data = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    categories = db.relationship("CategoryModel", secondary=place_categories, back_populates="places")
    reviews = db.relationship("ReviewModel", back_populates="place", cascade="all, delete-orphan")
    favorited_by = db.relationship("FavoriteModel", back_populates="place", cascade="all, delete-orphan")

    __table_args__ = (
        db.Index("ix_places_lat_lng", "latitude", "longitude"),
    )


class EventModel(db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=True)
    start_datetime = db.Column(db.DateTime, nullable=False)
    end_datetime = db.Column(db.DateTime, nullable=True)
    is_demo_data = db.Column(db.Boolean, nullable=False, default=True)


class ActivityModel(db.Model):
    __tablename__ = "activities"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False, default=30)
    is_demo_data = db.Column(db.Boolean, nullable=False, default=True)
