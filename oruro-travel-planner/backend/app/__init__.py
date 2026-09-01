import re
import logging
from flask import Flask, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from app.config.settings import get_config
from app.infrastructure.db.database import db, migrate
from app.presentation.middleware.error_handler import register_error_handlers

limiter = Limiter(key_func=get_remote_address)


def create_app(config_name: str | None = None):
    app = Flask(__name__)
    config_class = get_config() if config_name is None else _resolve_config(config_name)
    app.config.from_object(config_class)

    logging.basicConfig(level=logging.INFO)

    db.init_app(app)
    migrate.init_app(app, db)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"] + [re.compile(r"http://localhost:[0-9]+"), re.compile(r"http://127\.0\.0\.1:[0-9]+")]}},
        supports_credentials=True,
    )

    limiter.init_app(app)
    app.config.setdefault("RATELIMIT_DEFAULT", "200 per hour")

    register_error_handlers(app)
    _register_blueprints(app)

    @app.get("/api/v1/health")
    @limiter.exempt
    def health():
        return jsonify({"status": "ok", "service": "oruro-travel-planner-api"}), 200

    with app.app_context():
        from app.infrastructure.db.models import user_model  # noqa
        from app.infrastructure.db.models import place_model  # noqa
        from app.infrastructure.db.models import itinerary_model  # noqa

    return app


def _resolve_config(config_name: str):
    from app.config.settings import config_by_name

    return config_by_name.get(config_name, config_by_name["development"])


def _register_blueprints(app: Flask):
    from app.presentation.api.v1.auth_routes import auth_bp
    from app.presentation.api.v1.user_routes import user_bp
    from app.presentation.api.v1.place_routes import place_bp, category_bp, event_bp
    from app.presentation.api.v1.favorite_routes import favorite_bp
    from app.presentation.api.v1.review_routes import review_bp
    from app.presentation.api.v1.itinerary_routes import itinerary_bp
    from app.presentation.api.v1.planner_routes import planner_bp
    from app.presentation.api.v1.notification_routes import notification_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(place_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(event_bp)
    app.register_blueprint(favorite_bp)
    app.register_blueprint(review_bp)
    app.register_blueprint(itinerary_bp)
    app.register_blueprint(planner_bp)
    app.register_blueprint(notification_bp)

    for endpoint, limit in [
        ("auth.login", "10 per minute"),
        ("auth.register", "5 per minute"),
    ]:
        view = app.view_functions.get(endpoint)
        if view:
            limiter.limit(limit)(view)
