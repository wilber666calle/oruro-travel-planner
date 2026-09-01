import "package:dio/dio.dart";
import "../../../../core/network/api_client.dart";
import "../../../../core/error/exceptions.dart";

class FavoriteRemoteDatasource {
  final _dio = ApiClient.instance.dio;

  Future<List<Map<String, dynamic>>> listFavorites() async {
    try {
      final response = await _dio.get("/favorites");
      return (response.data["items"] as List).cast<Map<String, dynamic>>();
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<void> addFavorite(int placeId) async {
    try {
      await _dio.post("/favorites", data: {"place_id": placeId});
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<void> removeFavorite(int placeId) async {
    try {
      await _dio.delete("/favorites/$placeId");
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  ApiException _mapError(DioException e) {
    final data = e.response?.data;
    final message = (data is Map && data["message"] != null) ? data["message"].toString() : "Ocurrió un error.";
    return ApiException(message: message, statusCode: e.response?.statusCode);
  }
}
