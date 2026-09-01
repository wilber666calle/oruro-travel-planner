# DÓNDE CAMBIO CADA COSA

Guía rápida de referencia. Para más contexto de cada archivo, ver `FILE_MAP.md`.

## ¿Dónde cambio la URL del backend (API_BASE_URL)?
`mobile/oruro_travel/lib/core/config/api_config.dart`
Cambia `_manualOverride` o usa `--dart-define=API_ENV=...` al correr `flutter run`.
Ver explicación completa de localhost/emulador/dispositivo/producción en `SETUP.md`.

## ¿Dónde cambio el nombre de la aplicación?
- Nombre visible en Flutter: `mobile/oruro_travel/pubspec.yaml` (campo `name`/`description`)
  y, tras correr `flutter create`, en `android/app/src/main/AndroidManifest.xml` (`android:label`)
  e `ios/Runner/Info.plist` (`CFBundleDisplayName`).
- Nombre del servicio backend: `app/__init__.py`, endpoint `/api/v1/health`.

## ¿Dónde cambio colores?
`mobile/oruro_travel/lib/core/theme/app_theme.dart` (constantes `primary`, `secondary`, `accent`, `background`).

## ¿Dónde cambio el logo?
`mobile/oruro_travel/assets/images/` — coloca tu logo ahí y referencia la ruta
en las pantallas correspondientes (`splash_screen.dart`, `onboarding_screen.dart`).
Ya está declarado en `pubspec.yaml` bajo `flutter: assets:`.

## ¿Dónde agrego una nueva pantalla?
1. Crea el widget en `mobile/oruro_travel/lib/features/<feature>/presentation/screens/nueva_pantalla.dart`.
2. Regístrala como `GoRoute` en `mobile/oruro_travel/lib/core/router/app_router.dart`.

## ¿Dónde agrego una ruta (GoRouter)?
`mobile/oruro_travel/lib/core/router/app_router.dart` — agrega el `GoRoute`
dentro de `routes: [...]` (o dentro del `ShellRoute` si debe mostrar la barra
de navegación inferior).

## ¿Dónde agrego un endpoint?
1. Añade el método al blueprint correspondiente en
   `backend/app/presentation/api/v1/<recurso>_routes.py` (o crea uno nuevo
   si es un recurso nuevo, y regístralo en `backend/app/__init__.py` dentro
   de `_register_blueprints`).
2. Si necesita lógica de negocio, crea el caso de uso en
   `backend/app/application/use_cases/`.
3. Si necesita acceso a datos nuevos, agrega el método al repositorio en
   `backend/app/infrastructure/db/repositories/`.
4. Documenta el endpoint nuevo en `docs/API.md`.

## ¿Dónde agrego una tabla?
1. Modelo SQLAlchemy en `backend/app/infrastructure/db/models/` (el archivo
   que corresponda temáticamente, o uno nuevo).
2. Entidad de dominio equivalente en `backend/app/domain/entities/` (si el
   dominio la necesita — no todas las tablas necesitan entidad de dominio).
3. Generar la migración (ver siguiente punto).
4. Documenta la tabla en `docs/DATABASE.md`.

## ¿Dónde agrego una migración?
```bash
docker compose exec backend flask db migrate -m "agrega tabla X"
docker compose exec backend flask db upgrade
```
Esto crea un archivo nuevo en `backend/migrations/versions/`. Revísalo
antes de aplicarlo: Alembic no siempre detecta todo perfectamente.

## ¿Dónde agrego un lugar turístico?
`backend/database/seeds/seed_data.py` — agrega un diccionario a la lista
`PLACES`. Vuelve a correr:
```bash
docker compose exec backend python database/seeds/seed_data.py
```
Para producción, usa el endpoint admin que deberías construir sobre
`POST /api/v1/places` (no existe todavía — ver "Próximos pasos" en `API.md`),
o carga directamente vía SQL/admin.

## ¿Dónde cambio las categorías?
`backend/database/seeds/seed_data.py`, lista `CATEGORIES`. También revisa
`backend/app/domain/services/recommendation_engine.py` →
`INTEREST_CATEGORY_MAP`, que mapea los intereses que envía Flutter a los
slugs de categoría.

## ¿Dónde cambio la configuración de IA?
`backend/.env` → `AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL`.
La lógica de proveedores está en `backend/app/infrastructure/ai/ai_service.py`
— para agregar un proveedor nuevo, crea una clase que herede de `AIService`
y regístrala en `build_ai_service()`.

## ¿Dónde cambio Google Maps / OpenStreetMap?
La app usa **OpenStreetMap** vía `flutter_map` por defecto (no requiere
API key) en `mobile/oruro_travel/lib/features/map/presentation/screens/map_screen.dart`.
Para migrar a Google Maps:
1. Cambia la dependencia en `pubspec.yaml` de `flutter_map` a `google_maps_flutter`.
2. Reescribe `map_screen.dart` usando `GoogleMap` widget.
3. Configura `MAPS_API_KEY` en `.env` / `api_config.dart` y en
   `android/app/src/main/AndroidManifest.xml` / `ios/Runner/AppDelegate.swift`
   (estos archivos existen recién después de `flutter create`).

## ¿Dónde cambio Firebase (notificaciones push)?
1. Crea un proyecto en https://console.firebase.google.com
2. Descarga `google-services.json` (Android) y colócalo en
   `mobile/oruro_travel/android/app/` (tras correr `flutter create`).
3. Descarga `GoogleService-Info.plist` (iOS) y colócalo en `ios/Runner/`.
4. Backend: configura `FCM_SERVER_KEY` y `FCM_PROJECT_ID` en `backend/.env`.
5. La app funciona SIN Firebase configurado (ver `docs/TROUBLESHOOTING.md`);
   solo no se recibirán push reales hasta configurarlo.

## ¿Dónde agrego una nueva notificación (tipo de evento)?
Backend: usa el modelo `NotificationModel`
(`backend/app/infrastructure/db/models/itinerary_model.py`) y crea/dispara
notificaciones desde el caso de uso correspondiente (ej: al generar un
itinerario, al acercarse la fecha de una actividad — esto último requiere
un job programado, no incluido en esta versión; ver `TROUBLESHOOTING.md`).

## ¿Dónde cambio el texto de la aplicación?
Directamente en cada widget Flutter (no hay archivo de traducciones
centralizado en esta versión — para internacionalización real, se
recomienda migrar a `flutter_localizations` + archivos `.arb`).

## ¿Dónde agrego una nueva funcionalidad completa (feature)?
Sigue la carpeta ya usada para las demás:
```
mobile/oruro_travel/lib/features/<nombre_feature>/
  data/datasources/       -> llamadas HTTP reales a Flask
  data/repositories/      -> (opcional) repositorios que envuelven el datasource
  domain/entities/        -> (opcional) entidades puras
  presentation/providers/ -> estado con Riverpod
  presentation/screens/   -> pantallas
  presentation/widgets/   -> widgets reutilizables de esa feature
```
Y en el backend:
```
backend/app/domain/...        -> entidades y reglas de negocio puras
backend/app/application/use_cases/  -> orquestación
backend/app/infrastructure/...      -> SQLAlchemy, JWT, IA, mapas
backend/app/presentation/api/v1/    -> blueprint Flask con los endpoints
```
