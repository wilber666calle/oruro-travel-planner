"""Casos de uso de autenticacion: registro, login, refresh, perfil."""
from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository
from app.infrastructure.security.password_hasher import PasswordHasher
from app.infrastructure.security.jwt_service import JWTService


class EmailAlreadyRegisteredError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class RegisterUserUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def execute(self, email: str, password: str, full_name: str) -> dict:
        existing = self.user_repository.get_by_email(email)
        if existing:
            raise EmailAlreadyRegisteredError("Este correo ya está registrado.")

        password_hash = PasswordHasher.hash(password)
        user = User(id=None, email=email, password_hash=password_hash, full_name=full_name)
        saved = self.user_repository.save(user)

        access = JWTService.generate_access_token(saved.id, saved.role)
        refresh = JWTService.generate_refresh_token(saved.id)
        return {"user": saved.to_public_dict(), "access_token": access, "refresh_token": refresh}


class LoginUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def execute(self, email: str, password: str) -> dict:
        user = self.user_repository.get_by_email(email)
        if not user or not PasswordHasher.verify(password, user.password_hash):
            raise InvalidCredentialsError("Correo o contraseña incorrectos.")
        if not user.is_active:
            raise InvalidCredentialsError("Esta cuenta está desactivada.")

        access = JWTService.generate_access_token(user.id, user.role)
        refresh = JWTService.generate_refresh_token(user.id)
        return {"user": user.to_public_dict(), "access_token": access, "refresh_token": refresh}


class RefreshTokenUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def execute(self, user_id: int) -> dict:
        user = self.user_repository.get_by_id(user_id)
        if not user or not user.is_active:
            raise InvalidCredentialsError("Usuario no válido.")
        access = JWTService.generate_access_token(user.id, user.role)
        return {"access_token": access}


class GetProfileUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def execute(self, user_id: int) -> dict:
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise InvalidCredentialsError("Usuario no encontrado.")
        return user.to_public_dict()


class UpdateProfileUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def execute(self, user_id: int, full_name: str) -> dict:
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise InvalidCredentialsError("Usuario no encontrado.")
        user.full_name = full_name
        updated = self.user_repository.update(user)
        return updated.to_public_dict()
