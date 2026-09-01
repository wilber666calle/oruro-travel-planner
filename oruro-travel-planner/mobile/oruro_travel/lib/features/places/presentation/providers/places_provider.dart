import "package:flutter_riverpod/flutter_riverpod.dart";
import "../../data/datasources/place_remote_datasource.dart";
import "../../../../shared/models/place_model.dart";

final placeDatasourceProvider = Provider((ref) => PlaceRemoteDatasource());

final categoriesProvider = FutureProvider<List<Map<String, dynamic>>>((ref) async {
  return ref.read(placeDatasourceProvider).listCategories();
});

final selectedCategoryProvider = StateProvider<int?>((ref) => null);
final searchQueryProvider = StateProvider<String>((ref) => "");

final placesProvider = FutureProvider<List<PlaceModel>>((ref) async {
  final categoryId = ref.watch(selectedCategoryProvider);
  final search = ref.watch(searchQueryProvider);
  return ref.read(placeDatasourceProvider).listPlaces(categoryId: categoryId, search: search);
});

final placeDetailProvider = FutureProvider.family<PlaceModel, int>((ref, id) async {
  return ref.read(placeDatasourceProvider).getPlace(id);
});
