# SETUP — Guía de instalación paso a paso (Linux Zorin / Ubuntu)

Esta guía asume **Linux Zorin OS** (basado en Ubuntu). Todos los comandos
son para `apt` / bash. Si usas otra distro, los pasos son casi idénticos,
solo cambia el gestor de paquetes.

---

## 0. Resumen de lo que vas a instalar

| Herramienta | Para qué sirve |
|---|---|
| Python 3.11+ | Backend Flask |
| PostgreSQL 16 | Base de datos |
| Flutter SDK | App móvil |
| Docker + Docker Compose (opcional pero recomendado) | Levantar Postgres + backend sin instalarlos manualmente |
| Android Studio o VS Code + extensión Flutter | Editar/ejecutar la app |

---

## 1. Instalar Python

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
python3 --version   # debe mostrar 3.11 o superior
```

## 2. Instalar PostgreSQL

### Opción A (recomendada): con Docker — no instalas Postgres en tu sistema
Ver sección 5 "Levantar todo con Docker" más abajo. Sáltate esta sección 2.

### Opción B: PostgreSQL instalado directamente en Zorin
```bash
sudo apt update
sudo apt install -y postgresql postgresql-contrib
sudo systemctl enable postgresql
sudo systemctl start postgresql

sudo -u postgres psql -c "CREATE USER oruro_user WITH PASSWORD 'oruro_pass';"
sudo -u postgres psql -c "CREATE DATABASE oruro_travel_db OWNER oruro_user;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE oruro_travel_db TO oruro_user;"
```

## 3. Instalar Docker (recomendado)

```bash
sudo apt update
sudo apt install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Para usar docker sin sudo (cierra sesión y vuelve a entrar después):
sudo usermod -aG docker $USER
```

## 4. Instalar Flutter

```bash
sudo apt update
sudo apt install -y curl git unzip xz-utils zip libglu1-mesa

cd ~
git clone https://github.com/flutter/flutter.git -b stable

echo 'export PATH="$PATH:$HOME/flutter/bin"' >> ~/.bashrc
source ~/.bashrc

flutter doctor
```

`flutter doctor` te dirá qué falta. Como mínimo para Android:

```bash
sudo apt install -y openjdk-17-jdk
# Instala Android Studio desde https://developer.android.com/studio
# y desde SDK Manager instala el Android SDK; crea un emulador (AVD Manager).
```

---

## 5. Levantar todo con Docker (recomendado — la forma más rápida)

Desde la raíz del proyecto (`oruro-travel-planner/`):

```bash
cp backend/.env.example backend/.env
docker compose up -d postgres backend
```

Verifica que responde:
```bash
curl http://localhost:5000/api/v1/health
# {"status":"ok","service":"oruro-travel-planner-api"}
```

Aplicar migraciones y seeds dentro del contenedor:
```bash
docker compose exec backend flask db upgrade
docker compose exec backend python database/seeds/seed_data.py
```

Ver logs / detener:
```bash
docker compose logs -f backend
docker compose down          # detiene
docker compose down -v       # detiene y borra datos de Postgres
```

pgAdmin opcional (`http://localhost:5050`):
```bash
docker compose --profile tools up -d
```

Si usas Docker, **sáltate la sección 6**.

---

## 6. Ejecutar el backend SIN Docker (entorno virtual Python)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# Ajusta DATABASE_URL si tu Postgres local difiere del valor por defecto.

export FLASK_APP=run.py
flask db upgrade

python database/seeds/seed_data.py

python run.py
```

El backend queda en `http://0.0.0.0:5000` (== `http://localhost:5000`).

### Comandos de Alembic
```bash
flask db migrate -m "descripción del cambio"   # nueva migración
flask db upgrade                                # aplicar pendientes
flask db downgrade                               # revertir la última
```

---

## 7. Ejecutar Flutter

El código entregado está en `mobile/oruro_travel/lib/` y `pubspec.yaml`,
pero **le faltan las carpetas nativas `android/`, `ios/`, `web/`**, que
Flutter genera automáticamente y que no se incluyen porque dependen de tu
SDK/máquina. Genéralas una sola vez:

```bash
cd mobile/oruro_travel

# Genera el andamiaje nativo. Si te pregunta si sobrescribir pubspec.yaml,
# responde "n" para conservar el que ya trae el proyecto.
flutter create --org com.orurotravelplanner --project-name oruro_travel .

flutter pub get
flutter doctor
```

### Ejecutar en un emulador Android
```bash
flutter emulators
flutter emulators --launch <nombre_del_emulador>
flutter run --dart-define=API_ENV=emulator
```

### Ejecutar en un dispositivo físico Android (por USB)
1. Activa "Opciones de desarrollador" y "Depuración USB" en el teléfono.
2. Conéctalo por USB y acepta el diálogo de depuración.
3. PC y teléfono deben estar en la **misma red WiFi**.
4. Obtén tu IP local:
   ```bash
   ip a | grep "inet " | grep -v 127.0.0.1
   ```
5. Corre la app apuntando a esa IP:
   ```bash
   flutter run --dart-define=API_ENV=device --dart-define=DEVICE_IP=192.168.1.15
   ```
6. Abre el puerto en el firewall si es necesario:
   ```bash
   sudo ufw allow 5000/tcp
   ```

### Generar APK
```bash
flutter build apk --release --dart-define=API_ENV=production --dart-define=PRODUCTION_API_URL=https://tu-backend-real.com
# build/app/outputs/flutter-apk/app-release.apk
```

### Generar AAB (Google Play)
```bash
flutter build appbundle --release --dart-define=API_ENV=production --dart-define=PRODUCTION_API_URL=https://tu-backend-real.com
# build/app/outputs/bundle/release/app-release.aab
```

---

## 8. Ejecutar los tests

### Backend
```bash
cd backend
source venv/bin/activate
createdb oruro_travel_db_test   # o: docker compose exec postgres createdb -U oruro_user oruro_travel_db_test
pytest
```

### Flutter
```bash
cd mobile/oruro_travel
flutter test
```

---

## 9. Resumen de comandos del día a día

```bash
# Levantar backend + BD
docker compose up -d postgres backend

# Ver logs
docker compose logs -f backend

# Correr la app en el emulador
cd mobile/oruro_travel && flutter run --dart-define=API_ENV=emulator

# Migración nueva tras cambiar un modelo
docker compose exec backend flask db migrate -m "mensaje"
docker compose exec backend flask db upgrade
```

Continúa con `docs/WHERE_TO_CHANGE.md` para saber dónde tocar cada cosa, y
`docs/TROUBLESHOOTING.md` si algo falla.
