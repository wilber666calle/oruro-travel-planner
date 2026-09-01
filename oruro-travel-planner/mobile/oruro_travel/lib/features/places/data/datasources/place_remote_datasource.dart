import "package:dio/dio.dart";
import "../../../../core/network/api_client.dart";
import "../../../../core/error/exceptions.dart";
import "../../../../shared/models/place_model.dart";

/// Responsabilidad: llama a los endpoints reales /places y /categories.
class PlaceRemoteDatasource {
  final _dio = ApiClient.instance.dio;

  Future<List<PlaceModel>> listPlaces({int? categoryId, String? search}) async {
    try {
      final response = await _dio.get("/places", queryParameters: {
        if (categoryId != null) "category_id": categoryId,
        if (search != null && search.isNotEmpty) "search": search,
      });
      final items = response.data["items"] as List;
      return items.map((e) => PlaceModel.fromJson(e as Map<String, dynamic>)).toList();
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<PlaceModel> getPlace(int id) async {
    try {
      final response = await _dio.get("/places/$id");
      return PlaceModel.fromJson(response.data);
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<List<Map<String, dynamic>>> listCategories() async {
    try {
      final response = await _dio.get("/categories");
      return (response.data["items"] as List).cast<Map<String, dynamic>>();
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  ApiException _mapError(DioException e) {
    if (e.response == null) {
      return ApiException(message: "No se pudo conectar al backend. Revisa API_BASE_URL en api_config.dart");
    }
    final data = e.response?.data;
    final message = (data is Map && data["message"] != null) ? data["message"].toString() : "Ocurrió un error.";
    return ApiException(message: message, statusCode: e.response?.statusCode);
  }
}
