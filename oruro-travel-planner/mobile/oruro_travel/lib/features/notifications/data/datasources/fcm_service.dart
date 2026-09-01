import "package:flutter/foundation.dart";
import "package:firebase_messaging/firebase_messaging.dart";

/// Servicio de notificaciones push (Firebase Cloud Messaging).
///
/// Es OPCIONAL durante desarrollo: si Firebase no está configurado
/// (falta google-services.json / GoogleService-Info.plist), el método
/// initialize() atrapa el error y la app sigue funcionando normalmente
/// sin push notifications.
///
/// Para activarlo: ver docs/SETUP.md, sección "Configurar Firebase".
class FcmService {
  static Future<void> initialize() async {
    try {
      final messaging = FirebaseMessaging.instance;
      await messaging.requestPermission(alert: true, badge: true, sound: true);
      final token = await messaging.getToken();
      if (kDebugMode) {
        debugPrint("FCM token: $token");
      }
      FirebaseMessaging.onMessage.listen((message) {
        if (kDebugMode) debugPrint("Notificación recibida: ${message.notification?.title}");
      });
    } catch (e) {
      if (kDebugMode) {
        debugPrint("Firebase no configurado, se omite inicialización de notificaciones push: $e");
      }
    }
  }
}
