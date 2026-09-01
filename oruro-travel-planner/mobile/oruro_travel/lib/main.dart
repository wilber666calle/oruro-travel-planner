import "package:flutter/material.dart";
import "package:flutter_riverpod/flutter_riverpod.dart";
import "package:firebase_core/firebase_core.dart";
import "package:go_router/go_router.dart";

import "core/router/app_router.dart";
import "core/theme/app_theme.dart";
import "features/notifications/data/datasources/fcm_service.dart";

/// Punto de entrada de la aplicación.
///
/// Modificar cuando: se necesite agregar inicialización global (ej. un
/// nuevo SDK de terceros). Para nuevas pantallas, ver core/router/app_router.dart.
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Firebase (notificaciones push) es OPCIONAL en desarrollo: si no está
  // configurado (falta google-services.json), la app sigue funcionando
  // con normalidad — solo no habrá push notifications.
  try {
    await Firebase.initializeApp();
    await FcmService.initialize();
  } catch (e) {
    debugPrint("Firebase no configurado todavía (opcional en desarrollo): $e");
  }

  runApp(const ProviderScope(child: OruroTravelApp()));
}

class OruroTravelApp extends ConsumerWidget {
  const OruroTravelApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final router = ref.watch(routerProvider);

    return MaterialApp.router(
      title: "Oruro Travel Planner",
      debugShowCheckedModeBanner: false,
      theme: AppTheme.light,
      routerConfig: router,
    );
  }
}
