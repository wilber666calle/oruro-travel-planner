from typing import Optional
from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository
from app.infrastructure.db.database import db
from app.infrastructure.db.models.user_model import UserModel


class UserRepositorySQLAlchemy(UserRepository):
    def _to_entity(self, model: UserModel) -> User:
        return User(
            id=model.id,
            email=model.email,
            password_hash=model.password_hash,
            full_name=model.full_name,
            role=model.role_name,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def get_by_id(self, user_id: int) -> Optional[User]:
        model = db.session.get(UserModel, user_id)
        return self._to_entity(model) if model else None

    def get_by_email(self, email: str) -> Optional[User]:
        model = UserModel.query.filter_by(email=email.lower().strip()).first()
        return self._to_entity(model) if model else None

    def save(self, user: User) -> User:
        model = UserModel(
            email=user.email.lower().strip(),
            password_hash=user.password_hash,
            full_name=user.full_name,
            role_name=user.role,
            is_active=user.is_active,
        )
        db.session.add(model)
        db.session.commit()
        return self._to_entity(model)

    def update(self, user: User) -> User:
        model = db.session.get(UserModel, user.id)
        if not model:
            raise ValueError("Usuario no encontrado")
        model.full_name = user.full_name
        model.is_active = user.is_active
        db.session.commit()
        return self._to_entity(model)
