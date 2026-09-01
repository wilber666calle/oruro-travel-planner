from flask import Blueprint, jsonify, g

from app.presentation.middleware.auth_middleware import require_auth
from app.infrastructure.db.database import db
from app.infrastructure.db.models.itinerary_model import NotificationModel

notification_bp = Blueprint("notifications", __name__, url_prefix="/api/v1/notifications")


@notification_bp.get("")
@require_auth
def list_notifications():
    notifications = (
        NotificationModel.query.filter_by(user_id=g.current_user_id)
        .order_by(NotificationModel.created_at.desc())
        .all()
    )
    return jsonify(
        {
            "items": [
                {
                    "id": n.id,
                    "title": n.title,
                    "body": n.body,
                    "type": n.type,
                    "is_read": n.is_read,
                    "created_at": n.created_at.isoformat(),
                }
                for n in notifications
            ]
        }
    ), 200


@notification_bp.put("/<int:notification_id>/read")
@require_auth
def mark_as_read(notification_id: int):
    notification = db.session.get(NotificationModel, notification_id)
    if not notification or notification.user_id != g.current_user_id:
        return jsonify({"error": "not_found", "message": "Notificación no encontrada."}), 404
    notification.is_read = True
    db.session.commit()
    return jsonify({"message": "Marcada como leída."}), 200
