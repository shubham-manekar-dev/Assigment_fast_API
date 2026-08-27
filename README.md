# FastAPI + SQLModel User Management API

A simple, clean, interview-ready REST API built using **FastAPI, SQLModel, and SQLite**.

The project supports:

- Creating users
- Retrieving users with pagination
- API versioning using `/api/v1`
- Request validation
- Duplicate-email handling
- Centralized application error handling
- SQLite persistence using SQLModel
- Background query logging
- Unit testing using pytest
- Integration testing using pytest
- Mocking
- Dependency injection
- Docker support

---

# Tech Stack

- Python 3.11+
- FastAPI
- SQLModel
- SQLAlchemy
- SQLite
- Pydantic
- Uvicorn
- Pytest
- FastAPI TestClient
- HTTPX
- Docker

---

# Project Structure

```text
Assigment_fast_API/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── background.py
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── models.py
│   ├── schemas.py
│   └── services.py
│
├── tests/
│   ├── conftest.py
│   │
│   ├── unit/
│   │   ├── test_background.py
│   │   └── test_pagination.py
│   │
│   └── integration/
│       └── test_api.py
│
├── .env.example
├── .gitignore
├── requirements.txt
├── Dockerfile
└── README.md
```

The `logs/` directory is not required in the repository.

It is created automatically when the background logger writes the first log entry.

---

# Assignment Requirements Covered

| Requirement | Implementation |
|---|---|
| User model | SQLModel `User` |
| Fields | `id`, `name`, `email`, `created_at` |
| Database | SQLite |
| ORM | SQLModel / SQLAlchemy |
| Schema creation | FastAPI lifespan + `create_all()` |
| API versioning | `/api/v1` |
| Create user | `POST /api/v1/users` |
| Retrieve users | `GET /api/v1/users` |
| Health check | `GET /health` |
| Pagination | `skip` and `limit` |
| Limit validation | `1 <= limit <= 100` |
| Skip validation | `skip >= 0` |
| Pagination metadata | total, page, pages, next/previous |
| Email validation | Pydantic `EmailStr` |
| Name validation | Pydantic + whitespace stripping |
| Duplicate email handling | Database UNIQUE constraint |
| Database rollback | SQLAlchemy `IntegrityError` handling |
| Error handling | FastAPI exception handler |
| Duplicate status | `409 Conflict` |
| Validation status | `422 Unprocessable Entity` |
| Background task | FastAPI `BackgroundTasks` |
| Simulated delay | `time.sleep(2)` |
| Query logging | `logs/query.log` |
| Testing | pytest |
| Unit tests | Pagination and background logic |
| Integration tests | FastAPI TestClient + SQLite |
| Mocking | `unittest.mock.patch` |
| Test isolation | In-memory SQLite + StaticPool |
| Dependency injection | `Depends(get_session)` |
| Docker | Dockerfile |

---

# Prerequisites

Install:

- Python 3.11+
- pip
- Git
- Docker Desktop — optional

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

# Dependencies

The project intentionally uses a small dependency set:

```text
fastapi
uvicorn[standard]
sqlmodel>=0.0.31
email-validator
pytest
httpx
pytest-cov
```

Unnecessary dependencies are intentionally avoided.

The project does not require:

```text
python-dotenv
httpx2
Celery
Redis
Alembic
```

for the current assignment requirements.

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

Example:

```env
DATABASE_URL=sqlite:///./users.db
QUERY_LOG_FILE=logs/query.log
```

Both variables are optional because the application provides default values.

The application currently uses:

```python
os.getenv()
```

It does not automatically load a `.env` file.

Environment variables can therefore be supplied by the shell, Docker, deployment environment, or operating system.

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

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

ReDoc:

```text
http://127.0.0.1:8000/redoc
```

OpenAPI schema:

```text
http://127.0.0.1:8000/openapi.json
```

---

# API Versioning

Business APIs are versioned using:

```text
/api/v1
```

Current user endpoints:

```text
POST /api/v1/users
GET  /api/v1/users
```

The health endpoint remains unversioned:

```text
GET /health
```

This keeps operational infrastructure endpoints separate from the versioned business API contract.

The FastAPI application also contains:

```python
version="1.0.0"
```

This represents application/OpenAPI metadata.

The URL prefix:

