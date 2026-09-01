# DATABASE — Esquema PostgreSQL

Definido en SQLAlchemy (`backend/app/infrastructure/db/models/`) y
versionado con Alembic (`backend/migrations/versions/0001_initial_schema.py`).

## Tablas

### roles
| Columna | Tipo | Notas |
|---|---|---|
| id | PK | |
| name | varchar(50) unique | "traveler", "admin" |
| description | varchar(255) | |

### users
| Columna | Tipo | Notas |
|---|---|---|
| id | PK | |
| email | varchar(255) unique, indexado | |
| password_hash | varchar(255) | bcrypt, nunca texto plano |
| full_name | varchar(150) | |
| role_id | FK → roles.id | nullable |
| role_name | varchar(50) | denormalizado para lecturas rápidas de JWT |
| is_active | boolean | |
| created_at / updated_at | datetime | |

### categories
| id, name (unique), slug (unique, indexado), icon |

### places
| Columna | Tipo | Notas |
|---|---|---|
| id | PK | |
| name | varchar(200), indexado | |
| description | text | |
| latitude / longitude | float | indexados juntos (`ix_places_lat_lng`) |
| address | varchar(255) | |
| average_visit_minutes | int | usado por el motor de recomendación |
| price_bob | numeric(10,2) | |
| opening_time / closing_time | time | nullable = abierto 24h |
| rating_avg / rating_count | float / int | recalculados al crear/editar/borrar reviews |
| image_url | varchar(500) | nullable |
| is_demo_data | boolean | **true** para todos los datos de seed |
| created_at | datetime | |

### place_categories (tabla puente N:M)
| place_id FK, category_id FK | PK compuesta |

### events
| id, name, description, place_id (FK nullable), start_datetime, end_datetime, is_demo_data |

### activities
| id, name, place_id (FK), duration_minutes, is_demo_data |
(Reservada para actividades específicas dentro de un lugar, ej. "tour guiado".)

### itineraries
| Columna | Tipo | Notas |
|---|---|---|
| id | PK | |
| user_id | FK → users.id, indexado | |
| title | varchar(200) | |
| start_date | date | |
| days | int | |
| budget_bob | numeric(10,2) | |
| interests | JSON | lista de slugs, ej `["cultura","gastronomia"]` |
| tourism_type | varchar(50) | nullable |
| created_at / updated_at | datetime | |

### itinerary_items
| Columna | Tipo | Notas |
|---|---|---|
| id | PK | |
| itinerary_id | FK → itineraries.id, indexado | |
| place_id | FK → places.id, **nullable** | null = bloque genérico (ej. "Almuerzo") |
| day_number | int | 1-based |
| start_time / end_time | time | |
| order_index | int | orden dentro del día |
| notes | varchar(255) | nullable |

Restricción única: `(itinerary_id, day_number, order_index)`.

### favorites
| id, user_id FK (indexado), place_id FK (indexado), created_at |
Restricción única: `(user_id, place_id)`.

### reviews
| Columna | Tipo | Notas |
|---|---|---|
| id | PK | |
| user_id | FK → users.id, indexado | |
| place_id | FK → places.id, indexado | |
| rating | int | CHECK 1-5 |
| comment | text | nullable |
| created_at / updated_at | datetime | |

Restricción única: `(user_id, place_id)` — un usuario, una reseña por lugar (puede editarla).

### notifications
| id, user_id FK (indexado), title, body, type, is_read, created_at |

---

## Diagrama de relaciones (simplificado)

```
users 1---N itineraries 1---N itinerary_items N---1 places N---N categories
users 1---N favorites N---1 places
users 1---N reviews N---1 places
places 1---N events
places 1---N activities
```

## Comandos útiles

```bash
# Ver el esquema actual aplicado
docker compose exec postgres psql -U oruro_user -d oruro_travel_db -c "\dt"

# Conectarte a la BD directamente
docker compose exec postgres psql -U oruro_user -d oruro_travel_db

# Generar una migración tras cambiar un modelo
docker compose exec backend flask db migrate -m "descripcion"
docker compose exec backend flask db upgrade
```

## Datos demo
Todos los registros insertados por `backend/database/seeds/seed_data.py`
tienen `is_demo_data = True`. Antes de producción, reemplaza esos datos por
información verificada oficialmente (horarios, precios, coordenadas exactas).
