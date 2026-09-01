# Oruro Travel Planner — Mobile (Flutter)

App móvil de turismo para Oruro, Bolivia. Consume la API real del backend
Flask (ver ../backend). No usa datos simulados.

## Configuración rápida

1. `flutter pub get`
2. Edita `lib/core/config/api_config.dart` y define tu entorno (localhost,
   emulador Android, dispositivo físico o producción). Es el ÚNICO archivo
   donde se cambia la URL del backend.
3. `flutter run`

Ver la guía completa en `../docs/PROJECT_GUIDE.md` y
`../docs/WHERE_TO_CHANGE.md`.
