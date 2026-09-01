# ORURO TRAVEL PLANNER — GUÍA MAESTRA DEL PROYECTO

## 1. Descripción del proyecto
Aplicación móvil de turismo para Oruro, Bolivia. El usuario indica días
disponibles, horario, presupuesto en BOB, intereses y tipo de turismo, y el
sistema genera un itinerario personalizado día por día, editable, guardable,
visualizable en mapa y consultable después. Backend Flask real (no mocks),
base de datos PostgreSQL, app Flutter que consume la API real.

## 2. Arquitectura general
- **Backend:** arquitectura hexagonal / Clean Architecture (dominio puro →
  casos de uso → infraestructura/adaptadores → presentación HTTP).
- **Mobile:** Clean Architecture por feature con Riverpod (MVVM-like):
  datasource (HTTP real) → provider (estado) → screen (UI).
- Ver detalle completo en `docs/ARCHITECTURE.md`.

## 3. Estructura completa de carpetas
```
oruro-travel-planner/
├── backend/
│   ├── app/
│   │   ├── domain/            entidades y reglas de negocio puras
│   │   ├── application/       casos de uso
│   │   ├── infrastructure/    SQLAlchemy, JWT, IA (adaptadores)
│   │   ├── presentation/      blueprints Flask, schemas, middleware
│   │   └── config/            settings.py
│   ├── migrations/            Alembic
│   ├── database/seeds/        datos demo de Oruro
│   ├── tests/                 unit + integration
│   ├── .env.example
│   ├── requirements.txt
│   ├── Dockerfile
│   └── run.py
├── mobile/oruro_travel/
│   ├── lib/
│   │   ├── core/               config, network, router, theme, error
│   │   ├── shared/              models y widgets reutilizables
│   │   └── features/            auth, home, places, planner, itinerary,
│   │                            favorites, map, profile, notifications
│   ├── test/
│   └── pubspec.yaml
├── docs/                       ← esta guía y el resto de documentación
├── docker-compose.yml
├── .gitignore
└── README.md
```

## 4. Función de cada carpeta principal
Ver `docs/FILE_MAP.md` para el detalle archivo por archivo.

## 5-25. Instalación, ejecución, conexión, mapas, Firebase, IA, tests, APK/AAB
Todo esto está documentado paso a paso, específicamente para **Linux
Zorin**, en **`docs/SETUP.md`**. No se repite aquí para evitar
desincronización entre documentos — es la fuente única de verdad para
comandos de instalación y ejecución.

## 26. Dónde cambiar cada cosa
Ver **`docs/WHERE_TO_CHANGE.md`**.

## 27. Dónde agregar endpoints, pantallas, modelos, servicios
Ver **`docs/WHERE_TO_CHANGE.md`** (secciones específicas) y
**`docs/FILE_MAP.md`** (responsabilidad de cada archivo).

## 28. Flujos completos

### Flujo de datos general
```
Flutter (screen) → provider (Riverpod) → datasource (Dio/HTTP)
  → Flask blueprint (presentation/api/v1)
  → validación (Marshmallow schema)
  → use case (application/use_cases)
  → domain (entidades + recommendation_engine, si aplica)
  → repositorio concreto (infrastructure/db/repositories) → PostgreSQL
  ← JSON de vuelta, mismo camino en reversa
```

### Flujo de autenticación
1. Flutter → `POST /auth/register` o `/auth/login`.
2. Backend valida, hashea/verifica contraseña con bcrypt, emite
   `access_token` (60 min) + `refresh_token` (30 días).
3. Flutter guarda ambos en `flutter_secure_storage` (`token_storage.dart`).
4. Cada request subsecuente adjunta `Authorization: Bearer <access_token>`
   (interceptor en `api_client.dart`).
5. Si el backend responde 401, el interceptor llama a `/auth/refresh`
   automáticamente y reintenta la request original una vez.
6. Si el refresh también falla, se limpia la sesión y se redirige a login
   (`app_router.dart`, lógica de `redirect`).

### Flujo de generación de itinerarios
1. `planner_form_screen.dart` recolecta días, fecha, horario, presupuesto,
   intereses.
2. `planner_provider.dart` llama a `planner_remote_datasource.dart` →
   `POST /planner/generate`.
3. Backend: `planner_routes.py` valida → `GenerateItineraryUseCase` →
   `RecommendationEngine.generate()` (dominio puro, determinístico) → si
   `use_ai_explanations=true` y hay proveedor de IA configurado, se agrega
   una explicación en lenguaje natural (nunca es obligatorio).
