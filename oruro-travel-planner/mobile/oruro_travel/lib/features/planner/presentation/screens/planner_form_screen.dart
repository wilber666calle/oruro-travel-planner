import "package:flutter/material.dart";
import "package:flutter_riverpod/flutter_riverpod.dart";
import "package:go_router/go_router.dart";
import "../providers/planner_provider.dart";
import "../../../../core/theme/app_theme.dart";

const _interestOptions = {
  "cultura": "Cultura",
  "historia": "Historia",
  "naturaleza": "Naturaleza",
  "gastronomia": "Gastronomía",
  "carnaval": "Carnaval",
  "compras": "Compras",
  "aventura": "Aventura",
  "descanso": "Descanso",
};

const _tourismTypes = ["Cultural", "Aventura", "Relax", "Gastronómico", "Familiar"];

/// Formulario "Generar viaje" + "Configuración del viaje" en un solo flujo
/// guiado (según UX_FLOW del proyecto: Generar viaje -> Preferencias ->
/// Generar itinerario).
class PlannerFormScreen extends ConsumerWidget {
  const PlannerFormScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final form = ref.watch(plannerFormProvider);
    final notifier = ref.read(plannerFormProvider.notifier);
    final generateState = ref.watch(generateItineraryProvider);

    ref.listen(generateItineraryProvider, (prev, next) {
      if (next.result != null && prev?.result != next.result) {
        context.push("/itinerary/result");
      }
    });

    return Scaffold(
      appBar: AppBar(title: const Text("Generar mi viaje")),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text("¿Cuántos días tienes?", style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            Row(
              children: [
                Expanded(
                  child: Slider(
                    value: form.days.toDouble(),
                    min: 1,
                    max: 7,
                    divisions: 6,
                    label: "${form.days} día(s)",
                    activeColor: AppTheme.primary,
                    onChanged: (v) => notifier.setDays(v.round()),
                  ),
                ),
                Text("${form.days} día(s)"),
              ],
            ),
            const SizedBox(height: 12),
            Text("Fecha de inicio", style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            OutlinedButton.icon(
              icon: const Icon(Icons.calendar_today, size: 18),
              label: Text("${form.startDate.day}/${form.startDate.month}/${form.startDate.year}"),
              onPressed: () async {
                final picked = await showDatePicker(
                  context: context,
                  initialDate: form.startDate,
                  firstDate: DateTime.now(),
                  lastDate: DateTime.now().add(const Duration(days: 365)),
                );
                if (picked != null) notifier.setStartDate(picked);
              },
            ),
            const SizedBox(height: 20),
            Text("Horario diario", style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            Row(
              children: [
                Expanded(
                  child: OutlinedButton.icon(
                    icon: const Icon(Icons.schedule, size: 18),
                    label: Text("Inicio: ${form.startTime}"),
                    onPressed: () async {
                      final t = await showTimePicker(context: context, initialTime: const TimeOfDay(hour: 9, minute: 0));
                      if (t != null) notifier.setStartTime("${t.hour.toString().padLeft(2, "0")}:${t.minute.toString().padLeft(2, "0")}");
                    },
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: OutlinedButton.icon(
                    icon: const Icon(Icons.schedule, size: 18),
                    label: Text("Fin: ${form.endTime}"),
                    onPressed: () async {
                      final t = await showTimePicker(context: context, initialTime: const TimeOfDay(hour: 19, minute: 0));
                      if (t != null) notifier.setEndTime("${t.hour.toString().padLeft(2, "0")}:${t.minute.toString().padLeft(2, "0")}");
                    },
                  ),
                ),
              ],
            ),
            const SizedBox(height: 20),
            Text("Presupuesto aproximado (Bs.)", style: Theme.of(context).textTheme.titleMedium),
            Slider(
              value: form.budgetBob,
              min: 0,
              max: 2000,
              divisions: 40,
              activeColor: AppTheme.primary,
              label: "Bs. ${form.budgetBob.toStringAsFixed(0)}",
              onChanged: notifier.setBudget,
            ),
            Text("Bs. ${form.budgetBob.toStringAsFixed(0)}", style: const TextStyle(fontWeight: FontWeight.bold)),
            const SizedBox(height: 20),
            Text("Tipo de turismo", style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              children: _tourismTypes.map((t) {
                return ChoiceChip(
                  label: Text(t),
                  selected: form.tourismType == t,
                  onSelected: (_) => notifier.setTourismType(t),
                );
              }).toList(),
            ),
            const SizedBox(height: 20),
            Text("Tus intereses", style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: _interestOptions.entries.map((e) {
                final selected = form.interests.contains(e.key);
                return FilterChip(
                  label: Text(e.value),
                  selected: selected,
                  selectedColor: AppTheme.primary.withOpacity(0.2),
                  onSelected: (_) => notifier.toggleInterest(e.key),
                );
              }).toList(),
            ),
            if (generateState.errorMessage != null) ...[
              const SizedBox(height: 16),
              Text(generateState.errorMessage!, style: const TextStyle(color: Colors.red)),
            ],
            const SizedBox(height: 32),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                icon: generateState.isLoading
                    ? const SizedBox(height: 18, width: 18, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                    : const Icon(Icons.auto_awesome),
                label: Text(generateState.isLoading ? "Generando..." : "Generar itinerario"),
                onPressed: generateState.isLoading
                    ? null
                    : () => ref.read(generateItineraryProvider.notifier).generate(save: true),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
