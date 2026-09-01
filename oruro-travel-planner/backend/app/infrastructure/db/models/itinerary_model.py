from datetime import datetime
from app.infrastructure.db.database import db


class ItineraryModel(db.Model):
    __tablename__ = "itineraries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    days = db.Column(db.Integer, nullable=False)
    budget_bob = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    interests = db.Column(db.JSON, nullable=False, default=list)
    tourism_type = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = db.relationship("UserModel", back_populates="itineraries")
    items = db.relationship(
        "ItineraryItemModel",
        back_populates="itinerary",
        cascade="all, delete-orphan",
        order_by="ItineraryItemModel.day_number, ItineraryItemModel.order_index",
    )


class ItineraryItemModel(db.Model):
    __tablename__ = "itinerary_items"

    id = db.Column(db.Integer, primary_key=True)
    itinerary_id = db.Column(db.Integer, db.ForeignKey("itineraries.id"), nullable=False, index=True)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=True)
    day_number = db.Column(db.Integer, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    order_index = db.Column(db.Integer, nullable=False, default=0)
    notes = db.Column(db.String(255), nullable=True)

    itinerary = db.relationship("ItineraryModel", back_populates="items")
    place = db.relationship("PlaceModel")

    __table_args__ = (
        db.UniqueConstraint("itinerary_id", "day_number", "order_index", name="uq_itinerary_item_order"),
    )


class FavoriteModel(db.Model):
    __tablename__ = "favorites"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("UserModel", back_populates="favorites")
    place = db.relationship("PlaceModel", back_populates="favorited_by")

    __table_args__ = (
        db.UniqueConstraint("user_id", "place_id", name="uq_favorite_user_place"),
    )


class ReviewModel(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=False, index=True)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = db.relationship("UserModel", back_populates="reviews")
    place = db.relationship("PlaceModel", back_populates="reviews")

    __table_args__ = (
        db.UniqueConstraint("user_id", "place_id", name="uq_review_user_place"),
        db.CheckConstraint("rating >= 1 AND rating <= 5", name="ck_review_rating_range"),
    )


class NotificationModel(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.String(500), nullable=False)
    type = db.Column(db.String(50), nullable=False, default="general")
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
