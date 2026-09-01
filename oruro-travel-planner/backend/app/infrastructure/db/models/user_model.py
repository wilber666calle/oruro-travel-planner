from datetime import datetime
from app.infrastructure.db.database import db


class RoleModel(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=True)

    users = db.relationship("UserModel", back_populates="role_ref")


class UserModel(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=True)
    role_name = db.Column(db.String(50), nullable=False, default="traveler")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    role_ref = db.relationship("RoleModel", back_populates="users")
    itineraries = db.relationship("ItineraryModel", back_populates="user", cascade="all, delete-orphan")
    favorites = db.relationship("FavoriteModel", back_populates="user", cascade="all, delete-orphan")
    reviews = db.relationship("ReviewModel", back_populates="user", cascade="all, delete-orphan")
