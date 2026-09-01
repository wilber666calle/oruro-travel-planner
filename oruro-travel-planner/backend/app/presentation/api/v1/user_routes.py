from flask import Blueprint, jsonify, g

from app.presentation.middleware.auth_middleware import require_auth
from app.infrastructure.db.repositories.user_repository_sqlalchemy import UserRepositorySQLAlchemy
from app.application.use_cases.auth_use_cases import GetProfileUseCase, InvalidCredentialsError

user_bp = Blueprint("users", __name__, url_prefix="/api/v1/users")
user_repo = UserRepositorySQLAlchemy()


@user_bp.get("/me")
@require_auth
def get_me():
    try:
        profile = GetProfileUseCase(user_repo).execute(g.current_user_id)
        return jsonify(profile), 200
    except InvalidCredentialsError as e:
        return jsonify({"error": "not_found", "message": str(e)}), 404
