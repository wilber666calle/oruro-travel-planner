import "package:flutter_riverpod/flutter_riverpod.dart";
import "../../data/datasources/favorite_remote_datasource.dart";

final favoriteDatasourceProvider = Provider((ref) => FavoriteRemoteDatasource());

final favoritesProvider = FutureProvider<List<Map<String, dynamic>>>((ref) async {
  return ref.read(favoriteDatasourceProvider).listFavorites();
});

final favoriteIdsProvider = Provider<Set<int>>((ref) {
  final async = ref.watch(favoritesProvider);
  return async.maybeWhen(
    data: (items) => items.map((e) => e["place_id"] as int).toSet(),
    orElse: () => <int>{},
  );
});

class FavoriteActions {
  FavoriteActions(this.ref);
  final Ref ref;

  Future<void> toggle(int placeId, bool isFavorite) async {
    final ds = ref.read(favoriteDatasourceProvider);
    if (isFavorite) {
      await ds.removeFavorite(placeId);
    } else {
      await ds.addFavorite(placeId);
    }
    ref.invalidate(favoritesProvider);
  }
}

final favoriteActionsProvider = Provider((ref) => FavoriteActions(ref));
