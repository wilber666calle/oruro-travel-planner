/// ============================================================
/// CONFIGURACIÓN CENTRAL DE LA API — ORURO TRAVEL PLANNER
/// ============================================================
///
/// Este es el ÚNICO archivo donde debes cambiar la URL base del backend.
///
/// Se selecciona automáticamente según el flavor de build (--dart-define),
/// pero puedes forzar un valor editando `_manualOverride` más abajo si
/// prefieres no usar --dart-define mientras desarrollas.
///
/// DIFERENCIA ENTRE ENTORNOS (léelo con atención, es la causa #1 de
/// errores "no se conecta al backend"):
///
/// 1) localhost del PC (Flutter corriendo como app de escritorio / web):
///    → usar http://localhost:5000
///
/// 2) Android Emulator (el emulador de Android Studio):
///    → el emulador NO ve "localhost" como el PC; usa la IP especial
///      10.0.2.2, que el emulador traduce automáticamente al localhost
///      de tu máquina anfitriona.
///    → usar http://10.0.2.2:5000
///
/// 3) Dispositivo físico Android/iOS conectado por USB o por WiFi:
///    → el teléfono NO puede ver "localhost" ni "10.0.2.2"; necesita la
///      IP de red local de tu computadora (ej: 192.168.1.15), y el
///      teléfono y el PC deben estar en la MISMA red WiFi.
///    → obtén tu IP local con `ipconfig` (Windows) o `ifconfig`/`ip a`
///      (Mac/Linux) y colócala aquí, ej: http://192.168.1.15:5000
///    → asegúrate de que el backend corra con host=0.0.0.0 (ya
///      configurado en run.py) para aceptar conexiones externas.
///
/// 4) Producción:
///    → la URL pública de tu servidor desplegado, con HTTPS:
///      https://api.orurotravelplanner.com
///
/// Para cambiar de entorno sin recompilar todo el árbol de decisiones,
/// ejecuta Flutter con --dart-define, por ejemplo:
///
///   flutter run --dart-define=API_ENV=emulator
///   flutter run --dart-define=API_ENV=device --dart-define=DEVICE_IP=192.168.1.15
///   flutter run --dart-define=API_ENV=production
///
library api_config;

enum ApiEnvironment { localhost, emulator, physicalDevice, production }

class ApiConfig {
  // ----------------------------------------------------------------
  // 1. Si prefieres NO usar --dart-define, cambia esta línea:
  static const ApiEnvironment _manualOverride = ApiEnvironment.localhost;  // ----------------------------------------------------------------

  // 2. Si usas un dispositivo físico, coloca aquí la IP local de tu PC.
  static const String _physicalDeviceIp = String.fromEnvironment(
    'DEVICE_IP',
    defaultValue: '192.168.1.11',
  );

  // 3. URL de producción real (cuando despliegues el backend).
  static const String _productionUrl = String.fromEnvironment(
    'PRODUCTION_API_URL',
    defaultValue: 'https://api.orurotravelplanner.com',
  );

  static const String _envFromDartDefine = String.fromEnvironment('API_ENV', defaultValue: '');

  static ApiEnvironment get _environment {
    switch (_envFromDartDefine) {
      case 'localhost':
        return ApiEnvironment.localhost;
      case 'emulator':
        return ApiEnvironment.emulator;
      case 'device':
        return ApiEnvironment.physicalDevice;
      case 'production':
        return ApiEnvironment.production;
      default:
        return _manualOverride;
    }
  }

  /// URL base que usa TODO el resto de la app (ApiClient, datasources, etc).
  static String get baseUrl {
    switch (_environment) {
      case ApiEnvironment.localhost:
        return 'http://localhost:5000';
      case ApiEnvironment.emulator:
        return 'http://10.0.2.2:5000';
      case ApiEnvironment.physicalDevice:
        return 'http://$_physicalDeviceIp:5000';
      case ApiEnvironment.production:
        return _productionUrl;
    }
  }

  static const String apiVersion = '/api/v1';
  static String get apiBaseUrl => '$baseUrl$apiVersion';

  static const Duration connectTimeout = Duration(seconds: 15);
  static const Duration receiveTimeout = Duration(seconds: 15);

  /// Clave pública de Google Maps / servicio de mapas (opcional, NUNCA una
  /// clave secreta). Configúrala vía --dart-define=MAPS_API_KEY=xxxx
  static const String mapsApiKey = String.fromEnvironment('MAPS_API_KEY', defaultValue: '');
}
