import "package:flutter/material.dart";
import "package:flutter_riverpod/flutter_riverpod.dart";
import "package:go_router/go_router.dart";
import "../providers/favorites_provider.dart";
import "../../../../shared/widgets/state_widgets.dart";
import "../../../../shared/widgets/skeleton_card.dart";
import "../../../../core/theme/app_theme.dart";

class FavoritesScreen extends ConsumerWidget {
  const FavoritesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final favoritesAsync = ref.watch(favoritesProvider);

    return Scaffold(
      appBar: AppBar(title: const Text("Mis favoritos")),
      body: favoritesAsync.when(
        loading: () => ListView(children: List.generate(3, (_) => const SkeletonCard())),
        error: (err, _) => ErrorStateView(message: err.toString(), onRetry: () => ref.invalidate(favoritesProvider)),
        data: (items) {
          if (items.isEmpty) {
            return const EmptyStateView(
              icon: Icons.favorite_border,
              title: "Sin favoritos todavía",
              subtitle: "Toca el corazón en cualquier lugar para guardarlo aquí.",
            );
          }
          return ListView.builder(
            padding: const EdgeInsets.all(16),
            itemCount: items.length,
            itemBuilder: (context, i) {
              final f = items[i];
              return Card(
                margin: const EdgeInsets.only(bottom: 8),
                child: ListTile(
                  leading: const CircleAvatar(backgroundColor: AppTheme.accent, child: Icon(Icons.place, color: Colors.white)),
                  title: Text(f["place_name"] ?? "Lugar"),
                  trailing: IconButton(
                    icon: const Icon(Icons.favorite, color: AppTheme.primary),
                    onPressed: () => ref.read(favoriteActionsProvider).toggle(f["place_id"], true),
                  ),
                  onTap: () => context.push("/places/${f["place_id"]}"),
                ),
              );
            },
          );
        },
      ),
    );
  }
}
