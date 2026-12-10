# Turing Tickets — API

API REST de un sistema de **tickets de soporte TI**: los usuarios levantan incidencias y les dan seguimiento con comentarios; los administradores las priorizan, asignan y resuelven.

Proyecto de la prueba técnica de Turing-IA (wireframe B). El frontend que consume esta API está en [turing-tickets-frontend](https://github.com/80chucho08/turing-tickets-frontend).

- **Sitio en producción:** https://turing-tickets-frontend.vercel.app
- **API en producción:** https://turing-tickets-api.onrender.com · [Swagger](https://turing-tickets-api.onrender.com/docs)
- **Swagger (local):** http://localhost:8000/docs
- **Colección de Postman:** [`postman/`](postman/)

> La API está en el plan gratuito de Render: si lleva un rato sin uso, la primera petición tarda unos 50 segundos mientras se despierta.

## Funcionalidades

- Registro e inicio de sesión con **JWT**; contraseñas con **bcrypt**.
- Dos roles:
  - **user:** crea tickets, ve y edita los suyos (mientras estén abiertos) y comenta.
  - **admin:** ve todos los tickets, cambia estado y prioridad, asigna a otros admins, elimina y administra categorías.
- **CRUD completo** de tickets y categorías (GET, POST, PUT, DELETE).
- Listado de tickets con **filtros** (categoría, estado, prioridad), **búsqueda** por título y **paginación**.
- Comentarios de seguimiento por ticket (no se permiten en tickets ya cerrados).
- Validación de datos con Pydantic, CORS, manejo global de errores y logging de cada request.
- **56 tests** con pytest sobre una base de datos aparte.

## Stack

| Capa | Tecnología |
| --- | --- |
| Lenguaje | Python 3.13 |
| Framework | FastAPI |
| ORM y migraciones | SQLAlchemy 2 + Alembic |
| Validación | Pydantic 2 |
| Base de datos | PostgreSQL 16 (Docker) |
| Seguridad | PyJWT, bcrypt |
| Tests | pytest + TestClient (httpx) |

## Requisitos

- Python 3.12 o superior
- Docker Desktop (para PostgreSQL)
- Git

## Instalación y ejecución local

Los comandos son para PowerShell en Windows; en macOS/Linux cambia la activación del entorno por `source .venv/bin/activate` y `copy` por `cp`.

```powershell
# 1. Clonar e instalar dependencias
git clone https://github.com/80chucho08/turing-tickets-backend.git
cd turing-tickets-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Variables de entorno
copy .env.example .env

# 3. Levantar PostgreSQL (contenedor tickets-db en el puerto 5433)
docker compose up -d

# 4. Crear las tablas y cargar datos de ejemplo
alembic upgrade head
python -m scripts.seed

# 5. Arrancar la API
uvicorn app.main:app --reload
```

La API queda en http://localhost:8000 y la documentación interactiva en http://localhost:8000/docs.

Para los siguientes arranques basta con prender el contenedor (`docker compose up -d` o *Start* en Docker Desktop), activar el entorno y correr `uvicorn`.

### Variables de entorno

| Variable | Descripción | Valor local |
| --- | --- | --- |
| `DATABASE_URL` | Conexión a PostgreSQL | `postgresql+psycopg://tickets:tickets@localhost:5433/tickets` |
| `JWT_SECRET` | Clave para firmar los tokens (usa una cadena larga y aleatoria) | — |
| `JWT_ALGORITHM` | Algoritmo del JWT | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Vigencia del token | `60` |
| `CORS_ORIGINS` | Orígenes permitidos (lista JSON) | `["http://localhost:5173"]` |

## Usuarios de prueba

El seed (`python -m scripts.seed`) crea estos usuarios, 5 categorías, 16 tickets y 6 comentarios. Se puede correr varias veces sin duplicar datos.

| Rol | Email | Contraseña |
| --- | --- | --- |
| admin | admin@example.com | Admin123! |
| admin | soporte@example.com | Soporte123! |
| user | maria@example.com | Usuario123! |
| user | carlos@example.com | Usuario123! |
| user | sofia@example.com | Usuario123! |

> Solo para desarrollo local.

## Endpoints

Las rutas marcadas con candados requieren `Authorization: Bearer <token>`; con 🛡️ además rol admin.

| Método | Ruta | Descripción |
| --- | --- | --- |
| POST | `/auth/register` | Crea una cuenta (rol user) |
| POST | `/auth/login` | Devuelve el JWT y los datos del usuario |
| GET | `/auth/me` 🔒 | Usuario autenticado |
| GET | `/tickets` 🔒 | Lista paginada. Query: `category_id`, `status`, `priority`, `search`, `page`, `limit` (máx. 50) |
| GET | `/tickets/{id}` 🔒 | Detalle (autor o admin) |
| POST | `/tickets` 🔒 | Crea un ticket (nace como `abierto`) |
| PUT | `/tickets/{id}` 🔒 | Edita. El autor: título, descripción, prioridad y categoría si está `abierto`. El admin: además estado y asignación |
| DELETE | `/tickets/{id}` 🛡️ | Elimina el ticket y sus comentarios |
| GET | `/tickets/{id}/comments` 🔒 | Comentarios en orden cronológico |
| POST | `/tickets/{id}/comments` 🔒 | Agrega un comentario (no en tickets cerrados) |
| GET | `/categories` | Lista de categorías (pública) |
| GET | `/categories/{id}` | Detalle de una categoría |
| POST | `/categories` 🛡️ | Crea una categoría |
| PUT | `/categories/{id}` 🛡️ | Edita una categoría |
| DELETE | `/categories/{id}` 🛡️ | Elimina una categoría sin tickets |
| GET | `/users` 🛡️ | Lista usuarios. Query: `role`, `only_active` |
| GET | `/meta` | Valores válidos de prioridad y estado |
| GET | `/health` | Estado de la API |

**Errores:** todas las respuestas de error tienen la forma `{"detail": "..."}` con el código correspondiente: `401` sin sesión, `403` sin permiso, `404` no existe, `409` conflicto (email o categoría repetidos, categoría en uso, ticket cerrado) y `422` datos inválidos.

### Postman

1. En Postman, **Import** → selecciona los dos archivos de [`postman/`](postman/).
2. Elige el environment **Turing Tickets - Local**.
3. **Run collection**: los logins guardan los tokens y los ids se pasan solos entre requests. Al final se borra lo creado durantes los tests. 

También se puede correr desde la terminal con Newman:

```powershell
npx newman run postman/turing-tickets.postman_collection.json -e postman/local.postman_environment.json
```

## Modelo de datos

Cuatro tablas en **tercera forma normal**. Rol, prioridad y estado son conjuntos fijos de valores, así que se guardan como `VARCHAR` con restricción `CHECK` en lugar de tablas catálogo.

```mermaid
erDiagram
    users ||--o{ tickets : "crea (created_by)"
    users |o--o{ tickets : "atiende (assigned_to)"
    categories ||--o{ tickets : clasifica
    tickets ||--o{ comments : tiene
    users ||--o{ comments : escribe

    users {
        int id PK
        varchar name
        varchar email UK
        varchar password_hash
        varchar role "admin | user"
        bool is_active
        timestamptz created_at
    }
    categories {
        int id PK
        varchar name UK
        text description
    }
    tickets {
        int id PK
        varchar title
        text description
        varchar priority "baja | media | alta | critica"
        varchar status "abierto | en_progreso | resuelto | cerrado"
        int category_id FK
        int created_by FK
        int assigned_to FK "nullable"
        timestamptz created_at
        timestamptz updated_at
    }
    comments {
        int id PK
        int ticket_id FK
        int user_id FK
        text body
        timestamptz created_at
    }
```

- Borrar un ticket borra sus comentarios (`ON DELETE CASCADE`).
- Una categoría o un usuario con tickets no se pueden borrar (`RESTRICT`); los usuarios se desactivan con `is_active`.
- Si se borra el admin asignado, el ticket queda sin asignar (`SET NULL`).

## Arquitectura y decisiones

El código está separado en capas; cada una tiene una sola responsabilidad:

```
router  →  service  →  model
(HTTP)     (reglas)    (tablas)
```

- **Routers:** solo reciben la petición, piden las dependencias (sesión de BD, usuario actual, admin) y devuelven el schema de salida.
- **Services:** contienen las reglas de negocio y lanzan errores de dominio (`NotFoundError`, `ForbiddenError`, `ConflictError`…) que un handler global convierte en respuestas HTTP.
- **Schemas (DTOs):** Pydantic valida la entrada, limpia espacios y rechaza campos desconocidos; la salida nunca expone `password_hash`.
- **Dependencias:** `CurrentUser` y `AdminUser` se inyectan con `Depends`, así la autorización queda declarada en la firma de cada ruta.
- **Middlewares:** CORS y un middleware propio que registra método, ruta, código y tiempo de cada request.
- **Seguridad:** el login responde lo mismo si falla el email o la contraseña, para no revelar qué cuentas existen; el registro público siempre asigna rol `user`.
- **Migraciones:** Alembic, con nombres de constraints consistentes para que los cambios de esquema sean predecibles.

## Deploy

| Pieza | Servicio |
| --- | --- |
| Base de datos | [Neon](https://neon.tech) (PostgreSQL 16, AWS us-east-1) |
| API | [Render](https://render.com) Web Service (Python 3.13, región Virginia) |

Configuración del Web Service en Render:

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT` (aplica migraciones pendientes en cada deploy)
- **Health Check Path:** `/health`
- **Variables:** `DATABASE_URL` (la cadena de Neon tal cual, la app le agrega el driver `psycopg`), `JWT_SECRET` y `CORS_ORIGINS` con la URL del frontend.

El seed se cargó una vez desde local apuntando `DATABASE_URL` a Neon.

## Tests

```powershell
python -m pytest -v
```

- Usan una base aparte, `tickets_test`, en el mismo contenedor de PostgreSQL; se crea sola la primera vez. Se puede cambiar con la variable `TEST_DATABASE_URL`.
- Cada test corre dentro de una transacción que se deshace al terminar: no dependen del orden y no tocan los datos de desarrollo.
- Cubren autenticación, permisos por rol, validaciones, filtros y paginación, reglas de edición, comentarios y los códigos de error.

## Estructura de carpetas

```
app/
├── core/          # configuración, seguridad (JWT, bcrypt), dependencias y excepciones
├── db/            # engine, sesión y base declarativa
├── middlewares/   # logging de requests
├── models/        # modelos SQLAlchemy y enums
├── routers/       # endpoints por recurso
├── schemas/       # DTOs de entrada y salida (Pydantic)
├── services/      # reglas de negocio
└── main.py        # app, middlewares, handlers de errores y routers
alembic/           # migraciones
postman/           # colección y environment de Postman
scripts/seed.py    # datos de ejemplo
tests/             # pruebas con pytest
docker-compose.yml # PostgreSQL local
```

## Autor

**Jesus Alfonso Navarro Carbajal** — prueba técnica para Turing-IA, diciembre 2026.
