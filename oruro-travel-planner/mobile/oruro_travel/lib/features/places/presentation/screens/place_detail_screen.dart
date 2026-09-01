import "package:flutter/material.dart";
import "package:flutter_riverpod/flutter_riverpod.dart";
import "../providers/places_provider.dart";
import "../../../favorites/presentation/providers/favorites_provider.dart";
import "../../../../core/theme/app_theme.dart";
import "../../../../shared/widgets/state_widgets.dart";

class PlaceDetailScreen extends ConsumerWidget {
  final int placeId;
  const PlaceDetailScreen({super.key, required this.placeId});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final placeAsync = ref.watch(placeDetailProvider(placeId));
    final favoriteIds = ref.watch(favoriteIdsProvider);
    final isFavorite = favoriteIds.contains(placeId);

    return Scaffold(
      body: placeAsync.when(
        loading: () => const LoadingView(),
        error: (err, _) => ErrorStateView(message: err.toString(), onRetry: () => ref.invalidate(placeDetailProvider(placeId))),
        data: (place) => CustomScrollView(
          slivers: [
            SliverAppBar(
              expandedHeight: 260,
              pinned: true,
              backgroundColor: AppTheme.primary,
              flexibleSpace: FlexibleSpaceBar(
                background: _PlaceHeaderImage(imageUrl: place.imageUrl),
              ),
              actions: [
                IconButton(
                  icon: Icon(isFavorite ? Icons.favorite : Icons.favorite_border, color: Colors.white),
                  onPressed: () => ref.read(favoriteActionsProvider).toggle(placeId, isFavorite),
                ),
              ],
            ),
            SliverToBoxAdapter(
              child: Padding(
                padding: const EdgeInsets.all(20),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(place.name, style: Theme.of(context).textTheme.headlineMedium),
                    const SizedBox(height: 4),
                    Row(
                      children: [
                        const Icon(Icons.star, color: AppTheme.accent, size: 18),
                        Text(" ${place.ratingAvg.toStringAsFixed(1)} (${place.ratingCount} reseñas)"),
                        const Spacer(),
                        if (place.isDemoData)
                          Chip(label: const Text("Dato demo", style: TextStyle(fontSize: 11)), padding: EdgeInsets.zero, visualDensity: VisualDensity.compact),
                      ],
                    ),
                    const SizedBox(height: 16),
                    Container(
                      padding: const EdgeInsets.symmetric(vertical: 12),
                      decoration: BoxDecoration(
                        color: AppTheme.surfaceContainer,
                        borderRadius: BorderRadius.circular(16),
                      ),
                      child: Row(
                        children: [
                          Expanded(child: _infoTile(Icons.attach_money, "Bs. ${place.priceBob.toStringAsFixed(0)}", "Precio")),
                          Expanded(child: _infoTile(Icons.timer_outlined, "${place.averageVisitMinutes} min", "Visita")),
                          Expanded(child: _infoTile(Icons.schedule, place.openingTime != null ? "${place.openingTime}-${place.closingTime}" : "24h", "Horario")),
                        ],
                      ),
                    ),
                    const SizedBox(height: 20),
                    Text("Sobre este lugar", style: Theme.of(context).textTheme.titleLarge),
                    const SizedBox(height: 8),
                    Text(place.description, style: const TextStyle(height: 1.5)),
                    const SizedBox(height: 20),
                    Text("Dirección", style: Theme.of(context).textTheme.titleLarge),
                    const SizedBox(height: 8),
                    Row(children: [const Icon(Icons.location_on_outlined, size: 18), const SizedBox(width: 6), Expanded(child: Text(place.address))]),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _infoTile(IconData icon, String value, String label) {
    return Column(
      children: [
        Icon(icon, color: AppTheme.primary),
        const SizedBox(height: 4),
        Text(value, style: const TextStyle(fontWeight: FontWeight.bold)),
        Text(label, style: const TextStyle(fontSize: 12, color: Colors.grey)),
      ],
    );
  }
}

/// Header con la foto real del lugar. Si no hay `imageUrl`, o la carga
/// falla (sin internet, URL rota, etc.), cae de vuelta al ícono genérico
/// para que la pantalla nunca se vea rota.
class _PlaceHeaderImage extends StatelessWidget {
  final String? imageUrl;
  const _PlaceHeaderImage({required this.imageUrl});

  bool get _isWikimedia => imageUrl?.contains("wikimedia.org") ?? false;

  @override
  Widget build(BuildContext context) {
    if (imageUrl == null || imageUrl!.isEmpty) {
      return const _FallbackHeader();
    }

    return Stack(
      fit: StackFit.expand,
      children: [
        Image.network(
          imageUrl!,
          fit: BoxFit.cover,
          loadingBuilder: (context, child, progress) {
            if (progress == null) return child;
            return Container(
              color: AppTheme.primary.withOpacity(0.15),
              child: const Center(
                child: CircularProgressIndicator(strokeWidth: 2),
              ),
            );
          },
          errorBuilder: (context, error, stackTrace) => const _FallbackHeader(),
        ),
        // Degradado inferior para que los controles del AppBar se lean bien
        // sobre cualquier foto, clara u oscura.
        Positioned(
          left: 0,
          right: 0,
          bottom: 0,
          height: 90,
          child: DecoratedBox(
            decoration: BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
                colors: [Colors.transparent, Colors.black.withOpacity(0.45)],
              ),
            ),
          ),
        ),
        if (_isWikimedia)
          Positioned(
            right: 10,
            bottom: 10,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
              decoration: BoxDecoration(
                color: Colors.black.withOpacity(0.55),
                borderRadius: BorderRadius.circular(6),
              ),
              child: const Text(
                "Foto: Wikimedia Commons",
                style: TextStyle(color: Colors.white70, fontSize: 10),
              ),
            ),
          ),
      ],
    );
  }
}

class _FallbackHeader extends StatelessWidget {
  const _FallbackHeader();

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [AppTheme.primary, AppTheme.primary.withOpacity(0.7)],
        ),
      ),
      child: const Center(
        child: Icon(Icons.landscape, color: Colors.white, size: 72),
      ),
    );
  }
}