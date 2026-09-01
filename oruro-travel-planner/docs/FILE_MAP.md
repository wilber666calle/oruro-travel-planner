# FILE_MAP — Mapa de archivos importantes

Formato por archivo: responsabilidad, cuándo modificar, cuándo NO
modificar, qué depende de él, ejemplo de cambio.

---

## BACKEND

### `backend/run.py`
**Responsabilidad:** punto de entrada del servidor Flask.
**Modificar cuando:** casi nunca; solo si cambias el puerto por defecto.
**No modificar para:** agregar endpoints (van en `presentation/api/v1/`).
**Ejemplo de cambio:** `port = int(os.getenv("PORT", 8080))`.

### `backend/app/__init__.py`
**Responsabilidad:** application factory — registra DB, CORS, blueprints, rate limiting, manejo de errores.
**Modificar cuando:** agregas un blueprint nuevo, o cambias configuración global (CORS, límites).
**No modificar para:** lógica de negocio.
**Depende de él:** toda la app.
**Ejemplo:** agregar `app.register_blueprint(nuevo_bp)` dentro de `_register_blueprints`.

### `backend/app/config/settings.py`
**Responsabilidad:** lee variables de entorno y arma la configuración por entorno (dev/test/prod).
**Modificar cuando:** agregas una variable de entorno nueva.
**No modificar para:** poner valores secretos reales (usa `.env`).

### `backend/app/domain/services/recommendation_engine.py`
**Responsabilidad:** EL MOTOR de generación de itinerarios. Lógica pura, sin Flask/SQLAlchemy.
**Modificar cuando:** cambias las reglas de recomendación (scoring, cercanía, almuerzo, etc.).
**No modificar para:** nada relacionado a HTTP o base de datos — eso rompe la arquitectura hexagonal.
**Depende de él:** `application/use_cases/planner_use_cases.py`.
**Ejemplo:** cambiar `LUNCH_WINDOW` o el peso del rating en `_score()`.

### `backend/app/domain/entities/*.py`
**Responsabilidad:** objetos de negocio puros (User, Place, Itinerary).
**Modificar cuando:** el negocio necesita un campo/comportamiento nuevo.
**No modificar para:** agregar validación HTTP (va en `presentation/schemas/`).

### `backend/app/application/use_cases/*.py`
**Responsabilidad:** orquestan dominio + repositorios para cada caso de uso (registrar, generar itinerario, etc.).
**Modificar cuando:** cambia el flujo de un caso de uso (ej. enviar email de bienvenida al registrarse).
**No modificar para:** detalles de SQL (van en `infrastructure/db/repositories/`).

### `backend/app/infrastructure/db/models/*.py`
**Responsabilidad:** tablas SQLAlchemy reales.
**Modificar cuando:** agregas/cambias una columna o tabla (¡seguido de una migración!).
**No modificar para:** lógica de negocio (eso es dominio).
**Depende de él:** repositorios concretos, Alembic.

### `backend/app/infrastructure/db/repositories/*_sqlalchemy.py`
**Responsabilidad:** implementan las interfaces de `domain/repositories/` usando SQLAlchemy real.
**Modificar cuando:** cambias cómo se consulta/guarda algo en la BD.
**No modificar para:** cambiar reglas de negocio (eso es `domain/` o `application/`).

### `backend/app/infrastructure/security/jwt_service.py` / `password_hasher.py`
**Responsabilidad:** emisión/validación de JWT, hash de contraseñas (bcrypt).
**Modificar cuando:** cambias tiempo de expiración, algoritmo, rounds de bcrypt.
**No modificar para:** nada relacionado a endpoints.

### `backend/app/infrastructure/ai/ai_service.py`
**Responsabilidad:** abstracción de IA, con `NullAIService` como fallback si no hay proveedor configurado.
**Modificar cuando:** agregas un proveedor de IA nuevo.
**Ejemplo:** crear `class OpenAIService(AIService): ...` y registrarlo en `build_ai_service()`.

### `backend/app/presentation/api/v1/*_routes.py`
**Responsabilidad:** blueprints Flask — la capa HTTP. Reciben request, validan, llaman al caso de uso, devuelven JSON.
**Modificar cuando:** agregas/cambias un endpoint.
**No modificar para:** poner lógica de negocio directamente aquí (delega a `application/use_cases/`).

### `backend/app/presentation/middleware/auth_middleware.py`
**Responsabilidad:** decoradores `@require_auth` / `@require_role(...)`.
**Modificar cuando:** cambias cómo se valida el JWT o agregas roles nuevos.

### `backend/app/presentation/middleware/error_handler.py`
**Responsabilidad:** manejo global de excepciones → respuestas JSON consistentes.
**Modificar cuando:** agregas un tipo de error nuevo que necesita un código HTTP específico.

