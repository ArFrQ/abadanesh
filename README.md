# Abadanesh

## About the Project

**Abadanesh** is a university issue management platform designed to help resolve problems reported by students and university staff.

The system provides a platform for reporting and managing issues related to university infrastructure, electrical systems, technical equipment, sanitation, campus facilities, and other university services. It also allows users to submit suggestions for improving the university environment.

Abadanesh focuses on the entire problem-solving process, enabling coordinators to review reports, assign them to responsible departments, monitor their progress, and follow up until the issues are resolved.

## Backend Setup & Running

### Prerequisites

- **Local:** Python `>= 3.12` and [uv](https://docs.astral.sh/uv/)
- **Containerized:** Docker

### 1. Environment Configuration

Copy `.env.example` to `.env` and adjust the values as needed:

```bash
cp .env.example .env
```

By default (`ENVIRONMENT=dev`), the application uses a local SQLite database (`app.db`) and seeds an initial superadmin (`FIRST_SUPERADMIN` / `FIRST_SUPERADMIN_PASSWORD`) on startup.

> **Production note:** When `ENVIRONMENT=prod`, you must set a custom `SECRET_KEY` and list explicit origins in `CORS_ALLOWED_ORIGINS` (wildcards `["*"]` are rejected). Swagger/ReDoc docs are disabled in production.

### 2. Run Locally with FastAPI

Install dependencies (including dev tools) and start the development server:

```bash
uv sync
uv run fastapi dev src/main.py
```

For production-style serving locally:

```bash
uv run fastapi run src/main.py --host 0.0.0.0 --port 8000
```

Once running, the API is available at `http://localhost:8000`:

- Health check: `GET /health`
- Swagger UI (dev only): `http://localhost:8000/docs`
- ReDoc (dev only): `http://localhost:8000/redoc`

### 3. Run with Docker

Build the image and run the container (passing your `.env` file):

```bash
docker build -t abadanesh-backend .
docker run --rm -p 8000:8000 --env-file .env abadanesh-backend
```

The container listens on port `8000` via `entrypoint.sh` (`fastapi run src/main.py --host 0.0.0.0 --port 8000`).

### 4. Tests & Quality Checks

```bash
uv run pytest -v
uv run ruff check src tests
uv run ruff format --check src tests
uv run pyright
uv run pyrefly check
```

### Project Structure

```text
src/
├── main.py          # FastAPI app, lifespan, CORS, exception handler, routers
├── core/            # Config, async SQLAlchemy DB, JWT/password security, logging, base errors
├── auth/            # Login endpoint, OAuth2/JWT dependencies, auth service & schemas
└── users/           # User model, repository, service, router, schemas, exceptions
```

## Team Members

- Saam Shahrouzi
- Zahra Yaghoubi
- Sajad Davoudabadi
- Kosar Rostamian

## Analysis and Design Documentation

The project's analysis and design documents are located in the `docs/` directory:

| Path | Description |
|---|---|
| [Architecture](docs/arch/arch.md) | Layered design and the [current authentication contract](docs/arch/arch.md#current-authentication). |
| `docs/srs/srs.md` | Software Requirements Specification |
| `docs/activity-diagram/activity-diagram.md` | Activity Diagrams |
| `docs/class-diagram/class-diagram.md` | Class Diagram |
| `docs/us/` | User Stories and their acceptance criteria, organized by actor. |


### User Stories Organization

The `docs/us/` directory contains user stories grouped by actor or functional category:

- **admin/** – User stories related to system administration and user management.
- **system/** – User stories describing system-wide behavior.
- **technician/** – User stories related to handling assigned issues and updating their progress.
- **coordinator/** – User stories related to reviewing reports, assigning issues, and monitoring resolution.
- **reporter/** – User stories related to submitting reports, tracking issues, and receiving notifications.
