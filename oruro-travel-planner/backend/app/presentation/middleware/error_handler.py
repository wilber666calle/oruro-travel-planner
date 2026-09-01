"""Manejo global de excepciones. Nunca expone stack traces ni datos
sensibles al cliente; los detalles internos van solo al log del servidor."""
import logging
from flask import jsonify
from werkzeug.exceptions import HTTPException
from marshmallow import ValidationError

logger = logging.getLogger("oruro_travel_planner")


def register_error_handlers(app):
    @app.errorhandler(ValidationError)
    def handle_validation_error(err):
        return jsonify({"error": "validation_error", "details": err.messages}), 422

    @app.errorhandler(404)
    def handle_not_found(err):
        return jsonify({"error": "not_found", "message": "Recurso no encontrado."}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(err):
        return jsonify({"error": "method_not_allowed", "message": "Método no permitido."}), 405

    @app.errorhandler(429)
    def handle_rate_limit(err):
        return jsonify(
            {"error": "rate_limited", "message": "Demasiadas solicitudes. Intenta más tarde."}
        ), 429

    @app.errorhandler(HTTPException)
    def handle_http_exception(err):
        return jsonify({"error": err.name.lower().replace(" ", "_"), "message": err.description}), err.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        # Se registra el detalle real en el log del servidor (nunca al cliente).
        logger.exception("Error no controlado: %s", err)
        return jsonify(
            {"error": "internal_server_error", "message": "Ocurrió un error inesperado."}
        ), 500
