"""Decoradores para proteger endpoints con JWT y por rol."""
from functools import wraps
from flask import request, jsonify, g
import jwt as pyjwt

from app.infrastructure.security.jwt_service import JWTService


def _extract_token() -> str | None:
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header.split(" ", 1)[1].strip()
    return None


def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = _extract_token()
        if not token:
            return jsonify({"error": "unauthorized", "message": "Token no proporcionado."}), 401
        try:
            payload = JWTService.decode_access_token(token)
        except pyjwt.ExpiredSignatureError:
            return jsonify({"error": "token_expired", "message": "El token ha expirado."}), 401
        except pyjwt.InvalidTokenError:
            return jsonify({"error": "invalid_token", "message": "Token inválido."}), 401

        g.current_user_id = int(payload["sub"])
        g.current_user_role = payload.get("role", "traveler")
        return fn(*args, **kwargs)

    return wrapper


def require_role(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        @require_auth
        def wrapper(*args, **kwargs):
            if g.current_user_role not in allowed_roles:
                return jsonify({"error": "forbidden", "message": "No tienes permiso para esta acción."}), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator
