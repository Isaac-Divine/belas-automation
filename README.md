# Belas Automation API

A production-style starter backend for business workflow automation. It manages **customers**, **leads** and **appointments** behind a clean REST API, and is structured so that automation features (n8n, WhatsApp, email, AI) can be added later without rewriting the foundation.

## Features

- Customer CRUD (create, list, get, replace, delete)
- Lead tracking with a status pipeline (`new → contacted → qualified → converted / lost`) and priority (`low`, `medium`, `high`)
- Appointment scheduling with statuses (`scheduled`, `completed`, `cancelled`)
- Request/response validation (email, phone, enums, timezone-aware datetimes)
- Clean error responses: 404 for missing records, 422 for invalid input, generic 500 that never leaks internals
- Alembic database migrations
- Automated tests that run against an in-memory database
- Docker + Docker Compose, GitHub Actions CI
- Interactive API docs at `/docs` and `/redoc`

## Architecture

```
HTTP request
   ↓
Route        app/api/routes/*   parse + validate input, call a service, return the response
   ↓
Service      app/services/*     business logic and database queries
   ↓
Model        app/models/*       SQLAlchemy classes mapped to tables
   ↓
PostgreSQL
```

Routes never contain business logic. Services never know about HTTP: they raise `NotFoundError`, and `main.py` turns it into a 404 response. Pydantic schemas (`app/schemas/*`) define what the API accepts and returns; SQLAlchemy models (`app/models/*`) define what is stored.

## Tech stack

Python 3.14+ · FastAPI · Uvicorn · PostgreSQL · SQLAlchemy 2.x · Alembic · Pydantic v2 · pydantic-settings · pytest · pytest-asyncio · httpx · Docker · GitHub Actions

## Project structure

```
app/
├── main.py              # FastAPI app, error handlers, /health, router registration
├── core/
│   ├── config.py        # Settings loaded from environment variables
│   ├── database.py      # Engine, session factory, Base, get_db dependency
│   └── exceptions.py    # NotFoundError
├── models/              # SQLAlchemy models (database tables)
├── schemas/             # Pydantic schemas (API input/output)
├── services/            # Business logic
└── api/
    ├── deps.py          # Shared route dependencies (DB session, id/pagination params)
    └── routes/          # customers, leads, appointments endpoints
alembic/                 # Migration environment and versions
tests/                   # pytest suite (in-memory SQLite)
Dockerfile
docker-compose.yml
.github/workflows/tests.yml
```

## Local setup

Requires Python 3.14+.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env               # then edit .env with your real values
```

## PostgreSQL setup

Create a database and user (replace the password):

```sql
CREATE USER belas_user WITH PASSWORD 'choose-a-strong-password';
CREATE DATABASE belas_automation OWNER belas_user;
```

Or start only the database from Docker Compose: `docker compose up db -d` (port 5432 is bound to localhost).

## Environment variables

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | SQLAlchemy connection string, e.g. `postgresql+psycopg://user:password@localhost:5432/belas_automation`. **Required.** Special characters in the password must be URL-encoded. |
| `APP_NAME` | Title shown in the API docs |
| `ENVIRONMENT` | `development`, `production`, etc. |
| `DEBUG` | `true` logs generated SQL and enables debug-level logs. It never exposes stack traces to API users. |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Used by Docker Compose only |

Never commit `.env`. It is listed in `.gitignore`.

## Running migrations

```bash
alembic upgrade head        # apply all migrations
alembic downgrade base      # undo everything
alembic revision --autogenerate -m "describe change"   # after changing a model
```

## Starting the API

```bash
uvicorn app.main:app --reload
```

- Health check: http://localhost:8000/health
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Running tests

```bash
pytest
```

Tests use an in-memory SQLite database created per test and override the app's database dependency. They never connect to PostgreSQL and ignore your `.env`.

## Docker

```bash
cp .env.example .env               # set POSTGRES_PASSWORD (and user/db name)
docker compose up --build
```

This starts PostgreSQL and the API. The API container applies migrations (`alembic upgrade head`) and then starts Uvicorn on port 8000. Data persists in the `postgres_data` volume; remove it with `docker compose down -v`.

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Liveness check |
| POST | `/api/v1/customers` | Create a customer |
| GET | `/api/v1/customers` | List customers (`skip`, `limit`) |
| GET | `/api/v1/customers/{customer_id}` | Get a customer |
| PUT | `/api/v1/customers/{customer_id}` | Replace a customer |
| DELETE | `/api/v1/customers/{customer_id}` | Delete a customer and their leads/appointments |
| POST | `/api/v1/leads` | Create a lead (starts as `new`) |
| GET | `/api/v1/leads` | List leads (`skip`, `limit`) |
| GET | `/api/v1/leads/{lead_id}` | Get a lead |
| PATCH | `/api/v1/leads/{lead_id}/status` | Change lead status |
| POST | `/api/v1/appointments` | Create an appointment (starts as `scheduled`) |
| GET | `/api/v1/appointments` | List appointments (`skip`, `limit`) |
| GET | `/api/v1/appointments/{appointment_id}` | Get an appointment |
| PATCH | `/api/v1/appointments/{appointment_id}/status` | Change appointment status |

## Future automation features

This starter deliberately contains no integrations. The service layer is where these would plug in:

- n8n workflows triggered by lead and appointment changes
- WhatsApp Business API and email notifications
- Appointment reminders and automated follow-ups
- AI-assisted lead qualification (OpenAI)
- CRM workflows and customer retention automation
- Authentication, duplicate-customer detection, and a Postgres-backed CI test job
