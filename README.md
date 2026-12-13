# Event Ticket Booking System

A full-stack event ticket booking application built for Incubyte's **TDD Kata: Event Ticket Booking System**.
Users register, browse and search upcoming events, book tickets and cancel bookings.
Admins create events, add seats and delete events.

**Stack:** FastAPI · PostgreSQL 16 (Docker) · SQLAlchemy 2.0 · Pydantic · JWT · Argon2 · pytest + HTTPX ·
React (Vite) · Tailwind CSS · Vitest + React Testing Library

- **Repository:** `<paste your GitHub repo URL here>`
- **Deployed app (optional):** `<link or "not deployed">`

---

## Table of contents

1. [Screenshots](#screenshots)
2. [Features](#features)
3. [Folder structure](#folder-structure)
4. [Architecture](#architecture)
5. [Setup and run](#setup-and-run)
6. [Creating an admin](#creating-an-admin)
7. [Running the tests](#running-the-tests)
8. [API overview](#api-overview)
9. [Business rules](#business-rules)
10. [Key design decisions](#key-design-decisions)
11. [Development approach (TDD)](#development-approach-tdd)
12. [Known limitations](#known-limitations)
13. [My AI Usage](#my-ai-usage)
14. [Submission checklist](#submission-checklist)

---

## Screenshots

| | |
|---|---|
| **Login**<br>![Login](screenshots/01-login.png) | **Register**<br>![Register](screenshots/02-register.png) |
| **Dashboard with search and filters**<br>![Dashboard](screenshots/03-dashboard.png) | **Event details and booking**<br>![Event details](screenshots/04-event-details.png) |
| **Booking success**<br>![Booking success](screenshots/05-booking-success.png) | **My Bookings**<br>![My bookings](screenshots/06-my-bookings.png) |
| **Cancel confirmation**<br>![Cancel confirmation](screenshots/07-cancel-confirmation.png) | **Booking cancelled**<br>![Booking cancelled](screenshots/08-booking-cancelled.png) |
| **Admin dashboard**<br>![Admin dashboard](screenshots/09-admin-dashboard.png) | **Admin: event created**<br>![Admin event created](screenshots/10-admin-event-created.png) |

---

## Features

**Authentication**
- Registration and login with JWT bearer tokens
- Argon2 password hashing (plain-text passwords are never stored)
- User and Admin roles, protected endpoints, admin-only operations

**Events**
- Create, update, delete and add seats (admin only)
- List upcoming events, get one event by id
- Unique event codes, enforced on create and update
- Search by name, venue, category, date range and price range (filters combine)

**Booking**
- Book multiple tickets with quantity validation and an availability check
- Total price calculation and a stored price snapshot per booking
- Past or already-started events cannot be booked
- No overselling, including concurrent requests

**Booking management**
- View my bookings (newest first, with event details)
- Cancel: owner only, only before the event starts, only once
- Cancelling restores the seats exactly once

**Frontend**
- Registration and login, protected routes, session restore on refresh
- Upcoming events dashboard with search and filters
- Event details with quantity selector, total preview and booking
- My Bookings with cancel confirmation
- Admin dashboard (create event, add seats, delete event)
- Responsive layout with Tailwind CSS

---

## Folder structure

```
event-ticket-booking-system/
├── backend/
│   ├── app/
│   │   ├── main.py                      # FastAPI app, CORS, lifespan (creates tables)
│   │   ├── api/                         # HTTP layer
│   │   │   ├── auth.py                  #   POST /api/auth/register, /login
│   │   │   ├── users.py                 #   GET /api/users/me
│   │   │   ├── events.py                #   events CRUD, search, add-seats, book
│   │   │   ├── bookings.py              #   GET /api/bookings/me, POST /{id}/cancel
│   │   │   ├── dependencies.py          #   get_db, get_current_user, require_admin, service providers
│   │   │   └── error_handlers.py        #   domain errors -> HTTP status codes
│   │   ├── core/
│   │   │   ├── config.py                #   settings loaded from .env
│   │   │   ├── security.py              #   password hashing, JWT create/decode
│   │   │   └── exceptions.py            #   domain exceptions
│   │   ├── db/
│   │   │   ├── base.py                  #   SQLAlchemy declarative Base
│   │   │   └── session.py               #   engine and SessionLocal
│   │   ├── models/                      # SQLAlchemy models
│   │   │   ├── user.py
│   │   │   ├── event.py
│   │   │   └── booking.py
│   │   ├── repositories/                # database queries (flush only, never commit)
│   │   │   ├── user_repository.py
│   │   │   ├── event_repository.py
│   │   │   └── booking_repository.py
│   │   ├── schemas/                     # Pydantic request/response models
│   │   │   ├── user.py
│   │   │   ├── auth.py
│   │   │   ├── event.py
│   │   │   └── booking.py
│   │   └── services/                    # business rules
│   │       ├── auth_service.py
│   │       ├── event_service.py
│   │       └── booking_service.py
│   ├── tests/                           # pytest suite (unit, integration, API, concurrency)
│   │   ├── conftest.py                  #   dedicated test DB, shared fixtures
│   │   ├── test_booking_concurrency.py  #   12 threads race for seats
│   │   ├── test_cancel_concurrency.py   #   12 threads cancel the same booking
│   │   └── test_*.py                    #   models, repositories, services, endpoints, schemas
│   ├── pytest.ini
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── main.jsx                     # BrowserRouter + AuthProvider
│   │   ├── App.jsx                      # routes
│   │   ├── index.css                    # Tailwind import
│   │   ├── components/                  # Navbar, EventCard, SearchFilters, FormField,
│   │   │                                #   ProtectedRoute, AdminRoute (+ tests)
│   │   ├── pages/                       # LoginPage, RegisterPage, HomePage, EventDetailPage,
│   │   │                                #   MyBookingsPage, AdminPage (+ tests)
│   │   ├── context/AuthContext.jsx      # token, user, login, logout, session restore
│   │   ├── services/api.js              # fetch client with bearer token and readable errors
│   │   ├── utils/format.js              # money and date formatting
│   │   └── test/setup.js                # Testing Library matchers
│   ├── vite.config.js                   # Vite + Tailwind plugin + Vitest config
│   ├── package.json
│   └── .env.example
│
├── prompts/                             # complete, unedited AI conversation exports
├── screenshots/                         # screenshots used in this README
├── docker-compose.yml                   # PostgreSQL 16 with healthcheck and volume
├── test-report-backend.txt              # pytest output
├── test-report-frontend.txt             # Vitest output
├── .gitignore
└── README.md
```

---

## Architecture

```
React SPA (Vite + Tailwind)
        |  HTTP / JSON / JWT bearer token
        v
FastAPI routes  ->  Services (business rules)  ->  Repositories (queries)  ->  SQLAlchemy  ->  PostgreSQL
        |                  |
   Pydantic schemas   Domain exceptions -> central error handlers -> HTTP status codes
```

| Layer | Responsibility |
|---|---|
| Routes (`api/`) | HTTP only: parse request, call a service, build the response, **own the commit** |
| Services | Business rules; raise domain exceptions; never touch HTTP |
| Repositories | Queries and writes; **flush, never commit** |
| Models | Tables and database constraints |
| Schemas | Input validation and response shape |
| Core | Settings, JWT, hashing, exceptions |

---

## Setup and run

Requires **Docker Desktop**, **Python 3.11+**, **Node 20.19+** and **Git**. Commands are for Windows PowerShell.

### 1. Clone

```powershell
git clone <your-repo-url>
cd event-ticket-booking-system
```

### 2. Start PostgreSQL

```powershell
docker compose up -d
docker ps          # wait until STATUS shows (healthy)
```

### 3. Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend/.env`:

```
DATABASE_URL=postgresql+psycopg2://event_user:local_dev_password@localhost:5432/event_booking
JWT_SECRET_KEY=<generate one: python -c "import secrets; print(secrets.token_hex(32))">
```

Start the API:

```powershell
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger docs: http://127.0.0.1:8000/docs
- Tables are created automatically at startup.

### 4. Frontend (new terminal)

```powershell
cd frontend
copy .env.example .env        # VITE_API_URL=http://127.0.0.1:8000
npm install
npm run dev
```

App: http://localhost:5173

> **Order matters:** Docker first, then the backend, then the frontend.
> If PowerShell blocks the venv script, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

---

## Creating an admin

Registration always creates a normal user, so nobody can make themselves an admin.
Register in the app, promote the account, then log out and log in again:

```powershell
docker exec -it event_booking_db psql -U event_user -d event_booking -c "UPDATE users SET role='admin' WHERE email='YOUR_EMAIL';"
```

An **Admin** link then appears in the navbar.

---

## Running the tests

```powershell
# Backend (Docker database must be running; tests use a separate event_booking_test database)
cd backend
.\venv\Scripts\Activate.ps1
pytest -q

# Frontend
cd frontend
npm test
```

Saved results: [`test-report-backend.txt`](test-report-backend.txt) and [`test-report-frontend.txt`](test-report-frontend.txt).

What the backend tests cover:
- Models and database constraints (unique, check, foreign keys)
- Repositories, services and every endpoint (success, validation, 401, 403, 404, 409, 422)
- Boundaries: zero, negative and fractional quantities, over-capacity, exactly-at-start events
- **Concurrency:** 12 threads, each with its own session, race for limited seats and for the same cancellation
- Race handling for unique constraints, and CORS

What the frontend tests cover: API client, auth context, protected routes, forms and validation, dashboard states
(loading, error, empty, list), search, booking, My Bookings and admin flows.

---

## API overview

| Method | Path | Access |
|---|---|---|
| POST | `/api/auth/register` | public |
| POST | `/api/auth/login` | public |
| GET | `/api/users/me` | logged-in user |
| POST | `/api/events` | admin |
| GET | `/api/events` | logged-in user (upcoming only) |
| GET | `/api/events/search` | logged-in user |
| GET | `/api/events/{id}` | logged-in user |
| PUT | `/api/events/{id}` | admin |
| DELETE | `/api/events/{id}` | admin (409 if it has bookings) |
| POST | `/api/events/{id}/add-seats` | admin |
| POST | `/api/events/{id}/book` | logged-in user |
| GET | `/api/bookings/me` | logged-in user |
| POST | `/api/bookings/{id}/cancel` | booking owner |

Errors are returned as `{"detail": "..."}` with `401`, `403`, `404`, `409` or `422`.
Search parameters: `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price`.

---

## Business rules

| Rule | Behaviour |
|---|---|
| Unique event code | Duplicate on create or update returns `409` |
| Ticket count | Whole number, at least 1, at most seats left (and at most 10 per booking, my assumption) |
| Invalid booking | Rejected without changing inventory |
| Past events | Cannot be booked; an event starting exactly now counts as started |
| Booking record | User, event, tickets, unit price, total price, timestamp, status (`confirmed` / `cancelled`) |
| Cancellation | Owner only, before event start, once only |
| Seat restoration | Cancelling returns the tickets to available seats exactly once |
| Event deletion | Refused with `409` if the event has any booking |

---

## Key design decisions

- **No overselling.** Booking is one conditional statement:
  `UPDATE events SET available_seats = available_seats - n WHERE id = :id AND available_seats >= n RETURNING ...`.
  The check and the decrement are atomic in PostgreSQL. A `CHECK (available_seats >= 0)` constraint is a second safety net.
  I confirmed the concurrency tests **fail** against a deliberately naive read-then-write version (mutation check).
- **Atomic cancellation.** `UPDATE bookings SET status='cancelled' WHERE id=:id AND status='confirmed'`;
  seats are restored only after that succeeds, in the same transaction.
- **Price snapshot.** `unit_price_at_booking` and `total_price` are stored, so later price changes never alter a booking.
- **Transactions.** Services and repositories flush; the route commits. A rejected request commits nothing.
- **Roles come from the database,** not the JWT claim, so a demoted admin loses access immediately.
- **Database integrity.** Unique email and event code, non-negative seats and prices, valid status, foreign keys
  (an event with bookings cannot be deleted). Lost unique-constraint races are translated into `409`.
- **Security.** Argon2 hashing; the same error for a wrong password and an unknown email; CORS with exact origins;
  secrets only in `.env`; registration cannot choose a role.
- **Money and time.** `Numeric`/`Decimal` (returned as strings) and timezone-aware datetimes.
- **Dedicated test database.** The tests never touch development data.

---

## Development approach (TDD)

Built test-first (**RED -> GREEN -> REFACTOR**) with small commits. The git history shows each failing test
committed before its implementation, followed by refactor commits (shared fixtures, dependency injection).

**Exception, stated honestly:** the **My Bookings** and **Admin** pages in the frontend were written test-alongside
(tests and code in the same commit) because of time.

---

## Known limitations

- No event **edit** form in the admin UI (the `PUT /api/events/{id}` endpoint is implemented and fully tested).
- JWT is stored in `localStorage`; an HttpOnly cookie would be safer but needs backend changes.
- Tables are created with `create_all`; production should use Alembic migrations.
- Lists are not paginated.
- The 10-tickets-per-booking cap is my own assumption (the brief only requires "not more than available seats").
- Currency display is fixed to INR.
- No payment integration and no email notifications.

---

## My AI Usage

**Tools used:** Claude (Anthropic, chat) and Cursor.

**How Claude was used:** as a mentor and pair programmer. It proposed the architecture, drafted tests and
implementations one RED/GREEN step at a time, helped design the concurrency approach, and helped diagnose errors
(for example a UTF-16 `requirements.txt`, a psycopg driver mismatch, a lost `conftest.py` fixture set, and test files
missing router wrappers). Commits where Claude helped carry the trailer
`Co-authored-by: Claude <noreply@anthropic.com>`.

**How Cursor was used:** `<describe honestly what, if anything, you used Cursor's AI features for. If you used it only as an editor, say so.>`

**What I verified or changed myself:** I ran both test suites, inspected tables and constraints in `psql`,
ran the mutation checks on the concurrency tests, tried the full flow in the browser, fixed mismatches between
generated tests and components, and reviewed each file before committing.

**Reflection:** `<write this yourself, in your own words: what AI sped up, what it got wrong that you caught,
and what you learned about TDD and concurrency.>`

The complete, unedited AI conversations are in the [`prompts/`](prompts/) folder.

---

## Submission checklist

- [x] Public GitHub repository with incremental commits and AI co-author trailers
- [x] Backend (FastAPI + PostgreSQL) and React frontend with Tailwind CSS
- [x] Automated tests for backend and frontend, with test reports in the repo
- [x] Screenshots of the final application in `screenshots/`
- [x] README with setup instructions for backend and frontend
- [x] **My AI Usage** section
- [ ] Complete, unedited AI conversation history in `prompts/`
- [ ] Placeholders in this README filled in (repo URL, Cursor usage, Reflection)
- [ ] Optional: deployed application link