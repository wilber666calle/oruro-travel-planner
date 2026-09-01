from flask import Blueprint, request, jsonify, g
from marshmallow import ValidationError

from app.presentation.schemas.auth_schemas import (
    RegisterSchema, LoginSchema, RefreshSchema, UpdateProfileSchema,
)
from app.presentation.middleware.auth_middleware import require_auth
from app.infrastructure.db.repositories.user_repository_sqlalchemy import UserRepositorySQLAlchemy
from app.application.use_cases.auth_use_cases import (
    RegisterUserUseCase, LoginUseCase, RefreshTokenUseCase,
    GetProfileUseCase, UpdateProfileUseCase,
    EmailAlreadyRegisteredError, InvalidCredentialsError,
)
from app.infrastructure.security.jwt_service import JWTService
import jwt as pyjwt

auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")
user_repo = UserRepositorySQLAlchemy()


@auth_bp.post("/register")
def register():
    try:
        data = RegisterSchema().load(request.get_json(force=True) or {})
    except ValidationError as e:
        return jsonify({"error": "validation_error", "details": e.messages}), 422

    try:
        result = RegisterUserUseCase(user_repo).execute(
            email=data["email"], password=data["password"], full_name=data["full_name"]
        )
        return jsonify(result), 201
    except EmailAlreadyRegisteredError as e:
        return jsonify({"error": "email_taken", "message": str(e)}), 409


@auth_bp.post("/login")
def login():
    try:
        data = LoginSchema().load(request.get_json(force=True) or {})
    except ValidationError as e:
        return jsonify({"error": "validation_error", "details": e.messages}), 422

    try:
        result = LoginUseCase(user_repo).execute(email=data["email"], password=data["password"])
        return jsonify(result), 200
    except InvalidCredentialsError as e:
        return jsonify({"error": "invalid_credentials", "message": str(e)}), 401


@auth_bp.post("/refresh")
def refresh():
    try:
        data = RefreshSchema().load(request.get_json(force=True) or {})
    except ValidationError as e:
        return jsonify({"error": "validation_error", "details": e.messages}), 422

    try:
        payload = JWTService.decode_refresh_token(data["refresh_token"])
    except pyjwt.ExpiredSignatureError:
        return jsonify({"error": "token_expired", "message": "El refresh token expiró."}), 401
    except pyjwt.InvalidTokenError:
        return jsonify({"error": "invalid_token", "message": "Refresh token inválido."}), 401

    try:
        result = RefreshTokenUseCase(user_repo).execute(user_id=int(payload["sub"]))
        return jsonify(result), 200
    except InvalidCredentialsError as e:
        return jsonify({"error": "invalid_credentials", "message": str(e)}), 401


@auth_bp.post("/logout")
@require_auth
def logout():
    # Con JWT stateless, el logout real ocurre en el cliente (se descartan
    # los tokens). Se documenta el endpoint para futura extensión con
    # blacklist de tokens si se requiere revocación server-side.
    return jsonify({"message": "Sesión cerrada."}), 200


@auth_bp.get("/me")
@require_auth
def me():
    try:
        profile = GetProfileUseCase(user_repo).execute(g.current_user_id)
        return jsonify(profile), 200
    except InvalidCredentialsError as e:
        return jsonify({"error": "not_found", "message": str(e)}), 404


@auth_bp.put("/me")
@require_auth
def update_me():
    try:
        data = UpdateProfileSchema().load(request.get_json(force=True) or {})
    except ValidationError as e:
        return jsonify({"error": "validation_error", "details": e.messages}), 422

    profile = UpdateProfileUseCase(user_repo).execute(g.current_user_id, data["full_name"])
    return jsonify(profile), 200
