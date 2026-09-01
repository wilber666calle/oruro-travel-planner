"""Servicio de emision y validacion de JWT (access + refresh tokens)."""
import jwt
from datetime import datetime, timezone
from flask import current_app


class JWTService:
    @staticmethod
    def generate_access_token(user_id: int, role: str) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user_id),
            "role": role,
            "type": "access",
            "iat": now,
            "exp": now + current_app.config["JWT_ACCESS_TOKEN_EXPIRES"],
        }
        return jwt.encode(payload, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")

    @staticmethod
    def generate_refresh_token(user_id: int) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user_id),
            "type": "refresh",
            "iat": now,
            "exp": now + current_app.config["JWT_REFRESH_TOKEN_EXPIRES"],
        }
        return jwt.encode(payload, current_app.config["JWT_REFRESH_SECRET_KEY"], algorithm="HS256")

    @staticmethod
    def decode_access_token(token: str) -> dict:
        payload = jwt.decode(token, current_app.config["JWT_SECRET_KEY"], algorithms=["HS256"])
        if payload.get("type") != "access":
            raise jwt.InvalidTokenError("Token no es de tipo access")
        return payload

    @staticmethod
    def decode_refresh_token(token: str) -> dict:
        payload = jwt.decode(token, current_app.config["JWT_REFRESH_SECRET_KEY"], algorithms=["HS256"])
        if payload.get("type") != "refresh":
            raise jwt.InvalidTokenError("Token no es de tipo refresh")
        return payload
