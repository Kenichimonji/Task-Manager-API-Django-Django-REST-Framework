# Task Manager API — Django + Django REST Framework

API REST construida con **Django** y **Django REST Framework**, con
autenticación **JWT** (`djangorestframework-simplejwt`) y aislamiento de
datos por usuario a nivel de permisos. Proyecto de portafolio para
demostrar dominio de Django además de FastAPI.

## Arquitectura

```mermaid
flowchart LR
    Client[Cliente] -->|JWT Bearer| API[Django REST Framework]
    API --> Auth[auth/register, auth/login, auth/refresh]
    API --> Tasks[tasks/ CRUD]
    Auth --> DB[(PostgreSQL)]
    Tasks --> DB
```

Cada usuario solo puede ver, editar o borrar **sus propias tareas** — se
aplica tanto a nivel de queryset (`get_queryset`) como a nivel de objeto
(permiso `IsOwner`), como defensa en profundidad.

## Stack técnico

| Capa | Tecnología |
|---|---|
| Framework | Django 6 + Django REST Framework |
| Autenticación | JWT (djangorestframework-simplejwt) |
| Base de datos | PostgreSQL (dev/test: SQLite automático) |
| Config | django-environ (variables de entorno) |
| Servidor | Gunicorn |
| Contenedores | Docker / Docker Compose |
| Tests | pytest + pytest-django |

## Endpoints

| Método | Ruta | Descripción | Auth |
|---|---|---|---|
| POST | `/api/auth/register/` | Registra un nuevo usuario | No |
| POST | `/api/auth/login/` | Login → access + refresh token | No |
| POST | `/api/auth/refresh/` | Renueva el access token | No |
| GET/POST | `/api/tasks/` | Lista o crea tareas (solo propias) | Sí |
| GET/PATCH/DELETE | `/api/tasks/{id}/` | Detalle/edición/borrado (solo dueño) | Sí |

## Cómo correr el proyecto

### Con Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

API disponible en `http://localhost:8000/api/`. Panel de administración de
Django en `http://localhost:8000/admin/` (crear superusuario con
`docker compose exec web python manage.py createsuperuser`).

### Local (sin Docker)

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Sin `DATABASE_URL` definida, usa SQLite local automáticamente — ideal para
desarrollo rápido.

## Tests

```bash
pytest -v
```

9 tests cubriendo registro, login (éxito/fallo), aislamiento de tareas por
usuario, y permisos a nivel de objeto.

## Notas de diseño

- **Permisos en dos capas**: el queryset ya filtra por `owner`, y además el
  permiso `IsOwner` verifica a nivel de objeto — si alguien adivina un ID
  ajeno, recibe 404, no 403 (no revela que el recurso existe).
- **django-environ**: la configuración de base de datos cambia sola entre
  SQLite (desarrollo/tests) y PostgreSQL (Docker/producción) según la
  variable `DATABASE_URL`, sin tocar código.
- **JWT con refresh token**: separa el token de corta duración (`access`)
  del de renovación (`refresh`), patrón estándar de producción.
