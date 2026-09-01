/// Excepciones de dominio/aplicación usadas en toda la app.
class ApiException implements Exception {
  final String message;
  final int? statusCode;
  final String? errorCode;

  ApiException({required this.message, this.statusCode, this.errorCode});

  @override
  String toString() => message;
}

class NetworkException implements Exception {
  final String message;
  NetworkException([this.message = "No se pudo conectar al servidor. Verifica tu conexión o la URL del backend en api_config.dart"]);

  @override
  String toString() => message;
}