4. Respuesta con `itinerary` + `warnings` (lugares excluidos y por qué).
5. `itinerary_result_screen.dart` muestra el resultado; el usuario puede
   "Guardar viaje", que vuelve a llamar al mismo endpoint con `save=true`,
   persistiendo en PostgreSQL.

### Flujo de mapas
`map_screen.dart` pide la lista de lugares (`placesProvider`, ya
cacheada) y dibuja marcadores reales con `flutter_map` + tiles de
OpenStreetMap (sin API key requerida). Tocar un marcador muestra un
bottom sheet con nombre y descripción del lugar.

### Flujo de notificaciones
El backend ya tiene el modelo `NotificationModel` y la tabla `notifications`
creados por la migración inicial, listos para guardar notificaciones. El
endpoint REST para listarlas (`GET /api/v1/notifications`) todavía NO está
registrado como blueprint — ver `docs/WHERE_TO_CHANGE.md` ("¿Dónde agrego
un endpoint?") para agregarlo siguiendo el mismo patrón que
`favorite_routes.py`. El envío push real (Firebase Cloud Messaging) es
opcional: `FcmService.initialize()` se llama en `main.dart` dentro de un
try/catch, así que si Firebase no está configurado la app sigue
funcionando con normalidad y solo no llegan push al dispositivo.

### Flujo de IA
`AIService` (abstracción) se configura 100% por variables de entorno
(`AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL`). Si están vacías, se usa
`NullAIService` y el sistema sigue funcionando exactamente igual — la IA
solo agrega una explicación de texto opcional, nunca genera el itinerario
por sí sola (eso lo hace siempre el motor determinístico de dominio).

## 29. Qué archivos NO deben modificarse directamente
- `backend/migrations/versions/*.py` ya aplicados en cualquier entorno
  compartido (genera una migración nueva en su lugar).
- Carpetas generadas por Flutter (`android/`, `ios/`, `build/`,
  `.dart_tool/`) — se regeneran con `flutter create` / `flutter pub get`.
- `.env` reales (nunca se versionan; solo `.env.example`).

## 30. Qué archivos sí se pueden/deben modificar
Todo el resto — especialmente lo listado en `docs/WHERE_TO_CHANGE.md`.

## 31. Honestidad sobre verificación (obligatorio según el encargo)

Este entorno de generación **no tiene acceso a red** (no se pudo instalar
SQLAlchemy, Flask-Cors, bcrypt, pytest, ni el SDK de Flutter/Android), así
que no fue posible levantar `docker compose up`, correr `flask db upgrade`
contra un PostgreSQL real, ni compilar la app Flutter. Dicho esto, esto es
exactamente lo que sí se verificó de forma real, con ejecución de código
(no solo lectura):

- ✅ **Sintaxis Python**: los ~30 archivos `.py` del backend (dominio,
  aplicación, infraestructura, presentación, migraciones, seeds, tests)
  se parsearon con `ast.parse()` sin errores.
- ✅ **Motor de recomendación ejecutado de verdad**: se corrieron 4 escenarios
  contra `recommendation_engine.py` (sin mocks, sin Flask, con datos en
  memoria) y todos pasaron: respeto de presupuesto, exclusión de lugares
  fuera de horario de atención, ningún ítem termina después de la hora
  límite del usuario, y generación multi-día con inserción de almuerzo.
  Estos son los mismos casos que cubren
  `backend/tests/unit/test_recommendation_engine.py`.
- ✅ **Imports de Flutter verificados programáticamente**: se comprobó que
  los 39 archivos `.dart` tienen sus `import` relativos resueltos contra
  archivos que existen de verdad, y que cada provider de Riverpod usado
  con `ref.watch/read/listen/invalidate` está definido en algún archivo.
  Esto detectó y corrigió un `app_router.dart` desactualizado que apuntaba
  a pantallas de una iteración anterior — ya corregido.
- ⚠️ **No verificado por falta de entorno**: que el proyecto compile con
  el compilador real de Dart/Flutter (errores de tipos, null-safety fino),
  que las migraciones de Alembic apliquen sin conflicto contra un
  PostgreSQL real, ni los tests de integración de auth (requieren
  PostgreSQL corriendo).

**Recomendación:** sigue `docs/SETUP.md` en tu máquina; si `flutter pub get`
o `flutter run` marcan algún error de tipo o de versión de paquete, es el
tipo de detalle que solo aparece con el compilador real — repórtalo y se
corrige puntualmente, no hace falta rehacer el proyecto.
