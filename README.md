# FastAPI + SQLModel User Management API

A simple interview-ready REST API built using **FastAPI, SQLModel, and SQLite**.

The project supports:

- Creating users
- Retrieving users with pagination
- Request validation
- Duplicate-email handling
- SQLite persistence using SQLModel
- Background query logging
- Unit and integration testing using pytest
- Mocking
- Docker support

---

## Tech Stack

- Python 3.11+
- FastAPI
- SQLModel
- SQLAlchemy
- SQLite
- Pydantic
- Uvicorn
- Pytest
- FastAPI TestClient
- Docker

---

## Project Structure

```text
Assigment_fast_API/
│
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
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_users.py
│   ├── test_pagination.py
│   └── test_background.py
│
├── logs/
│   └── .gitkeep
│
├── .env.example
├── .gitignore
├── requirements.txt
├── Dockerfile
└── README.md
```

---

# Assignment Requirements Covered

| Requirement | Implementation |
|---|---|
| User model | SQLModel `User` |
| Fields | `id`, `name`, `email`, `created_at` |
| Database | SQLite |
| ORM | SQLModel / SQLAlchemy |
| Schema creation | FastAPI lifespan + `create_all()` |
| Create user | `POST /users` |
| Retrieve users | `GET /users` |
| Pagination | `skip` and `limit` |
| Limit validation | `1 <= limit <= 100` |
| Pagination metadata | total, page, pages, next/previous |
| Email validation | Pydantic `EmailStr` |
| Duplicate email handling | Application check + DB unique constraint |
| Background task | FastAPI `BackgroundTasks` |
| Simulated delay | `time.sleep(2)` |
| Query logging | `logs/query.log` |
| Testing | pytest |
| Unit tests | Pagination/background logic |
| Integration tests | FastAPI TestClient + SQLite |
| Mocking | `unittest.mock.patch` |
| Test isolation | In-memory SQLite + StaticPool |
| Docker | Dockerfile |

---

# Prerequisites

Install:

- Python 3.11+
- pip
- Git
- Docker Desktop (optional)

Check versions:

```bash
python --version
pip --version
git --version
docker --version
```

---

# Clone Repository

```bash
git clone https://github.com/shubham-manekar-dev/Assigment_fast_API.git
cd Assigment_fast_API
```

---

# Local Setup

## Windows

Create virtual environment:

```powershell
python -m venv .venv
```

Activate:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

---

## Linux / macOS

Create virtual environment:

```bash
python3 -m venv .venv
```

Activate:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# Configuration

The application supports these environment variables:

```text
DATABASE_URL=sqlite:///./users.db
QUERY_LOG_FILE=logs/query.log
```

They are documented in:

```text
.env.example
```

These variables are optional because the application already provides default values.

The current project uses `os.getenv()` and does not automatically load a `.env` file.

---

# Run Application

From the project root:

```bash
python -m uvicorn app.main:app --reload
```

Application:

```text
http://127.0.0.1:8000
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

ReDoc:

```text
http://127.0.0.1:8000/redoc
```

---

# Health Check

Endpoint:

```http
GET /health
```

Expected response:

```json
{
  "status": "ok"
}
```

Expected status:

```text
200 OK
```

---

# Create User

Endpoint:

```http
POST /users
```

Request:

```json
{
  "name": "John Smith",
  "email": "john@example.com"
}
```

Example response:

```json
{
  "id": 1,
  "name": "John Smith",
  "email": "john@example.com",
  "created_at": "2026-08-26T10:30:00Z"
}
```

Expected status:

```text
201 Created
```

---

# Duplicate Email

Sending the same email again returns:

```json
{
  "detail": "A user with this email already exists"
}
```

Expected status:

```text
409 Conflict
```

The project performs:

1. Application-level duplicate check.
2. Database-level UNIQUE constraint.

The database constraint protects against concurrent duplicate inserts.

---

# Invalid Request

Invalid email:

```json
{
  "name": "John",
  "email": "invalid-email"
}
```

Expected:

```text
422 Unprocessable Entity
```

Empty or whitespace-only names also return `422`.

---

# Retrieve Users

Endpoint:

```http
GET /users
```

Default values:

```text
skip = 0
limit = 10
```

Example:

```text
GET /users?skip=0&limit=10
```

Example response:

```json
{
  "items": [
    {
      "id": 1,
      "name": "John Smith",
      "email": "john@example.com",
      "created_at": "2026-08-26T10:30:00Z"
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 10,
  "page": 1,
  "pages": 1,
  "has_next": false,
  "has_previous": false
}
```

---

# Pagination

Rules:

```text
skip >= 0

1 <= limit <= 100
```

Examples:

```text
GET /users?skip=10&limit=10
```

Invalid examples:

```text
GET /users?skip=-1
GET /users?limit=0
GET /users?limit=101
```

These return:

```text
422 Unprocessable Entity
```

Pagination metadata includes:

```text
total
skip
limit
page
pages
has_next
has_previous
```

The API calculates:

```text
page = (skip // limit) + 1
```

and:

```text
pages = ceil(total / limit)
```

---

# Database Query Strategy

The GET endpoint performs two database queries.

Count query:

```sql
SELECT COUNT(*)
FROM users;
```

Page query:

```sql
SELECT *
FROM users
ORDER BY id
LIMIT ?
OFFSET ?;
```

This avoids loading all users into application memory.

The explicit:

```text
ORDER BY id
```

provides deterministic pagination.

---

# Background Processing

Each successful:

```http
GET /users
```

registers a FastAPI background task.

Flow:

```text
GET /users
    ↓
Retrieve users
    ↓
Calculate pagination
    ↓
Register BackgroundTask
    ↓
Return API response
    ↓
Background logger runs
    ↓
time.sleep(2)
    ↓
Append query information
```

Log file:

```text
logs/query.log
```

Example:

```json
{"timestamp":"2026-08-26T10:30:00Z","endpoint":"/users","skip":0,"limit":10}
```

Each GET request appends a new log entry.

---

# Why FastAPI BackgroundTasks?

The assignment only requires a small local background operation.

`BackgroundTasks` is sufficient because the work is:

- Small
- Local
- Non-critical
- Simple file logging

Celery is not required for this exercise.

For long-running, distributed, retryable, or durable production jobs, Celery with Redis or RabbitMQ could be considered.

---

# Testing

The project uses:

```text
pytest
```

Run all tests:

```bash
pytest -v
```

---

## User/API Tests

```bash
pytest tests/test_users.py -v
```

Covers:

- User creation
- Generated ID
- Timestamp
- Invalid email
- Missing/empty name
- Duplicate email
- GET users
- Default pagination
- Health endpoint

---

## Pagination Tests

```bash
pytest tests/test_pagination.py -v
```

Covers:

- Custom pagination
- Second page
- Ordering
- Invalid skip
- Invalid limit
- Pagination calculations
- Empty result pagination

---

## Background Tests

```bash
pytest tests/test_background.py -v
```

Covers:

- Query-log file creation
- Append behavior
- Query parameters
- Mocked sleep
- Background-task endpoint integration

---

# Unit Tests

Unit tests check individual functions directly.

Example:

```python
calculate_pagination(
    total=25,
    skip=10,
    limit=10,
)
```

This tests only pagination logic without HTTP or database interaction.

---

# Integration Tests

Integration tests use:

```python
TestClient(app)
```

and exercise:

```text
HTTP Request
    ↓
FastAPI
    ↓
Validation
    ↓
Dependency Injection
    ↓
Service Layer
    ↓
SQLModel
    ↓
SQLite Test Database
```

Examples:

- `POST /users`
- `GET /users`
- duplicate email
- pagination validation

---

# Mocking

The project uses:

```python
from unittest.mock import patch
```

Example:

```python
patch("app.background.time.sleep")
```

This prevents tests from waiting for the real 2-second delay.

The background integration test also mocks:

```python
patch("app.main.log_query")
```

to verify that the GET endpoint registers the correct task parameters.

---

# Test Database Isolation

Tests do not use:

```text
users.db
```

Tests use:

```text
sqlite://
```

with:

```text
StaticPool
```

and override FastAPI's database dependency.

This keeps tests isolated from application data.

---

# Test Coverage

Run:

```bash
pytest --cov=app --cov-report=term-missing
```

Optional HTML report:

```bash
pytest --cov=app --cov-report=html
```

Open:

```text
htmlcov/index.html
```

---

# Docker

Build Docker image:

```bash
docker build -t fastapi-user-api .
```

Check image:

```bash
docker images
```

Run container:

```bash
docker run -d --name fastapi-user-container -p 8000:8000 fastapi-user-api
```

Open Swagger:

```text
http://127.0.0.1:8000/docs
```

Check running container:

```bash
docker ps
```

View logs:

```bash
docker logs -f fastapi-user-container
```

Stop:

```bash
docker stop fastapi-user-container
```

Remove:

```bash
docker rm -f fastapi-user-container
```

After code changes, rebuild:

```bash
docker rm -f fastapi-user-container
docker build -t fastapi-user-api .
docker run -d --name fastapi-user-container -p 8000:8000 fastapi-user-api
```

---

# Complete Verification Steps

Before submitting the assignment:

```bash
python -m uvicorn app.main:app --reload
```

Verify:

```text
GET /health             → 200
POST /users             → 201
Duplicate POST          → 409
Invalid email           → 422
GET /users              → 200
skip=-1                 → 422
limit=0                 → 422
limit=101               → 422
```

Check:

```text
logs/query.log
```

Then run:

```bash
pytest -v
```

Then:

```bash
pytest --cov=app --cov-report=term-missing
```

Finally verify Docker:

```bash
docker build -t fastapi-user-api .
docker run -d --name fastapi-user-container -p 8000:8000 fastapi-user-api
```

---

# Git Push Steps

Check changes:

```bash
git status
```

Review:

```bash
git diff
```

Stage:

```bash
git add .
```

Commit:

```bash
git commit -m "Update FastAPI assignment documentation"
```

Push:

```bash
git push origin main
```

---

# Design Decisions

### Why FastAPI?

FastAPI provides validation, dependency injection, automatic Swagger documentation, and clean REST API development.

### Why SQLModel?

SQLModel combines Pydantic-style models with SQLAlchemy ORM functionality.

### Why SQLite?

SQLite requires no separate database server and is ideal for a small coding exercise.

### Why Separate Schemas?

`UserCreate` controls client input, while `UserRead` controls API output.

Clients cannot set server-managed fields such as:

```text
id
created_at
```

### Why Dependency Injection?

`Depends(get_session)` keeps database-session creation separate from route logic and makes testing easier.

### Why Database-Level Unique Email?

Application checks alone are vulnerable to race conditions. The UNIQUE database constraint provides the final data-integrity guarantee.

### Why BackgroundTasks?

The logging task is small and non-critical. Celery would add unnecessary infrastructure for this exercise.

---

# Production Improvements

For a larger production application, possible improvements include:

- PostgreSQL
- Alembic migrations
- Authentication / authorization
- API versioning
- Rate limiting
- Structured logging
- Monitoring
- OpenTelemetry
- Redis caching
- Celery for durable background jobs
- CI/CD
- Cloud deployment
- Cursor-based pagination

These are intentionally not included because they are outside the assignment requirements.

---

# Summary

This project covers the complete assignment flow:

```text
Client
   ↓
FastAPI
   ↓
Pydantic Validation
   ↓
Dependency Injection
   ↓
Service Layer
   ↓
SQLModel
   ↓
SQLite
```

GET requests additionally use:

```text
FastAPI BackgroundTasks
   ↓
Query Logger
   ↓
logs/query.log
```

Testing covers:

```text
pytest
├── Unit Tests
├── Integration Tests
├── Mocking
├── TestClient
└── In-Memory SQLite
```

The project is intentionally kept simple, clean, testable, and easy to explain during an interview.