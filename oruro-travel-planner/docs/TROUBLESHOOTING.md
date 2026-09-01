# TROUBLESHOOTING — Errores frecuentes

## `docker: unknown command: docker compose` (o `unknown shorthand flag: 'd'`)

**Causa:** tu Docker CLI no tiene instalado el plugin `docker compose`
(v2, sin guion). Es distinto del antiguo binario `docker-compose`
(con guion) que se instalaba aparte. Cuando el CLI no reconoce
`compose` como subcomando, intenta interpretar `-d` como una bandera de
`docker` mismo → `unknown shorthand flag: 'd'`.

**Solución (Ubuntu/Zorin/Debian):**
```bash
sudo apt update
sudo apt install -y docker-compose-plugin
docker compose version   # debe mostrar algo como "Docker Compose version v2.x"
```

Si por algún motivo no puedes instalar el plugin, revisa si tienes el
binario viejo con guion:
```bash
docker-compose --version
```
Si existe, usa `docker-compose` (con guion) en vez de `docker compose`
en TODOS los comandos de este proyecto (ej: `docker-compose up -d`).

**Importante:** hasta que `docker compose` no responda correctamente,
CUALQUIER comando `docker compose exec ...` va a fallar — por eso viste
también `curl: Failed to connect to localhost port 5000`: el backend
nunca llegó a levantarse. Corrige esto primero, luego repite el orden
completo de comandos (ver siguiente sección).

## Orden correcto de comandos al arrancar por primera vez

Un error común es copiar comandos salteados o en el orden equivocado.
El orden correcto, desde la carpeta donde está el `.zip`, es:

```bash
# 1. Descomprimir y entrar al proyecto (ojo: "cd" al nombre real de la carpeta)
unzip oruro-travel-planner.zip
cd oruro-travel-planner
ls   # deberías ver: backend/ mobile/ docs/ docker-compose.yml README.md ...

# 2. Variables de entorno del backend
cp backend/.env.example backend/.env

# 3. Levantar Postgres + backend (con "docker compose", sin -d antes de instalar el plugin)
docker compose up -d postgres backend

# 4. Recién AHORA, con el backend ya arriba, aplicar migraciones y seeds
docker compose exec backend flask db upgrade
docker compose exec backend python database/seeds/seed_data.py

# 5. Verificar
curl http://localhost:5000/api/v1/health
```

Si `cd oruro-travel-planner` falla con "No existe el archivo o directorio",
es porque el `unzip` de arriba falló (revisa que el `.zip` esté en tu
directorio actual con `ls *.zip`, o usa la ruta completa donde lo
descargaste, ej: `unzip ~/Descargas/oruro-travel-planner.zip`).

## `flutter pub get` falla con "version solving failed" (conflicto de `freezed`/`analyzer`/`meta`)

**Causa:** versiones de paquetes de generación de código (`freezed`,
`json_serializable`, `riverpod_generator`, `build_runner`) que requieren
una versión de `analyzer`/`meta` más nueva que la que trae fijada tu
Flutter SDK actual (esto pasa sobre todo con Flutter/Dart algo
desactualizados, ej. Dart 3.4.x).

**Ya corregido en el proyecto:** estos paquetes se quitaron de
`pubspec.yaml` porque el código real no los usa — todos los modelos
(`shared/models/`) están escritos a mano con `fromJson` manual, sin
codegen. Si descargaste el `.zip` antes de esta corrección, o si tú
mismo agregaste esos paquetes, quítalos de `pubspec.yaml` (sección
`dependencies` y `dev_dependencies`): `freezed_annotation`,
`json_annotation`, `riverpod_annotation`, `freezed`, `json_serializable`,
`riverpod_generator`, `build_runner`, `mockito`. Luego:
```bash
flutter clean
flutter pub get
```

Alternativa si en el futuro sí necesitas codegen: actualiza Flutter
primero (`flutter upgrade`), que trae una versión de `meta` más nueva y
suele resolver el conflicto por sí sola.

## "No se pudo conectar al backend" / DioException en Flutter

**Causa #1 (la más común): API_BASE_URL mal configurada para tu entorno.**
Revisa `mobile/oruro_travel/lib/core/config/api_config.dart`:
- Emulador Android → debe usar `10.0.2.2`, NUNCA `localhost`.
- Dispositivo físico → debe usar la IP local de tu PC (`192.168.x.x`), y
  el teléfono debe estar en la misma red WiFi que tu computadora.
- Verifica corriendo `curl http://TU_IP:5000/api/v1/health` desde otra
  terminal mientras el backend está arriba.

**Causa #2: el backend no está corriendo.**
```bash
docker compose ps        # revisa que "backend" esté "Up"
docker compose logs backend
```

**Causa #3: firewall bloqueando el puerto 5000 (dispositivo físico).**
```bash
sudo ufw allow 5000/tcp
```

---

