import "package:flutter/material.dart";
import "package:flutter_riverpod/flutter_riverpod.dart";
import "package:go_router/go_router.dart";
import "../../../auth/presentation/providers/auth_provider.dart";
import "../../../../core/theme/app_theme.dart";

class ProfileScreen extends ConsumerWidget {
  const ProfileScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authProvider).user;

    return Scaffold(
      appBar: AppBar(title: const Text("Perfil")),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Center(
            child: CircleAvatar(
              radius: 44,
              backgroundColor: AppTheme.primary,
              child: Text(
                (user?.fullName.isNotEmpty ?? false) ? user!.fullName[0].toUpperCase() : "?",
                style: const TextStyle(color: Colors.white, fontSize: 32, fontWeight: FontWeight.bold),
              ),
            ),
          ),
          const SizedBox(height: 12),
          Center(child: Text(user?.fullName ?? "", style: Theme.of(context).textTheme.titleLarge)),
          Center(child: Text(user?.email ?? "", style: const TextStyle(color: Colors.grey))),
          const SizedBox(height: 32),
          _tile(context, Icons.card_travel, "Mis viajes", () => context.push("/trips")),
          _tile(context, Icons.favorite_border, "Favoritos", () => context.push("/favorites")),
          _tile(context, Icons.notifications_none, "Notificaciones", () => context.push("/notifications")),
          _tile(context, Icons.settings_outlined, "Configuración", () => context.push("/settings")),
          const Divider(height: 32),
          _tile(
            context,
            Icons.logout,
            "Cerrar sesión",
            () async {
              await ref.read(authProvider.notifier).logout();
              if (context.mounted) context.go("/login");
            },
            color: Colors.red,
          ),
        ],
      ),
    );
  }

  Widget _tile(BuildContext context, IconData icon, String label, VoidCallback onTap, {Color? color}) {
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: ListTile(
        leading: Icon(icon, color: color ?? AppTheme.primary),
        title: Text(label, style: TextStyle(color: color)),
        trailing: const Icon(Icons.chevron_right),
        onTap: onTap,
      ),
    );
  }
}
