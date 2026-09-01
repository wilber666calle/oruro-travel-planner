import "package:flutter/material.dart";
import "package:flutter_riverpod/flutter_riverpod.dart";
import "package:go_router/go_router.dart";
import "../providers/planner_provider.dart";
import "../../../../core/theme/app_theme.dart";

/// Pantalla "Itinerario": muestra el resultado devuelto por el backend
/// real (POST /planner/generate), agrupado por día, con advertencias
/// del motor de recomendación si las hubo (ej: presupuesto excedido).
class ItineraryResultScreen extends ConsumerWidget {
  const ItineraryResultScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(generateItineraryProvider);
    final result = state.result;

    if (result == null) {
      return const Scaffold(body: Center(child: Text("No hay itinerario generado todavía.")));
    }

    final itinerary = result.itinerary;
    final byDay = itinerary.itemsByDay;

    return Scaffold(
      appBar: AppBar(
        title: Text(itinerary.title),
        actions: [
          IconButton(icon: const Icon(Icons.map_outlined), onPressed: () => context.push("/map")),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (result.warnings.isNotEmpty)
            Card(
              color: Colors.amber.shade50,
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Row(children: [Icon(Icons.info_outline, color: Colors.amber), SizedBox(width: 8), Text("Notas del planificador", style: TextStyle(fontWeight: FontWeight.bold))]),
                    const SizedBox(height: 6),
                    ...result.warnings.map((w) => Text("• Día ${w["day"]}: ${w["message"]}", style: const TextStyle(fontSize: 13))),
                  ],
                ),
              ),
            ),
          if (result.aiUsed && result.aiExplanation != null) ...[
            const SizedBox(height: 12),
            Card(
              color: AppTheme.secondary.withOpacity(0.08),
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Icon(Icons.auto_awesome, color: AppTheme.secondary, size: 18),
                    const SizedBox(width: 8),
                    Expanded(child: Text(result.aiExplanation!, style: const TextStyle(fontStyle: FontStyle.italic))),
                  ],
                ),
              ),
            ),
          ],
          const SizedBox(height: 16),
          ...List.generate(itinerary.days, (i) {
            final day = i + 1;
            final items = byDay[day] ?? [];
            return Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text("DÍA $day", style: Theme.of(context).textTheme.titleLarge?.copyWith(color: AppTheme.primary)),
                const SizedBox(height: 8),
                if (items.isEmpty)
                  const Padding(padding: EdgeInsets.only(bottom: 16), child: Text("Sin actividades programadas para este día.")),
                ...items.map((item) => Card(
                      margin: const EdgeInsets.only(bottom: 8),
                      child: ListTile(
                        leading: CircleAvatar(
                          backgroundColor: AppTheme.primary.withOpacity(0.15),
                          child: Text(item.startTime, style: const TextStyle(fontSize: 10, color: AppTheme.primary, fontWeight: FontWeight.bold)),
                        ),
                        title: Text(item.notes ?? "Lugar #${item.placeId}"),
                        subtitle: Text("${item.startTime} - ${item.endTime}"),
                        trailing: item.placeId != null ? const Icon(Icons.chevron_right) : null,
                        onTap: item.placeId != null ? () => context.push("/places/${item.placeId}") : null,
                      ),
                    )),
                const SizedBox(height: 12),
              ],
            );
          }),
        ],
      ),
    );
  }
}