## Error de CORS en el navegador / Flutter Web

Backend responde 200 pero el navegador bloquea la respuesta.
→ Verifica `backend/.env`, variable `CORS_ORIGINS`, e incluye el origen
exacto desde el que sirves Flutter Web (ej. `http://localhost:PUERTO`).
Reinicia el backend después de cambiar `.env`.

---

## `flask db upgrade` falla con "could not connect to server"

PostgreSQL no está corriendo, o `DATABASE_URL` en `.env` no coincide con
tus credenciales reales.
```bash
docker compose ps postgres
docker compose logs postgres
```
Si usas Postgres instalado directamente (sin Docker), verifica:
```bash
sudo systemctl status postgresql
```

---

## `ModuleNotFoundError` al correr `python run.py`

No activaste el entorno virtual, o falta instalar dependencias:
```bash
source backend/venv/bin/activate
pip install -r backend/requirements.txt
```

---

## Flutter: "Target of URI doesn't exist" al abrir el proyecto

Faltan las carpetas nativas (`android/`, `ios/`) y/o no corriste
`flutter pub get`. Ver `docs/SETUP.md` sección 7:
```bash
cd mobile/oruro_travel
flutter create --org com.orurotravelplanner --project-name oruro_travel .
flutter pub get
```

---

## El generador de viajes devuelve un itinerario vacío / con "warnings"

Es esperado si:
- El presupuesto es muy bajo para los lugares disponibles con ese interés.
- El rango horario (`start_time`–`end_time`) es muy corto.
- No hay lugares cargados: corre los seeds:
  ```bash
  docker compose exec backend python database/seeds/seed_data.py
  ```
Los `warnings` en la respuesta de `/planner/generate` explican exactamente
qué se excluyó y por qué (ver `docs/API.md`).

---

## El login funciona pero al refrescar la app pide login otra vez

El `access_token` expira en 60 min por defecto (`JWT_ACCESS_TOKEN_EXPIRES_MINUTES`
en `.env`). El cliente Flutter ya implementa refresco automático
(`api_client.dart`), pero si el **refresh_token** también expiró (30 días
por defecto) o `flutter_secure_storage` se limpió (ej. reinstalaste la
app), tendrás que loguearte de nuevo. Esto es comportamiento esperado.

---

## `pytest` falla con errores de base de datos

Necesitas una base de datos de pruebas separada:
```bash
docker compose exec postgres createdb -U oruro_user oruro_travel_db_test
```
o localmente:
```bash
createdb oruro_travel_db_test
```

---

## Notificaciones push (Firebase) no llegan

Es esperado si no configuraste Firebase (ver `docs/WHERE_TO_CHANGE.md` →
"¿Dónde cambio Firebase?"). El endpoint `GET /api/v1/notifications` sigue
funcionando igual (lista notificaciones guardadas en PostgreSQL); lo que
falta sin Firebase es el **envío push real** al dispositivo. Esto es
intencional: el proyecto no debe depender de Firebase para funcionar en
desarrollo.

---

## Mapa en blanco / tiles no cargan

`map_screen.dart` usa tiles de OpenStreetMap públicos
(`https://tile.openstreetmap.org/...`), que requieren conexión a internet
real (no funcionan completamente offline). Si estás sin internet, el mapa
no mostrará el fondo pero los marcadores seguirán funcionando una vez
restaurada la conexión.

---

## "No se pudo generar el APK" / errores de Gradle

Verifica versión de Java:
```bash
java -version   # debe ser 17
```
Limpia y reintenta:
```bash
cd mobile/oruro_travel
flutter clean
flutter pub get
flutter build apk --release
```

---

## Checklist de verificación end-to-end (ver también sección 23 del prompt original)

```bash
# 1. Postgres arriba
docker compose ps postgres

# 2. Backend responde
curl http://localhost:5000/api/v1/health

# 3. Migraciones aplicadas
docker compose exec backend flask db current

# 4. Seeds cargados
curl http://localhost:5000/api/v1/places | head -c 300

# 5. Registro funciona
curl -X POST http://localhost:5000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Password123","full_name":"Test User"}'

# 6. Login funciona
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Password123"}'

# 7. Flutter compila y arranca
cd mobile/oruro_travel && flutter run --dart-define=API_ENV=emulator
```

**Nota de honestidad**: los pasos 1-6 se pueden verificar con los comandos
de arriba en tu máquina. El paso 7 (compilación y ejecución real de la app
Flutter en un emulador/dispositivo) requiere el SDK de Flutter instalado y
un emulador/dispositivo conectado — no se pudo ejecutar dentro del entorno
donde se generó este proyecto (sin Flutter SDK ni emulador disponibles).
El código fue escrito siguiendo las APIs reales de cada paquete usado,
pero **verifica tú mismo el build completo** siguiendo `docs/SETUP.md` y
reporta cualquier error de compilación para corregirlo.