```text
/api/v1
```

represents actual REST API path versioning.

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
POST /api/v1/users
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
  "created_at": "2026-08-27T10:30:00Z"
}
```

Expected status:

```text
201 Created
```

The `id` and `created_at` values are generated by the server.

Clients cannot directly set them through `UserCreate`.

---

# User Input Validation

Input validation is handled using Pydantic/FastAPI.

## Name

Rules:

```text
minimum length = 1
maximum length = 100
```

Leading and trailing whitespace is removed before validation.

Therefore this input:

```json
{
  "name": "     ",
  "email": "john@example.com"
}
```

returns:

```text
422 Unprocessable Entity
```

---

## Email

Email validation uses:

```python
EmailStr
```

Invalid request:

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

FastAPI and Pydantic perform this validation automatically.

No manual email-validation code is required.

---

# Duplicate Email Handling

The database contains a UNIQUE constraint on:

```text
email
```

When a duplicate email is inserted, the flow is:

```text
POST /api/v1/users
        ↓
create_user()
        ↓
session.add()
        ↓
session.commit()
        ↓
Database UNIQUE constraint violation
        ↓
IntegrityError
        ↓
session.rollback()
        ↓
DuplicateEmailError
        ↓
FastAPI exception handler
        ↓
409 Conflict
```

Sending the same email twice returns:

```json
{
  "detail": "A user with this email already exists"
}
```

Expected status:

```text
409 Conflict
```

The database UNIQUE constraint is the final source of truth.

This also protects against concurrent requests attempting to insert the same email.

---

# Centralized Error Handling

The service layer raises:

```python
DuplicateEmailError
```

The service does not know about HTTP status codes.

FastAPI converts this application/domain error into an HTTP response using:

```python
@app.exception_handler(DuplicateEmailError)
```

Conceptually:

```text
Service Layer
    ↓
DuplicateEmailError
    ↓
FastAPI Exception Handler
    ↓
409 Conflict
```

This keeps responsibilities separated:

```text
Service Layer
    → business/database behavior

FastAPI Layer
    → HTTP behavior
