# Job Tracker API

A multi-user REST API for tracking job applications, built with FastAPI,
PostgreSQL and Docker.

**Live demo:** https://job-tracker-5n9f.onrender.com/docs

> Hosted on free plans, so the first request after a quiet period can take up to a minute while the server wakes up.

## Features
- User registration and login with JWT authentication (Argon2 password hashing)
- Full CRUD for job applications
- Each user can only access their own data (ownership checks, covered by tests)
- Filtering by status and company, pagination with validated limits
- Request/response validation with Pydantic
- Automated tests with pytest (isolated in-memory test database)
- Dockerized: API + PostgreSQL started with one command
- Database migrations with Alembic
- AI extraction (Gemini): paste a job post and get a saved application with company, role, skills and location. Runs locally, because Google blocks the free hosted server's region

## Screenshot
![API overview](docs/overview.png)

## Tech stack
FastAPI, SQLAlchemy, PostgreSQL, Pydantic, JWT, pytest, Docker Compose

## Run with Docker
```bash
cp .env.example .env      # then set a real SECRET_KEY (and GEMINI_API_KEY for the AI feature)
docker compose up --build
```
Open http://127.0.0.1:8000/docs

## Configuration
Set these in `.env` (see `.env.example`):
- `SECRET_KEY`: signs login tokens
- `DATABASE_URL`: PostgreSQL connection string
- `GEMINI_API_KEY`: needed only for the AI feature
- `GEMINI_MODEL`: Gemini model name (default set in `config.py`)

## Migrations
Tables are managed with Alembic. The Docker image runs `alembic upgrade head` on startup.

## Run tests
```bash
pip install -r requirements.txt
python -m pytest -v
```

## Deployment
Deployed on Render (Docker) with a Neon PostgreSQL database.
Secrets are set as environment variables, not stored in the repo.

## Project structure
- `main.py`: app entry point
- `routers/`: route handlers (applications, users)
- `models.py`: database tables
- `schemas.py`: request/response models
- `security.py`: password hashing and JWT
- `dependencies.py`: DB session and current-user dependencies
- `tests/`: pytest tests

