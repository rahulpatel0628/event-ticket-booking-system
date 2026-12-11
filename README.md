# Event Ticket Booking System

A full-stack event ticket booking application built for Incubyte's TDD Kata.

**Stack:** FastAPI, PostgreSQL (Docker), SQLAlchemy 2.0, Pydantic, pytest, React (Vite), Tailwind CSS.

> **Status: work in progress.** The backend foundation and user registration are done.
> Login, events, booking, cancellation and the React frontend are still to come.

## Progress

- [x] Project setup, PostgreSQL with Docker Compose
- [x] Health check endpoint
- [x] Database connection and settings from `.env`
- [x] Password hashing (Argon2)
- [x] User model, schemas, repository and service
- [x] `POST /api/auth/register`
- [ ] Duplicate email returns `409`
- [ ] Login and JWT, protected routes, roles
- [ ] Events CRUD, search, seats
- [ ] Booking (with concurrency safety) and cancellation
- [ ] React frontend
- [ ] Screenshots and test report

## Project structure

```
backend/
  app/
    api/            route handlers
    core/           settings, security, exceptions
    db/             engine, session, Base
    models/         SQLAlchemy models
    repositories/   database access
    schemas/        Pydantic request/response models
    services/       business rules
  tests/
frontend/           (to be added)
prompts/            AI conversation exports
screenshots/
docker-compose.yml
```

## Local setup (backend)

Requires Python 3.11+, Docker Desktop and Git.

```powershell
git clone http://github.com/rahulpatel0628/event-ticket-booking-system.git
cd event-ticket-booking-system

# 1. Start PostgreSQL
docker compose up -d

# 2. Create the environment file
copy backend\.env.example backend\.env
# then edit backend\.env and set the password to local_dev_password

# 3. Python environment
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 4. Run the tests
pytest -v

# 5. Run the API
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the Swagger UI.

**Note:** tables are currently created by the test fixture (`create_all`). Run `pytest` once on a fresh database before using the API. Automatic table creation at startup will be added later.

## Development approach

The project is built test-first (Red, Green, Refactor) with small commits. The git history shows each failing test before its implementation.

## My AI Usage

**Tools used:** Claude (Anthropic) via chat, and Cursor.

**How they were used:**
- Claude acted as a mentor: it proposed the architecture, drafted tests and implementations step by step, and helped diagnose errors (for example a UTF-16 `requirements.txt` and a psycopg driver mismatch).
- Commits where Claude helped carry a `Co-authored-by: Claude <noreply@anthropic.com>` trailer.
- Cursor: *(fill in honestly what, if anything, you used its AI features for.)*

**What I verified myself:** I ran every test, checked the database contents, and reviewed each file before committing.

**Reflection:** *(write this yourself in your own words before submitting: what AI sped up, what it got wrong that you caught, and what you learned.)*

The full, unedited conversation exports are in the `prompts/` folder.