```

FastAPI's native handlers are used for standard framework errors such as:

```text
422 → request validation error
404 → route not found
405 → method not allowed
```

Unnecessary custom handlers are not added.

---

# Retrieve Users

Endpoint:

```http
GET /api/v1/users
```

Default values:

```text
skip = 0
limit = 10
```

Example:

```text
GET /api/v1/users?skip=0&limit=10
```

Example response:

```json
{
  "items": [
    {
      "id": 1,
      "name": "John Smith",
      "email": "john@example.com",
      "created_at": "2026-08-27T10:30:00Z"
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

Expected status:

```text
200 OK
```

---

# Empty User Result

When no users exist:

```http
GET /api/v1/users
```

Expected:

```json
{
  "items": [],
  "total": 0,
  "skip": 0,
  "limit": 10,
  "page": 1,
  "pages": 0,
  "has_next": false,
  "has_previous": false
}
```

---

# Pagination

Pagination uses offset-based parameters:

```text
skip
limit
```

Rules:

```text
skip >= 0

1 <= limit <= 100
```

Example:

```text
GET /api/v1/users?skip=10&limit=10
```

Invalid examples:

```text
GET /api/v1/users?skip=-1

GET /api/v1/users?limit=0

GET /api/v1/users?limit=101
```

These return:

```text
422 Unprocessable Entity
```

because validation is handled directly by FastAPI:

```python
skip: int = Query(
    default=0,
    ge=0,
)

limit: int = Query(
    default=10,
    ge=1,
    le=100,
)
```

---

# Pagination Metadata

The response includes:

```text
total
skip
limit
page
pages
has_next
has_previous
```

Current page:

```text
page = (skip // limit) + 1
```

Total pages:

```text
pages = ceil(total / limit)
```

Next page exists when:

```text
skip + limit < total
```

Previous page exists when:

```text
skip > 0
```

for a non-empty result set.

---

# Database Query Strategy

The GET endpoint performs two database queries.

## Query 1 — Total Count

Conceptually:

```sql
SELECT COUNT(*)
FROM users;
```

This provides the total number of users required for pagination metadata.

---

## Query 2 — Requested Page

Conceptually:

```sql
SELECT *
FROM users
ORDER BY id
LIMIT ?
OFFSET ?;
```

The API does not load every user into application memory.

Only the requested page is retrieved.

---

# Why `ORDER BY id`?

Pagination must have deterministic ordering.

The query explicitly uses:

```text
ORDER BY id
```

Without explicit ordering, database row order is not guaranteed.

That could produce inconsistent pagination results.

---

# Database Session Management

The application uses FastAPI dependency injection:

```python
Depends(get_session)
```

The session dependency conceptually works as:

```text
HTTP Request
    ↓
get_session()
    ↓
Open SQLModel Session
    ↓
Route / Service uses session
    ↓
Request finishes
    ↓
Session closes
```

The same dependency can be overridden during testing.

This allows integration tests to use an isolated SQLite database instead of the development database.

---

# Database Schema Creation

The application uses FastAPI lifespan startup handling.

Startup flow:

```text
FastAPI starts
    ↓
lifespan()
    ↓
create_db_and_tables()
    ↓
SQLModel.metadata.create_all(engine)
    ↓
Database ready
```

For this small coding exercise, `create_all()` is sufficient.

A production application with evolving schemas would typically use migrations such as Alembic.

---

# Background Processing

Every successful:

```http
GET /api/v1/users
```

registers a FastAPI background task.

Flow:

```text
GET /api/v1/users
        ↓
Validate query parameters
        ↓
Retrieve users
        ↓
Calculate pagination
        ↓
Register BackgroundTask
        ↓
Return API response
        ↓
Background logger executes
        ↓
time.sleep(2)
        ↓
Create logs directory if necessary
        ↓
Append query information
```

Log file:

```text
logs/query.log
```

Example entry:

```json
{"timestamp":"2026-08-27T10:30:00Z","endpoint":"/api/v1/users","skip":0,"limit":10}
```

The route path is obtained from the actual request:

```python
request.url.path
```

rather than maintaining another hard-coded endpoint string.

This prevents the logged route from becoming stale if the API path changes.

---

# Why FastAPI BackgroundTasks?

The assignment requires a small background operation.

`BackgroundTasks` is appropriate because the work is:

- Small
- Local
- Non-critical
- Simple
- Not distributed
- Not required to survive a process crash

Celery would add unnecessary infrastructure for this assignment.

For production workloads requiring:

- durable execution
- distributed workers
- retries
- scheduling
- long-running jobs

a task queue such as Celery with Redis or RabbitMQ could be considered.

---

# Testing Strategy

The project separates tests by responsibility:

```text
tests/
├── unit/
└── integration/
```

This makes the purpose of each test clear.

---

# Unit Tests

Unit tests test individual functions directly.

They do not require the FastAPI HTTP layer or application database.

Current unit-test files:

```text
tests/unit/test_pagination.py
tests/unit/test_background.py
```

Run:

```bash
pytest tests/unit -v
```

---

## Pagination Unit Tests

File:

```text
tests/unit/test_pagination.py
```

Run:

```bash
pytest tests/unit/test_pagination.py -v
```

Tests include:

- Normal pagination calculation
- Empty-result pagination calculation

Example direct call:

```python
calculate_pagination(
    total=25,
    skip=10,
    limit=10,
)
```

Conceptually:

```text
Input values
    ↓
calculate_pagination()
    ↓
Pagination dictionary
```

No HTTP request is required.

No database is required.

---

## Background Unit Tests

File:

```text
tests/unit/test_background.py
```

Run:

```bash
pytest tests/unit/test_background.py -v
```

Tests include:

- Log file creation
- Log append behavior
- Endpoint value
- Skip value
- Limit value
- Timestamp presence
- Simulated sleep behavior

The two-second delay is mocked:

```python
patch("app.background.time.sleep")
```

This ensures unit tests do not intentionally wait two seconds.

The real file-writing logic is still exercised using pytest's:

```python
tmp_path
```

fixture.

---

# Integration Tests

Integration tests exercise multiple application components together.

File:

```text
tests/integration/test_api.py
```

Run:

```bash
pytest tests/integration -v
```

or:

```bash
pytest tests/integration/test_api.py -v
```

Integration flow:

```text
HTTP Request
    ↓
FastAPI
    ↓
Routing
    ↓
Pydantic Validation
    ↓
Dependency Injection
    ↓
Service Layer
    ↓
SQLModel
    ↓
SQLite Test Database
    ↓
HTTP Response
```

Integration tests cover:

- Health endpoint
- API versioning
- User creation
- Generated user ID
- Generated timestamp
- Invalid email
- Missing name
- Empty name
- Whitespace-only name
- Duplicate email
- GET users
- Empty results
- Default pagination
- Custom pagination
- Second page
- Deterministic ordering
- Negative skip validation
- Zero limit validation
- Limit above 100
- Background-task registration

---

# API Versioning Test

The versioned endpoint:

```text
GET /api/v1/users
```

returns a valid API response.

The old unversioned endpoint:

```text
GET /users
```

returns:

```text
404 Not Found
```

This verifies that API versioning is actually applied to the route path.

---

# Mocking Strategy

Mocking is intentionally limited.

The project uses:

```python
from unittest.mock import patch
```

and:

```python
MagicMock
```

where they provide real value.

---

## Unit Test Mock

Background unit tests mock only:

```python
time.sleep(2)
```

because waiting two seconds provides no testing value.

The file-writing logic is still tested.

---

## Integration Test Mock

Integration tests mock:

```python
app.main.log_query
```

This prevents each successful GET integration test from:

- waiting two seconds
- writing to the real application log file

The integration test verifies that FastAPI schedules the task using the expected parameters.

Conceptually:

```text
GET /api/v1/users
        ↓
BackgroundTasks.add_task()
        ↓
mock log_query()
        ↓
Assert expected call
```

This provides a clear unit/integration boundary.

---

# Test Database Isolation

Tests do not use the development database:

```text
users.db
```

Tests use an isolated in-memory SQLite database:

```text
sqlite://
```

with:

```text
StaticPool
```

FastAPI's production database dependency is overridden during integration tests.

Conceptually:

```text
Application
    ↓
Depends(get_session)
    ↓
Test override
    ↓
In-memory SQLite
```

This prevents test data from modifying local development data.

---

# Run All Tests

From the project root:

```bash
pytest -v
```

With the provided final test structure, the expected result when everything passes is:

```text
24 passed
```

---

# Run Unit Tests Only

```bash
pytest tests/unit -v
```

Expected:

```text
4 passed
```

---

# Run Integration Tests Only

```bash
pytest tests/integration -v
```

Expected:

```text
20 passed
```

---

# Test Coverage

Run:

```bash
pytest --cov=app --cov-report=term-missing
```

Optional HTML coverage report:

```bash
pytest --cov=app --cov-report=html
```

Open:

```text
htmlcov/index.html
```

Coverage helps identify application code that is not exercised by the tests.

Coverage percentage itself is not the only goal.

Meaningful tests are more important than creating unnecessary tests only to increase a percentage.

---

# Manual API Verification

Start application:

```bash
python -m uvicorn app.main:app --reload
```

Then verify the following.

---

## Health

```text
GET /health
```

Expected:

```text
200 OK
```

---

## Create User

```text
POST /api/v1/users
```

Expected:

```text
201 Created
```

---

## Duplicate User

Send the same email twice.

Expected:

```text
409 Conflict
```

---

## Invalid Email

Expected:

```text
422 Unprocessable Entity
```

---

## Get Users

```text
GET /api/v1/users
```

Expected:

```text
200 OK
```

---

## Negative Skip

```text
GET /api/v1/users?skip=-1
```

Expected:

```text
422 Unprocessable Entity
```

---

## Invalid Limit

```text
GET /api/v1/users?limit=0
```

Expected:

```text
422 Unprocessable Entity
```

---

## Limit Above Maximum

```text
GET /api/v1/users?limit=101
```

Expected:

```text
422 Unprocessable Entity
```

---

## Old API Path

```text
GET /users
```

Expected:

```text
404 Not Found
```

---

# Complete Verification Checklist

Run application:

```bash
python -m uvicorn app.main:app --reload
```

Verify:

```text
GET  /health                         → 200
POST /api/v1/users                   → 201
Duplicate POST /api/v1/users         → 409
Invalid email                        → 422
GET  /api/v1/users                   → 200
GET  /api/v1/users?skip=-1           → 422
GET  /api/v1/users?limit=0           → 422
GET  /api/v1/users?limit=101         → 422
GET  /users                          → 404
```

Check background log:

```text
logs/query.log
```

Run unit tests:

```bash
pytest tests/unit -v
```

Run integration tests:

```bash
pytest tests/integration -v
```

Run complete test suite:

```bash
pytest -v
```

Run coverage:

```bash
pytest --cov=app --cov-report=term-missing
```

Finally verify Docker.

---

# Docker

## Build Docker Image

```bash
docker build -t fastapi-user-api .
```

Check image:

```bash
docker images
```

---

# Run Docker Container

```bash
docker run -d --name fastapi-user-container -p 8000:8000 fastapi-user-api
```

Check:

```bash
docker ps
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

Health:

```text
http://127.0.0.1:8000/health
```

---

# View Docker Logs

```bash
docker logs -f fastapi-user-container
```

---

# Stop Container

```bash
docker stop fastapi-user-container
```

---

# Remove Container

```bash
docker rm -f fastapi-user-container
```

---

# Rebuild After Code Changes

```bash
docker rm -f fastapi-user-container
docker build -t fastapi-user-api .
docker run -d --name fastapi-user-container -p 8000:8000 fastapi-user-api
```

---

# Git Push Steps

Check modified files:

```bash
git status
```

Review changes:

```bash
git diff
```

Stage:

```bash
git add .
```

Commit:

```bash
git commit -m "Add API versioning error handling and test separation"
```

Push:

```bash
git push origin main
```

---

# Design Decisions

## Why FastAPI?

FastAPI provides:

- Request validation
- Response models
- Dependency injection
- Background tasks
- Exception handling
- Automatic Swagger/OpenAPI documentation

This reduces custom boilerplate.

---

## Why SQLModel?

SQLModel combines:

```text
Pydantic-style models
+
SQLAlchemy ORM capabilities
```

It is appropriate for a small FastAPI coding exercise.

---

## Why SQLite?

SQLite:

- Requires no separate database server
- Is simple to run locally
- Works well for a coding assignment
- Integrates directly with SQLModel

For higher-scale production systems, PostgreSQL would normally be considered.

---

## Why Separate Schemas?

The application separates database models from API input/output models.

```text
User
    → database model

UserCreate
    → API input model

UserRead
    → API output model
```

This prevents clients from setting server-managed values such as:

```text
id
created_at
```

---

## Why Dependency Injection?

FastAPI:

```python
Depends(get_session)
```

keeps database-session creation outside endpoint business logic.

It also makes testing easier because the dependency can be overridden.

---

## Why Database-Level Unique Email?

The database contains:

```text
UNIQUE(email)
```

This is important because application-level pre-checks alone cannot fully prevent concurrent duplicates.

The database is therefore the final data-integrity boundary.

---

## Why Catch IntegrityError?

A duplicate insertion causes SQLAlchemy to raise:

```python
IntegrityError
```

The application:

1. Rolls back the transaction.
2. Raises `DuplicateEmailError`.
3. Converts it to `409 Conflict` at the FastAPI boundary.

This keeps transaction handling and HTTP handling separate.

---

## Why Centralized Error Handling?

Without centralized handling, each endpoint might contain:

```text
try
except
raise HTTPException
```

for the same application error.

Instead:

```text
Service
    ↓
DuplicateEmailError
    ↓
Single FastAPI exception handler
    ↓
409
```

This avoids duplicate HTTP error-handling logic.

---

## Why API Versioning?

The user API is exposed through:

```text
/api/v1
```

This creates a stable API contract.

A future incompatible API could theoretically be introduced as:

```text
/api/v2
```

without immediately changing `/api/v1`.

For the current assignment, only `v1` is implemented.

---

## Why Keep Health Unversioned?

Health is an operational endpoint:

```text
/health
```

It represents application availability rather than a business-resource contract.

Therefore it does not need to be placed under:

```text
/api/v1
```

---

## Why BackgroundTasks?

The logging operation is:

- Small
- Local
- Non-critical
- Simple

FastAPI `BackgroundTasks` is enough.

Adding Celery, Redis, RabbitMQ, or distributed-worker infrastructure would over-engineer the assignment.

---

## Why Separate Unit and Integration Tests?

Unit tests answer:

```text
Does this individual function work?
```

Integration tests answer:

```text
Do multiple application components work together?
```

Separating them makes the test strategy clear:

```text
tests/
├── unit/
└── integration/
```

It also makes it easy to run one group independently.

---

# Architecture

High-level request flow:

```text
Client
    ↓
FastAPI
    ↓
/api/v1 Router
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
GET /api/v1/users
    ↓
Database Query
    ↓
Pagination Calculation
    ↓
BackgroundTasks
    ↓
Query Logger
    ↓
logs/query.log
```

Duplicate-email error flow:

```text
POST /api/v1/users
    ↓
Service Layer
    ↓
Database INSERT
    ↓
UNIQUE Constraint
    ↓
IntegrityError
    ↓
Rollback
    ↓
DuplicateEmailError
    ↓
FastAPI Exception Handler
    ↓
409 Conflict
```

---

# HLD — High-Level Design

```text
                      ┌─────────────────────┐
                      │       Client        │
                      └─────────┬───────────┘
                                │
                                ▼
                      ┌─────────────────────┐
                      │       FastAPI       │
                      │     /api/v1         │
                      └─────────┬───────────┘
                                │
                                ▼
                      ┌─────────────────────┐
                      │ Pydantic Validation │
                      └─────────┬───────────┘
                                │
                                ▼
                      ┌─────────────────────┐
                      │ Dependency Injection│
                      │    get_session()    │
                      └─────────┬───────────┘
                                │
                                ▼
                      ┌─────────────────────┐
                      │    Service Layer    │
                      └─────────┬───────────┘
                                │
                                ▼
                      ┌─────────────────────┐
                      │      SQLModel       │
                      └─────────┬───────────┘
                                │
                                ▼
                      ┌─────────────────────┐
                      │       SQLite        │
                      └─────────────────────┘
```

---

# LLD — Low-Level Design

Main modules:

```text
main.py
    → FastAPI application
    → routing
    → API versioning
    → exception handling
    → background task registration

schemas.py
    → request validation
    → response schemas

models.py
    → User database table

database.py
    → SQLModel engine
    → schema creation

dependencies.py
    → database session dependency

services.py
    → create user
    → retrieve users
    → pagination calculation
    → transaction handling

background.py
    → delayed query logging

config.py
    → environment configuration
```

Each file has a small and specific responsibility.

---

# What Is Intentionally Not Included

The project deliberately avoids unnecessary architecture such as:

```text
Repository classes
Controller classes
Abstract interfaces
Factories
Generic CRUD frameworks
Redis caching
Celery
RabbitMQ
Kafka
Authentication
Authorization
Alembic migrations
Async SQLAlchemy
Complex configuration frameworks
```

These would add complexity without being required by the current assignment.

The project follows a simple principle:

```text
Prefer the smallest correct solution.
```

---

# Production Improvements

For a larger production application, possible improvements include:

- PostgreSQL
- Alembic migrations
- Authentication and authorization
- Rate limiting
- Structured production logging
- Request correlation IDs
- Monitoring
- Prometheus
- Grafana
- OpenTelemetry
- Redis caching where justified
- Celery for durable background jobs
- CI/CD
- Cloud deployment
- Secret management
- Database connection tuning
- Cursor-based pagination for very large datasets

These are intentionally outside the scope of the current coding exercise.

---

# Final Summary

The project implements:

```text
FastAPI
+
SQLModel
+
SQLite
+
API Versioning
+
Validation
+
Pagination
+
Duplicate Handling
+
Centralized Error Handling
+
Background Processing
+
Dependency Injection
+
Unit Tests
+
Integration Tests
+
Mocking
+
Docker
```

Main API endpoints:

```text
GET  /health

POST /api/v1/users
GET  /api/v1/users
```

Testing structure:

```text
pytest
│
├── Unit Tests
│   ├── Pagination
│   └── Background Logging
│
└── Integration Tests
    ├── FastAPI
    ├── Validation
    ├── API Versioning
    ├── SQLModel
    ├── SQLite
    ├── Pagination
    ├── Duplicate Handling
    └── Background Task Registration
```

The project is intentionally kept:

- Simple
- Correct
- Maintainable
- Testable
- Easy to run
- Easy to explain
- Interview-ready

without introducing unnecessary architectural complexity.