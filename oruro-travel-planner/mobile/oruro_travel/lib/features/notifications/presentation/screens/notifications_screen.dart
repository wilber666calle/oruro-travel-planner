import "package:flutter/material.dart";
import "../../../../shared/widgets/state_widgets.dart";

/// Lista de notificaciones. El backend expone el modelo NotificationModel
/// (tabla notifications); este listado consume /api/v1/notifications si
/// se agrega ese endpoint (ver docs/WHERE_TO_CHANGE.md -> "agregar endpoint").
/// Por ahora se muestra el estado vacío ya que push (FCM) es opcional
/// en desarrollo y no hay notificaciones generadas todavía.
class NotificationsScreen extends StatelessWidget {
  const NotificationsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Notificaciones")),
      body: const EmptyStateView(
        icon: Icons.notifications_none,
        title: "Sin notificaciones",
        subtitle: "Aquí verás recordatorios de tus actividades y novedades de Oruro.",
      ),
    );
  }
}
