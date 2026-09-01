import "package:dio/dio.dart";
import "../../../../core/network/api_client.dart";
import "../../../../core/network/token_storage.dart";
import "../../../../core/error/exceptions.dart";
import "../../../../shared/models/user_model.dart";

/// Responsabilidad: única capa que llama a los endpoints /auth/* del
/// backend Flask real. No hay datos simulados: cada método hace una
/// petición HTTP de verdad contra ApiConfig.apiBaseUrl.
class AuthRemoteDatasource {
  final _dio = ApiClient.instance.dio;

  Future<UserModel> register({
    required String email,
    required String password,
    required String fullName,
  }) async {
    try {
      final response = await _dio.post("/auth/register", data: {
        "email": email,
        "password": password,
        "full_name": fullName,
      });
      await TokenStorage.instance.saveTokens(
        accessToken: response.data["access_token"],
        refreshToken: response.data["refresh_token"],
      );
      return UserModel.fromJson(response.data["user"]);
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<UserModel> login({required String email, required String password}) async {
    try {
      final response = await _dio.post("/auth/login", data: {
        "email": email,
        "password": password,
      });
      await TokenStorage.instance.saveTokens(
        accessToken: response.data["access_token"],
        refreshToken: response.data["refresh_token"],
      );
      return UserModel.fromJson(response.data["user"]);
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<UserModel> getProfile() async {
    try {
      final response = await _dio.get("/auth/me");
      return UserModel.fromJson(response.data);
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<UserModel> updateProfile(String fullName) async {
    try {
      final response = await _dio.put("/auth/me", data: {"full_name": fullName});
      return UserModel.fromJson(response.data);
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<void> logout() async {
    try {
      await _dio.post("/auth/logout");
    } catch (_) {
      // Aunque falle la llamada de red, siempre limpiamos la sesión local.
    } finally {
      await TokenStorage.instance.clear();
    }
  }

  ApiException _mapError(DioException e) {
    if (e.response == null) {
      return ApiException(message: "No se pudo conectar al backend. Revisa API_BASE_URL en api_config.dart");
    }
    final data = e.response?.data;
    final message = (data is Map && data["message"] != null)
        ? data["message"].toString()
        : "Ocurrió un error. Intenta nuevamente.";
    return ApiException(message: message, statusCode: e.response?.statusCode, errorCode: data is Map ? data["error"]?.toString() : null);
  }
}
