import "package:flutter/material.dart";
import "package:go_router/go_router.dart";
import "../../core/theme/app_theme.dart";

/// Shell con navegación inferior (Home, Explorar, Mis viajes, Favoritos, Perfil).
/// Responsabilidad: layout compartido de las pantallas principales autenticadas.
class AppShell extends StatelessWidget {
  final Widget child;
  final String location;

  const AppShell({super.key, required this.child, required this.location});

  int _indexForLocation(String location) {
    if (location.startsWith("/explore")) return 1;
    if (location.startsWith("/trips")) return 2;
    if (location.startsWith("/favorites")) return 3;
    if (location.startsWith("/profile")) return 4;
    return 0;
  }

  @override
  Widget build(BuildContext context) {
    final index = _indexForLocation(location);

    return Scaffold(
      body: child,
      bottomNavigationBar: NavigationBar(
        selectedIndex: index,
        onDestinationSelected: (i) {
          switch (i) {
            case 0:
              context.go("/home");
              break;
            case 1:
              context.go("/explore");
              break;
            case 2:
              context.go("/trips");
              break;
            case 3:
              context.go("/favorites");
              break;
            case 4:
              context.go("/profile");
              break;
          }
        },
        indicatorColor: AppTheme.primary.withOpacity(0.15),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.home_outlined), selectedIcon: Icon(Icons.home), label: "Inicio"),
          NavigationDestination(icon: Icon(Icons.explore_outlined), selectedIcon: Icon(Icons.explore), label: "Explorar"),
          NavigationDestination(icon: Icon(Icons.card_travel_outlined), selectedIcon: Icon(Icons.card_travel), label: "Mis viajes"),
          NavigationDestination(icon: Icon(Icons.favorite_border), selectedIcon: Icon(Icons.favorite), label: "Favoritos"),
          NavigationDestination(icon: Icon(Icons.person_outline), selectedIcon: Icon(Icons.person), label: "Perfil"),
        ],
      ),
    );
  }
}
