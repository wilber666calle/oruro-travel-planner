# API — Oruro Travel Planner Backend

Base URL local: `http://localhost:5000/api/v1` (ver `docs/SETUP.md` para
emulador/dispositivo físico/producción).

Todas las respuestas son JSON. Los endpoints protegidos requieren el header:
```
Authorization: Bearer <access_token>
```

## Códigos de error estándar
Todas las respuestas de error tienen la forma:
```json
{ "error": "codigo_error", "message": "Descripción legible", "details": {...opcional} }
```

| Código HTTP | Significado |
|---|---|
| 200 | OK |
| 201 | Creado |
| 204 | Sin contenido (éxito, sin body) |
| 400 | Solicitud inválida |
| 401 | No autenticado / token inválido o expirado |
| 403 | Autenticado pero sin permiso |
| 404 | No encontrado |
| 409 | Conflicto (ej. correo ya registrado) |
| 422 | Error de validación de datos |
| 429 | Demasiadas solicitudes (rate limit) |
| 500 | Error interno |

---

## Auth — `/auth`

### POST `/auth/register`
Body: `{ "email": str, "password": str (min 8), "full_name": str }`
201 → `{ "user": {...}, "access_token": str, "refresh_token": str }`

### POST `/auth/login`
Body: `{ "email": str, "password": str }`
200 → `{ "user": {...}, "access_token": str, "refresh_token": str }`

### POST `/auth/refresh`
Body: `{ "refresh_token": str }`
200 → `{ "access_token": str }`

### POST `/auth/logout` 🔒
200 → `{ "message": "Sesión cerrada." }`
(El logout real es del lado del cliente: se descartan los tokens locales.
No hay blacklist server-side de tokens en esta versión — ver TROUBLESHOOTING.md.)

### GET `/auth/me` 🔒
200 → `{ "id", "email", "full_name", "role", "is_active", "created_at" }`

### PUT `/auth/me` 🔒
Body: `{ "full_name": str }` → perfil actualizado.

---

## Users — `/users`
### GET `/users/me` 🔒
Alias de `/auth/me`, tal como se especificó en el diseño original de la API.

---

## Places — `/places`
### GET `/places?category_id=&search=`
200 → `{ "items": [PlaceJSON...], "total": int }`

### GET `/places/{id}`
200 → `PlaceJSON` · 404 si no existe.

**PlaceJSON:**
```json
{
  "id": 1, "name": "...", "description": "...",
  "latitude": -17.98, "longitude": -67.15, "address": "...",
  "category_ids": [1,2], "average_visit_minutes": 60, "price_bob": 10.0,
  "opening_time": "09:00", "closing_time": "18:00",
  "rating_avg": 4.5, "rating_count": 12, "image_url": null,
  "is_demo_data": true
}
```

## Categories — `/categories`
### GET `/categories` → `{ "items": [{ "id","name","slug","icon" }] }`

## Events — `/events`
### GET `/events` → `{ "items": [{ "id","name","description","place_id","start_datetime","end_datetime","is_demo_data" }] }`

---

## Favorites — `/favorites` 🔒 (todos requieren auth)
### GET `/favorites` → `{ "items": [{ "place_id","place_name","place_image_url","created_at" }] }`
### POST `/favorites` — Body: `{ "place_id": int }` → 201
### DELETE `/favorites/{place_id}` → 204

---

## Itineraries — `/itineraries` 🔒
### GET `/itineraries` → `{ "items": [ItineraryJSON...] }`
### GET `/itineraries/{id}` → `ItineraryJSON` (404 si no es del usuario autenticado)
### DELETE `/itineraries/{id}` → 204

**ItineraryJSON:**
```json
{
  "id": 1, "title": "Viaje a Oruro - 2 día(s)", "start_date": "2026-09-01",
  "days": 2, "budget_bob": 300.0, "interests": ["cultura","gastronomia"],
  "tourism_type": "cultural",
  "items": [
    {"id":1,"place_id":3,"day_number":1,"start_time":"09:00","end_time":"10:00","order_index":0,"notes":null},
    {"id":2,"place_id":null,"day_number":1,"start_time":"12:00","end_time":"13:00","order_index":1,"notes":"Almuerzo"}
  ],
  "created_at": "2026-08-20T10:00:00"
}
```

---

## Planner — `/planner` 🔒 (el corazón funcional del proyecto)

### POST `/planner/generate`
Genera un itinerario. **Funciona siempre**, incluso sin proveedor de IA
configurado (usa el motor determinístico de
`app/domain/services/recommendation_engine.py`).

Body:
```json
{
  "days": 2,
  "start_date": "2026-09-01",
  "start_time": "09:00",
  "end_time": "18:00",
  "budget_bob": 300,
  "interests": ["cultura", "gastronomia"],
  "tourism_type": "cultural",
  "use_ai_explanations": false,
  "save": false
}
```
200 →
```json
{
  "itinerary": { "...ItineraryJSON, id null si save=false..." },
  "warnings": [{"day":1,"message":"..."}],
  "ai_used": false,
  "ai_explanation": null
}
```
Si `save: true`, el itinerario queda persistido y `itinerary.id` no es null.

### POST `/planner/optimize`
Body: `{ "itinerary_id": int }` — regenera y reemplaza un itinerario ya
guardado, re-ejecutando el motor de recomendación con sus mismos parámetros.
200 → `{ "itinerary": ItineraryJSON, "warnings": [...] }`

---

## Reviews — `/reviews`
### GET `/reviews?place_id=` → `{ "items": [ReviewJSON...] }` (público)
### POST `/reviews` 🔒 — Body: `{ "place_id","rating"(1-5),"comment" }` → 201 (409 si ya existe reseña del usuario para ese lugar)
### PUT `/reviews/{id}` 🔒 — Body: `{ "rating","comment" }` → 200 (403 si no es el dueño)
### DELETE `/reviews/{id}` 🔒 → 204 (403 si no es el dueño)

---

## Notifications — ⚠️ modelo listo, endpoint pendiente
La tabla `notifications` y el modelo `NotificationModel` ya existen (migración
inicial), pero el blueprint `/notifications` **todavía no está registrado**
en `app/__init__.py`. Para agregarlo, sigue el mismo patrón que
`favorite_routes.py` (blueprint + `require_auth`) y regístralo en
`_register_blueprints()`. Ver `docs/WHERE_TO_CHANGE.md`.

---

## Health
### GET `/health` (sin `/v1` extra ni auth) → `{ "status": "ok", "service": "..." }`

---

## Próximos pasos (no incluidos en esta versión, documentados para continuidad)
- `POST /auth/forgot-password` + `POST /auth/reset-password` con envío real de correo.
- `POST /places` (admin) para gestionar lugares desde la app en vez de seeds.
- Endpoint de disparo de notificaciones FCM reales (`backend/app/infrastructure/ai` ya
  tiene el patrón de abstracción a seguir para un `PushNotificationService`).
- Blacklist de refresh tokens para logout server-side real.
