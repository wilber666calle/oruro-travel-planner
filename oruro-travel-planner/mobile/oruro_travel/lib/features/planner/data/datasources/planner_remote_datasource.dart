import "package:dio/dio.dart";
import "../../../../core/network/api_client.dart";
import "../../../../core/error/exceptions.dart";
import "../../../../shared/models/itinerary_model.dart";

class PlannerGenerateResult {
  final ItineraryModel itinerary;
  final List<Map<String, dynamic>> warnings;
  final bool aiUsed;
  final String? aiExplanation;

  PlannerGenerateResult({
    required this.itinerary,
    required this.warnings,
    required this.aiUsed,
    this.aiExplanation,
  });
}

/// Responsabilidad: llama al endpoint real POST /planner/generate del
/// backend Flask, que ejecuta el motor de recomendación determinístico
/// (con IA opcional si está configurada en el .env del backend).
class PlannerRemoteDatasource {
  final _dio = ApiClient.instance.dio;

  Future<PlannerGenerateResult> generate({
    required int days,
    required String startDate, // yyyy-MM-dd
    required String startTime, // HH:mm
    required String endTime, // HH:mm
    required double budgetBob,
    required List<String> interests,
    String? tourismType,
    bool save = false,
  }) async {
    try {
      final response = await _dio.post("/planner/generate", data: {
        "days": days,
        "start_date": startDate,
        "start_time": startTime,
        "end_time": endTime,
        "budget_bob": budgetBob,
        "interests": interests,
        "tourism_type": tourismType,
        "use_ai_explanations": true,
        "save": save,
      });
      return PlannerGenerateResult(
        itinerary: ItineraryModel.fromJson(response.data["itinerary"]),
        warnings: (response.data["warnings"] as List).cast<Map<String, dynamic>>(),
        aiUsed: response.data["ai_used"] as bool? ?? false,
        aiExplanation: response.data["ai_explanation"] as String?,
      );
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<List<ItineraryModel>> listMyItineraries() async {
    try {
      final response = await _dio.get("/itineraries");
      return (response.data["items"] as List).map((e) => ItineraryModel.fromJson(e)).toList();
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<ItineraryModel> getItinerary(int id) async {
    try {
      final response = await _dio.get("/itineraries/$id");
      return ItineraryModel.fromJson(response.data);
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  Future<void> deleteItinerary(int id) async {
    try {
      await _dio.delete("/itineraries/$id");
    } on DioException catch (e) {
      throw _mapError(e);
    }
  }

  ApiException _mapError(DioException e) {
    if (e.response == null) {
      return ApiException(message: "No se pudo conectar al backend. Revisa API_BASE_URL en api_config.dart");
    }
    final data = e.response?.data;
    final message = (data is Map && data["message"] != null) ? data["message"].toString() : "Ocurrió un error al generar el itinerario.";
    return ApiException(message: message, statusCode: e.response?.statusCode);
  }
}
