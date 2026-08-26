# FastAPI User Management API

An interview-ready REST API built using:

- Python
- FastAPI
- SQLModel
- SQLAlchemy
- SQLite
- Pydantic
- Pytest

The application demonstrates practical backend concepts without
introducing unnecessary production infrastructure.

---

## Features

- Create users
- Retrieve users
- Input validation
- Email validation
- Duplicate-email protection
- Database-level uniqueness
- Pagination
- Efficient database count query
- Deterministic ordering
- Background query logging
- Dependency injection
- FastAPI lifespan
- Unit tests
- Integration tests
- Mocking
- Isolated test database
- Health endpoint

---

# Architecture

Client
  |
  v
FastAPI
  |
  v
Pydantic / SQLModel Validation
  |
  v
Endpoint
  |
  v
Service Layer
  |
  v
SQLModel Session
  |
  v
SQLite

---

# POST /users Flow

Client
  |
  v
POST /users
  |
  v
UserCreate validation
  |
  v
FastAPI endpoint
  |
  v
Injected DB session
  |
  v
Check existing email
  |
  v
Create User
  |
  v
INSERT
  |
  v
COMMIT
  |
  v
REFRESH
  |
  v
UserRead
  |
  v
201 Created

---

# GET /users Flow

GET /users
   |
   v
Validate pagination
   |
   v
COUNT users
   |
   v
Fetch requested page
   |
   v
ORDER BY id
   |
   v
Calculate pagination metadata
   |
   v
Register BackgroundTask
   |
   v
Return response
   |
   v
Append query information to log

---

# Project Structure

fastapi-user-api/
|
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── dependencies.py
│   ├── services.py
│   ├── background.py
│   └── config.py
|
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_users.py
│   ├── test_pagination.py
│   └── test_background.py
|
├── logs/
│   └── .gitkeep
|
├── .env.example
├── .gitignore
├── requirements.txt
├── Dockerfile
└── README.md

---

# Setup

## 1. Create virtual environment

Windows:

python -m venv .venv
.venv\Scripts\activate

Linux/macOS:

python3 -m venv .venv
source .venv/bin/activate

---

## 2. Install dependencies

pip install -r requirements.txt

---

# Run Application

uvicorn app.main:app --reload

Application:

http://127.0.0.1:8000

Swagger:

http://127.0.0.1:8000/docs

ReDoc:

http://127.0.0.1:8000/redoc

---

# Health Check

GET /health

Response:

{
  "status": "ok"
}

---

# Create User

POST /users

Request:

{
  "name": "John Smith",
  "email": "john@example.com"
}

Response:

{
  "id": 1,
  "name": "John Smith",
  "email": "john@example.com",
  "created_at": "2026-08-25T17:00:00Z"
}

HTTP Status:

201 Created

---

# Duplicate User

Response:

{
  "detail": "A user with this email already exists"
}

HTTP Status:

409 Conflict

---

# Retrieve Users

GET /users

Default pagination:

skip=0
limit=10

Example:

GET /users?skip=10&limit=10

Response:

{
  "items": [],
  "total": 48,
  "skip": 10,
  "limit": 10,
  "page": 2,
  "pages": 5,
  "has_next": true,
  "has_previous": true
}

---

# Pagination Rules

skip >= 0

1 <= limit <= 100

Invalid:

GET /users?skip=-1

returns:

422

Invalid:

GET /users?limit=101

returns:

422

---

# Why Stable Ordering?

Offset pagination requires deterministic ordering.

The API uses:

ORDER BY users.id

Without an explicit ORDER BY, database row ordering is not guaranteed.

The same pagination request could otherwise produce inconsistent results.

---

# Why COUNT Instead of Loading All Users?

Bad approach:

SELECT * FROM users

then:

len(users)

This loads all rows into application memory.

Better:

SELECT COUNT(users.id)
FROM users

and separately:

SELECT *
FROM users
ORDER BY id
OFFSET ?
LIMIT ?

This lets the database perform the count and only transfers the requested
page to the application.

---

# Why Separate Request and Response Schemas?

The database model represents persistence.

The API schemas represent the HTTP contract.

UserCreate allows:

- name
- email

UserRead returns:

- id
- name
- email
- created_at

The client therefore cannot control server-generated fields such as
id and created_at.

---

# Why Dependency-Injected Sessions?

The application defines:

get_session()

FastAPI injects the database session into endpoints.

Benefits:

- automatic cleanup
- separation of concerns
- easier testing
- dependency overriding
- no uncontrolled global Session object

---

# Why Check Duplicate Email Twice?

The application first checks whether the email exists.

This provides a friendly error.

However, two concurrent requests could both pass that check.

Therefore the database also enforces:

UNIQUE(email)

The database constraint is the final protection against race conditions.

IntegrityError is converted into:

409 Conflict

---

# Why BackgroundTasks?

The logging operation is small and local to the API process.

FastAPI BackgroundTasks is therefore sufficient.

For durable, distributed or business-critical jobs, a production
system could instead use:

Celery
+
Redis or RabbitMQ

---

# Why SQLite?

SQLite makes the interview exercise extremely easy to run.

It requires no external database server.

Production applications would commonly use PostgreSQL instead.

---

# Why create_all()?

SQLModel.metadata.create_all()

is adequate for a coding exercise.

Production database schema evolution should use migrations,
typically Alembic.

---

# Why Sync SQLModel?

The application uses SQLite and has a very small workload.

Async database code would introduce additional complexity without
providing meaningful benefit for this exercise.

Async database access should be chosen based on workload and
architecture, not simply because FastAPI supports async endpoints.

---

# Testing

Run:

pytest -v

---

# Coverage

pytest --cov=app --cov-report=term-missing

Target:

80%+

Meaningful tests are more important than artificially reaching 100%.

---

# Test Isolation

Tests do not use:

users.db

Instead an in-memory SQLite engine is created with StaticPool.

The FastAPI database dependency is overridden during tests.

This gives each test a predictable isolated database environment.

---

# Background Logging

GET /users registers a background logging task.

The logger writes JSON lines to:

logs/query.log

Example:

{
  "timestamp": "2026-08-25T17:10:00Z",
  "endpoint": "/users",
  "skip": 10,
  "limit": 20
}

Entries are appended rather than overwriting the file.

---

# Production Improvements

This is intentionally a focused interview exercise.

Possible production improvements include:

- PostgreSQL
- Alembic migrations
- JWT / OAuth2
- Docker deployment
- CI/CD
- Redis
- Celery
- API versioning
- rate limiting
- structured JSON logging
- OpenTelemetry
- Prometheus
- centralized monitoring
- secrets management
- connection-pool tuning
- cursor pagination