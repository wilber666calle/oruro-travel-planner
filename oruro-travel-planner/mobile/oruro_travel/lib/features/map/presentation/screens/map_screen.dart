import "package:flutter/material.dart";
import "package:flutter_riverpod/flutter_riverpod.dart";
import "package:flutter_map/flutter_map.dart";
import "package:latlong2/latlong.dart";
import "../../../places/presentation/providers/places_provider.dart";
import "../../../../shared/widgets/state_widgets.dart";
import "../../../../core/theme/app_theme.dart";

/// Pantalla de mapa. Usa OpenStreetMap vía flutter_map (sin necesidad de
/// API key), consumiendo lugares reales del backend. Para cambiar a
/// Google Maps, ver docs/WHERE_TO_CHANGE.md.
class MapScreen extends ConsumerWidget {
  const MapScreen({super.key});

  static const orurocenter = LatLng(-17.9833, -67.1500);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final placesAsync = ref.watch(placesProvider);

    return Scaffold(
      appBar: AppBar(title: const Text("Mapa de Oruro")),
      body: placesAsync.when(
        loading: () => const LoadingView(),
        error: (err, _) => ErrorStateView(message: err.toString()),
        data: (places) {
          return FlutterMap(
            options: const MapOptions(initialCenter: orurocenter, initialZoom: 13.5),
            children: [
              TileLayer(
                urlTemplate: "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
                userAgentPackageName: "com.orurotravel.oruro_travel",
              ),
              MarkerLayer(
                markers: places
                    .map((p) => Marker(
                          point: LatLng(p.latitude, p.longitude),
                          width: 40,
                          height: 40,
                          child: Tooltip(
                            message: p.name,
                            child: const Icon(Icons.location_on, color: AppTheme.primary, size: 36),
                          ),
                        ))
                    .toList(),
              ),
            ],
          );
        },
      ),
    );
  }
}
