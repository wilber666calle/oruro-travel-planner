import "package:flutter/material.dart";
import "package:flutter_riverpod/flutter_riverpod.dart";
import "package:go_router/go_router.dart";
import "../../../places/presentation/providers/places_provider.dart";
import "../../../../core/theme/app_theme.dart";
import "../../../../shared/widgets/skeleton_card.dart";
import "../../../../shared/widgets/state_widgets.dart";

class ExploreScreen extends ConsumerWidget {
  const ExploreScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final placesAsync = ref.watch(placesProvider);
    final categoriesAsync = ref.watch(categoriesProvider);
    final selectedCategory = ref.watch(selectedCategoryProvider);

    return Scaffold(
      appBar: AppBar(title: const Text("Explorar Oruro")),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            child: TextField(
              decoration: InputDecoration(
                hintText: "Buscar lugares...",
                prefixIcon: const Icon(Icons.search),
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(14)),
              ),
              onSubmitted: (v) => ref.read(searchQueryProvider.notifier).state = v,
            ),
          ),
          categoriesAsync.when(
            loading: () => const SizedBox(height: 40),
            error: (_, __) => const SizedBox(height: 40),
            data: (categories) => SizedBox(
              height: 44,
              child: ListView(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 16),
                children: [
                  ChoiceChip(
                    label: const Text("Todos"),
                    selected: selectedCategory == null,
                    onSelected: (_) => ref.read(selectedCategoryProvider.notifier).state = null,
                  ),
                  const SizedBox(width: 8),
                  ...categories.map((c) => Padding(
                        padding: const EdgeInsets.only(right: 8),
                        child: ChoiceChip(
                          label: Text(c["name"]),
                          selected: selectedCategory == c["id"],
                          onSelected: (_) => ref.read(selectedCategoryProvider.notifier).state = c["id"],
                        ),
                      )),
                ],
              ),
            ),
          ),
          const SizedBox(height: 8),
          Expanded(
            child: placesAsync.when(
              loading: () => ListView(children: List.generate(4, (_) => const SkeletonCard())),
              error: (err, _) => ErrorStateView(message: err.toString(), onRetry: () => ref.invalidate(placesProvider)),
              data: (places) {
                if (places.isEmpty) {
                  return const EmptyStateView(icon: Icons.search_off, title: "Sin resultados", subtitle: "Prueba con otro filtro o búsqueda.");
                }
                return ListView.builder(
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  itemCount: places.length,
                  itemBuilder: (context, i) {
                    final p = places[i];
                    return Card(
                      margin: const EdgeInsets.symmetric(vertical: 6),
                      child: ListTile(
                        onTap: () => context.push("/places/${p.id}"),
                        leading: CircleAvatar(backgroundColor: AppTheme.accent.withOpacity(0.2), child: const Icon(Icons.place, color: AppTheme.primary)),
                        title: Text(p.name),
                        subtitle: Text(p.description, maxLines: 2, overflow: TextOverflow.ellipsis),
                        trailing: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            const Icon(Icons.star, size: 16, color: AppTheme.accent),
                            Text(p.ratingAvg.toStringAsFixed(1), style: const TextStyle(fontSize: 12)),
                          ],
                        ),
                      ),
                    );
                  },
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
