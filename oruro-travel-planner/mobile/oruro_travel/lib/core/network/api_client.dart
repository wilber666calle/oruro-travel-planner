import 'package:dio/dio.dart';
import 'package:pretty_dio_logger/pretty_dio_logger.dart';

import '../config/api_config.dart';
import 'token_storage.dart';

/// Cliente HTTP principal de la app.
///
/// Responsabilidad:
/// Centraliza TODA la comunicación con el backend Flask real (nunca datos
/// simulados). Adjunta el JWT automáticamente y refresca el access token
/// cuando expira (401), reintentando la petición original una sola vez.
///
/// Modificar cuando:
/// Se necesite cambiar configuración general de HTTP (timeouts, headers
/// globales, manejo de refresh token).
///
/// No modificar para:
/// Crear endpoints individuales — eso va en el datasource correspondiente
/// dentro de cada feature (lib/features/<feature>/data/datasources/).
class ApiClient {
  ApiClient._internal() {
    _dio = Dio(
      BaseOptions(
        baseUrl: ApiConfig.apiBaseUrl,
        connectTimeout: ApiConfig.connectTimeout,
        receiveTimeout: ApiConfig.receiveTimeout,
        headers: {'Content-Type': 'application/json'},
      ),
    );

    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await TokenStorage.instance.accessToken;
          if (token != null && !options.path.contains('/auth/login') && !options.path.contains('/auth/register')) {
            options.headers['Authorization'] = 'Bearer $token';
          }
          handler.next(options);
        },
        onError: (DioException error, handler) async {
          final isUnauthorized = error.response?.statusCode == 401;
          final isRefreshCall = error.requestOptions.path.contains('/auth/refresh');

          if (isUnauthorized && !isRefreshCall) {
            final refreshed = await _tryRefreshToken();
            if (refreshed) {
              final newToken = await TokenStorage.instance.accessToken;
              final retryOptions = error.requestOptions;
              retryOptions.headers['Authorization'] = 'Bearer $newToken';
              try {
                final response = await _dio.fetch(retryOptions);
                return handler.resolve(response);
              } catch (_) {
                // Si el reintento también falla, seguimos con el error original.
              }
            } else {
              await TokenStorage.instance.clear();
            }
          }
          handler.next(error);
        },
      ),
    );

    _dio.interceptors.add(
      PrettyDioLogger(
        requestHeader: false,
        requestBody: true,
        responseBody: true,
        error: true,
        compact: true,
      ),
    );
  }

  static final ApiClient instance = ApiClient._internal();
  late final Dio _dio;

  Dio get dio => _dio;

  Future<bool> _tryRefreshToken() async {
    final refreshToken = await TokenStorage.instance.refreshToken;
    if (refreshToken == null) return false;
    try {
      final response = await Dio(BaseOptions(baseUrl: ApiConfig.apiBaseUrl)).post(
        '/auth/refresh',
        data: {'refresh_token': refreshToken},
      );
      final newAccessToken = response.data['access_token'] as String;
      await TokenStorage.instance.saveAccessToken(newAccessToken);
      return true;
    } catch (_) {
      return false;
    }
  }
}
