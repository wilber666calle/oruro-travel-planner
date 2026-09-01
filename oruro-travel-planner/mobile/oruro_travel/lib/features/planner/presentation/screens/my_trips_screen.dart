import "package:flutter/material.dart";
import "package:flutter_riverpod/flutter_riverpod.dart";
import "package:go_router/go_router.dart";
import "../providers/planner_provider.dart";
import "../../../../shared/widgets/state_widgets.dart";
import "../../../../shared/widgets/skeleton_card.dart";
import "../../../../core/theme/app_theme.dart";

class MyTripsScreen extends ConsumerWidget {
  const MyTripsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final tripsAsync = ref.watch(myItinerariesProvider);

    return Scaffold(
      appBar: AppBar(title: const Text("Mis viajes")),
      body: tripsAsync.when(
        loading: () => ListView(children: List.generate(3, (_) => const SkeletonCard())),
        error: (err, _) => ErrorStateView(message: err.toString(), onRetry: () => ref.invalidate(myItinerariesProvider)),
        data: (trips) {
          if (trips.isEmpty) {
            return EmptyStateView(
              icon: Icons.card_travel,
              title: "Aún no tienes viajes",
              subtitle: "Genera tu primer itinerario personalizado para Oruro.",
              action: ElevatedButton(onPressed: () => context.push("/planner/generate"), child: const Text("Generar viaje")),
            );
          }
          return ListView.builder(
            padding: const EdgeInsets.all(16),
            itemCount: trips.length,
            itemBuilder: (context, i) {
              final t = trips[i];
              return Card(
                margin: const EdgeInsets.only(bottom: 10),
                child: ListTile(
                  leading: const CircleAvatar(backgroundColor: AppTheme.primary, child: Icon(Icons.map, color: Colors.white)),
                  title: Text(t.title),
                  subtitle: Text("${t.days} día(s) · desde ${t.startDate} · Bs. ${t.budgetBob.toStringAsFixed(0)}"),
                  trailing: const Icon(Icons.chevron_right),
                  onTap: () => context.push("/itinerary/${t.id}"),
                ),
              );
            },
          );
        },
      ),
    );
  }
}
