# Corporate Event Management API

A REST API for Acme Corp to manage events and employee registrations,
built with FastAPI, PostgreSQL and async SQLAlchemy 2.0.

## Project structure
- `db.py`: database connection
- `models.py`: database tables
- `schemas.py`: request validation and responses
- `services.py`: business logic and database operations
- `main.py`: API endpoints

## Installation
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Database configuration
This project uses PostgreSQL hosted on Neon.

1. Create a free database on Neon.
2. Create a `.env` file in the project folder:
```
DATABASE_URL=postgresql+asyncpg://USER:YOUR_PASSWORD@YOUR_HOST/neondb?ssl=require
```

## Run
```
fastapi dev main.py
```
Open http://127.0.0.1:8000/docs

## Business rules
- An employee cannot register twice for the same event (409).
- A full event accepts no more registrations (409).
- Registering for a missing event returns 404.