### `backend/migrations/versions/0001_initial_schema.py`
**Responsabilidad:** migración inicial — crea todo el esquema.
**No modificar directamente** un archivo de migración ya aplicado en producción; genera una migración nueva en su lugar.

### `backend/database/seeds/seed_data.py`
**Responsabilidad:** carga datos demo de Oruro (lugares, categorías, evento de ejemplo).
**Modificar cuando:** agregas/cambias lugares turísticos demo.

### `backend/.env.example` / `backend/.env`
**Responsabilidad:** variables de entorno. `.env.example` se versiona (sin secretos); `.env` real NUNCA se sube a git.

---

## MOBILE (Flutter)

### `mobile/oruro_travel/lib/main.dart`
**Responsabilidad:** punto de entrada — envuelve la app en `ProviderScope` (Riverpod) y arranca `GoRouter`.
**Modificar cuando:** casi nunca.

### `mobile/oruro_travel/lib/core/config/api_config.dart`
**Responsabilidad:** ⭐ ÚNICO lugar donde se define `API_BASE_URL`.
**Modificar cuando:** cambias de entorno (local/emulador/dispositivo/producción).
**No modificar para:** crear endpoints — eso va en cada `datasource`.

### `mobile/oruro_travel/lib/core/network/api_client.dart`
**Responsabilidad:** cliente Dio central — adjunta JWT, refresca tokens automáticamente en 401.
**Modificar cuando:** cambias timeouts, headers globales, lógica de refresh.
**No modificar para:** crear endpoints individuales (van en el datasource de cada feature).
**Depende de él:** todos los `*_remote_datasource.dart`.

### `mobile/oruro_travel/lib/core/network/token_storage.dart`
**Responsabilidad:** guarda/lee tokens JWT en almacenamiento seguro del SO.
**Modificar cuando:** cambias qué se persiste de la sesión.

### `mobile/oruro_travel/lib/core/router/app_router.dart`
**Responsabilidad:** TODAS las rutas de la app + redirección según sesión.
**Modificar cuando:** agregas una pantalla nueva.
**Ejemplo:** agregar `GoRoute(path: '/nueva', builder: (c,s) => const NuevaScreen())`.

### `mobile/oruro_travel/lib/core/theme/app_theme.dart`
**Responsabilidad:** colores, tipografía, forma de los componentes (Material 3).
**Modificar cuando:** cambias la identidad visual.

### `mobile/oruro_travel/lib/features/<feature>/data/datasources/*_remote_datasource.dart`
**Responsabilidad:** ÚNICA capa que llama a Dio/HTTP directamente hacia el backend Flask real.
**Modificar cuando:** el backend agrega/cambia un endpoint que esta feature consume.
**No modificar para:** poner lógica de UI (eso va en `presentation/`).

### `mobile/oruro_travel/lib/features/<feature>/presentation/providers/*_provider.dart`
**Responsabilidad:** estado de la feature (Riverpod). Traduce llamadas del datasource a estado de UI (loading/data/error).
**Modificar cuando:** cambia cómo se maneja el estado (ej. agregar caché, paginación).

### `mobile/oruro_travel/lib/features/<feature>/presentation/screens/*.dart`
**Responsabilidad:** pantallas completas.
**Modificar cuando:** cambia el diseño/flujo de esa pantalla.

### `mobile/oruro_travel/lib/shared/models/*.dart`
**Responsabilidad:** DTOs compartidos entre features (UserModel, PlaceModel, ItineraryModel) con `fromJson`.
**Modificar cuando:** el backend agrega/cambia un campo en su JSON de respuesta.
**Depende de él:** todos los datasources que consumen ese recurso.

### `mobile/oruro_travel/lib/shared/widgets/*.dart`
**Responsabilidad:** widgets reutilizables (estados de carga/vacío/error, shell de navegación).
**Modificar cuando:** cambias el diseño de estos estados en toda la app.

### `mobile/oruro_travel/pubspec.yaml`
**Responsabilidad:** dependencias del proyecto Flutter.
**Modificar cuando:** agregas un paquete nuevo. Después corre `flutter pub get`.

---

## RAÍZ DEL PROYECTO

### `docker-compose.yml`
**Responsabilidad:** orquesta PostgreSQL + backend (+ pgAdmin opcional).
**Modificar cuando:** cambias puertos, agregas un servicio nuevo (ej. Redis).

### `.gitignore`
**Responsabilidad:** evita subir `.env`, `build/`, `.dart_tool/`, etc. a git.
**No modificar para:** quitar `.env` de la lista (¡nunca subas secretos!).
