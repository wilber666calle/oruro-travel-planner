# ARCHITECTURE — Arquitectura del proyecto

## Backend: Arquitectura Hexagonal (Ports & Adapters) + Clean Architecture

```
backend/app/
├── domain/            ← CENTRO. No importa Flask, SQLAlchemy ni nada externo.
│   ├── entities/       Objetos de negocio puros (dataclasses): User, Place, Itinerary
│   ├── repositories/   INTERFACES (puertos) que la infraestructura implementa
│   ├── services/        Reglas de negocio puras: recommendation_engine.py
│   └── value_objects/
│
├── application/       ← Casos de uso. Orquestan dominio + puertos.
│   └── use_cases/       RegisterUserUseCase, GenerateItineraryUseCase, etc.
│
├── infrastructure/    ← ADAPTADORES. Implementaciones concretas de los puertos.
│   ├── db/              SQLAlchemy: models/ (tablas) + repositories/ (implementan
│   │                     las interfaces de domain/repositories/)
│   ├── security/        JWT, bcrypt
│   └── ai/               AIService (abstracción con proveedor configurable)
│
└── presentation/      ← ADAPTADOR de entrada HTTP.
    ├── api/v1/           Blueprints Flask (controladores REST)
    ├── schemas/          Validación de entrada (Marshmallow)
    └── middleware/       Auth JWT, manejo global de errores
```

### La regla de dependencia
Las flechas de dependencia SIEMPRE apuntan hacia adentro:

```
presentation → application → domain
infrastructure → domain (implementa sus interfaces)
```

`domain/` **nunca** importa nada de `infrastructure/` ni `presentation/`.
Esto es lo que permite, por ejemplo, testear `recommendation_engine.py`
(ver `backend/tests/unit/test_recommendation_engine.py`) sin necesitar una
base de datos real ni un servidor Flask corriendo.

### Ejemplo de flujo completo: generar un itinerario
```
Flutter (planner_form_screen.dart)
  → HTTP POST /api/v1/planner/generate
  → presentation/api/v1/planner_routes.py  (valida input con PlannerGenerateSchema)
  → application/use_cases/planner_use_cases.py::GenerateItineraryUseCase
      → domain/services/recommendation_engine.py::RecommendationEngine.generate()
        (lógica pura: sin BD, sin Flask)
      → (opcional) infrastructure/ai/ai_service.py si use_ai_explanations=true
  → si save=true: infrastructure/db/repositories/itinerary_repository_sqlalchemy.py
  → PostgreSQL
  ← JSON de vuelta a Flutter
```

### ¿Por qué esta arquitectura?
- El motor de recomendación (la lógica más importante y más probable de
  cambiar/testear) no depende de Flask ni de PostgreSQL: se puede probar
  con datos en memoria (ver los tests unitarios).
- Cambiar de PostgreSQL a otra base de datos, o de Flask a otro framework,
  requeriría tocar solo `infrastructure/` y `presentation/`, no `domain/`
  ni la mayoría de `application/`.
- Cambiar o quitar el proveedor de IA no afecta al resto del sistema
  (`AIService` es una interfaz con un `NullAIService` como fallback seguro).

---

## Mobile: Clean Architecture por feature (estilo MVVM con Riverpod)

```
mobile/oruro_travel/lib/
├── core/                       ← Transversal a toda la app
│   ├── config/api_config.dart    URL del backend (ÚNICO lugar para cambiarla)
│   ├── network/                  ApiClient (Dio + interceptores JWT), TokenStorage
│   ├── router/app_router.dart    Todas las rutas (GoRouter)
│   ├── theme/app_theme.dart      Colores, tipografía (Material 3)
│   └── error/exceptions.dart
│
├── shared/                     ← Reutilizable entre features
│   ├── models/                   DTOs compartidos (UserModel, PlaceModel, ItineraryModel)
│   └── widgets/                  LoadingView, ErrorStateView, EmptyStateView, AppShell
│
└── features/<nombre>/
    ├── data/
    │   └── datasources/          ⚠️ ÚNICO lugar que llama a Dio/HTTP directamente.
    │                              Aquí se traduce JSON del backend real a modelos Dart.
    ├── presentation/
    │   ├── providers/             Estado (Riverpod StateNotifier / FutureProvider)
    │   └── screens/                Widgets de pantalla completa
    └── (domain/ y data/repositories/ opcionales, para features con lógica
        de negocio propia en el cliente — no todas los necesitan)
```

### Patrón de una feature (ejemplo: planner)
```
planner_remote_datasource.dart   → POST real a /api/v1/planner/generate
        ↓
planner_provider.dart (Riverpod)  → maneja isLoading / result / error
        ↓
planner_form_screen.dart         → formulario, llama a ref.read(generateItineraryProvider.notifier).generate(...)
        ↓
itinerary_result_screen.dart     → consume el mismo provider para mostrar el resultado
```

### ¿Por qué separar `datasources` de `providers`?
- `datasources` es la ÚNICA capa que sabe que existe HTTP/Dio. Si mañana
  se agrega caché offline o se cambia de Dio a otro cliente HTTP, solo se
  toca esa carpeta.
- `providers` (Riverpod) maneja el estado de UI (cargando/error/datos) y es
  lo que consumen los widgets — no conocen detalles de red.

Esto es una versión pragmática de Clean Architecture: se omite una capa de
"repository" separada del datasource cuando no aporta valor real (regla
del prompt: "Freezed y arquitectura limpia cuando aporten valor" — aquí
se simplificó para no sobre-diseñar un proyecto de este tamaño; ver nota
en `docs/PROJECT_GUIDE.md`).

---

## Decisión documentada: sin `freezed`/`json_serializable`
Los modelos en `shared/models/` están escritos a mano (constructor +
`fromJson` manual), **no** generados con `build_runner`. `freezed` y
`json_serializable` NO están en `pubspec.yaml` a propósito: requieren
versiones de `analyzer`/`meta` que suelen chocar con la versión de
`meta` que trae fijada tu Flutter SDK (verás un error de "version
solving failed" si los agregas con un Flutter algo desactualizado). Como
el proyecto no necesita inmutabilidad estructural compleja ni union types,
los modelos manuales cumplen el mismo propósito sin ese riesgo de
conflicto de versiones. Si más adelante quieres adoptar codegen:
1. Corre `flutter upgrade` primero (la mayoría de conflictos de `analyzer`/
   `meta` se resuelven con un Flutter SDK reciente).
2. Agrega `freezed_annotation` y `json_annotation` a `dependencies`, y
   `freezed`, `json_serializable`, `build_runner` a `dev_dependencies`.
3. Convierte cada modelo en `shared/models/` a una clase anotada con
   `@freezed` / `@JsonSerializable()`.
4. Corre `flutter pub run build_runner build --delete-conflicting-outputs`.
