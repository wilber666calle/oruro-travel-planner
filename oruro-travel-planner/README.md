# 🏔️ Oruro Travel Planner

Aplicación móvil de turismo inteligente para **Oruro, Bolivia**. El usuario indica días disponibles, horario, presupuesto (BOB) e intereses, y la app genera un itinerario turístico personalizado — editable, guardable, visualizable en mapa y consultable después.

**Stack:** Flutter (Riverpod + GoRouter + Dio) · Flask (arquitectura hexagonal) · PostgreSQL · JWT · IA opcional.

---

## Características

- 🔐 Autenticación completa (registro, login, JWT + refresh token, perfil).
- 🗺️ Catálogo de lugares turísticos reales de Oruro, con categorías, favoritos y reseñas.
- 🧠 **Motor de recomendación determinístico**: genera itinerarios sin depender de IA, respetando horarios, presupuesto y cercanía geográfica.
- 🤖 Capa de IA **opcional** (configurable por `.env`) que añade explicaciones en lenguaje natural — nunca es requisito para generar un itinerario.
- 📍 Mapa interactivo (OpenStreetMap vía `flutter_map`, sin necesidad de API key).
- ❤️ Favoritos y reseñas con calificación de 1 a 5 estrellas.
- 🔔 Notificaciones push preparadas con Firebase Cloud Messaging (opcional en desarrollo).
- 🐳 Docker Compose para levantar PostgreSQL + backend con un solo comando.

## Arquitectura

- **Backend:** arquitectura hexagonal (dominio → aplicación → infraestructura → presentación). Ver `docs/ARCHITECTURE.md`.
- **Mobile:** Clean Architecture por feature (data → domain → presentation), Riverpod para estado, GoRouter para navegación.
- **Conexión real:** Flutter consume la API Flask real vía Dio. La URL se centraliza en `mobile/oruro_travel/lib/core/config/api_config.dart`.

## Estructura del proyecto

```
oruro-travel-planner/
├── mobile/oruro_travel/     # App Flutter
├── backend/                 # API Flask (arquitectura hexagonal)
├── database/seeds/          # (symlink lógico) datos demo de Oruro -> backend/database/seeds
├── docs/                    # Documentación completa
├── docker-compose.yml
└── README.md
```

## Requisitos

- Flutter SDK ≥ 3.3 (`flutter --version`)
- Python ≥ 3.11
- PostgreSQL ≥ 14 (o Docker)
- Docker + Docker Compose (opcional pero recomendado)

## Instalación rápida (con Docker)

```bash
cp backend/.env.example backend/.env
docker compose up -d

docker compose exec backend flask db upgrade
docker compose exec backend python database/seeds/seed_data.py

curl http://localhost:5000/api/v1/health
```

## Instalación rápida (sin Docker)

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # edita DATABASE_URL con tu PostgreSQL local
flask db upgrade
python database/seeds/seed_data.py
python run.py

# Mobile (en otra terminal)
cd mobile/oruro_travel
flutter pub get
flutter create . --platforms=android,ios   # genera carpetas nativas android/ios (una sola vez)
# IMPORTANTE: edita lib/core/config/api_config.dart según tu entorno
# (localhost / Android Emulator / dispositivo físico) — ver docs/SETUP.md
flutter run
```

## Testing

```bash
# Backend
cd backend && pytest

# Flutter
cd mobile/oruro_travel && flutter test
```

## Conexión Frontend ↔ Backend

Toda la configuración de conexión vive en **un solo archivo**:
`mobile/oruro_travel/lib/core/config/api_config.dart`. Ahí se documenta
exactamente la diferencia entre `localhost`, Android Emulator (`10.0.2.2`),
dispositivo físico (IP local de tu PC) y producción. Ver `docs/SETUP.md`
para el paso a paso completo.

## Variables de entorno

Ver `backend/.env.example`. Nunca subas un `.env` real con secretos al
repositorio.

## Documentación completa

| Archivo | Contenido |
|---|---|
| `docs/PROJECT_GUIDE.md` | Guía completa del proyecto (instalación, ejecución, flujos) |
| `docs/ARCHITECTURE.md` | Arquitectura hexagonal y Clean Architecture explicadas |
| `docs/API.md` | Referencia completa de endpoints REST |
| `docs/DATABASE.md` | Esquema de base de datos |
| `docs/SETUP.md` | Configuración paso a paso (mapas, Firebase, IA, emulador, dispositivo físico) |
| `docs/TROUBLESHOOTING.md` | Errores frecuentes y solución |
| `docs/FILE_MAP.md` | Mapa de archivos importantes |
| `docs/WHERE_TO_CHANGE.md` | "¿Dónde cambio X?" — respuestas rápidas |

## Troubleshooting rápido

¿La app no conecta con el backend? → Revisa `docs/TROUBLESHOOTING.md`,
primera sección. La mayoría de los casos es la URL en `api_config.dart`
mal configurada para tu entorno (emulador vs. dispositivo físico).

## Estado de verificación

Ver `docs/PROJECT_GUIDE.md`, sección "Estado de verificación" — se
documenta explícitamente qué se pudo comprobar de forma estática
(estructura, imports, lógica) y qué requiere que tú lo ejecutes en tu
propio entorno, ya que este proyecto se generó sin acceso a Flutter SDK,
Android SDK ni un servidor PostgreSQL real.
