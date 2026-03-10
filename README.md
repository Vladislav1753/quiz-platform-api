
# Backend API Task

This is the backend application built with FastAPI, integrating PostgreSQL and Redis via Docker Compose.

## Prerequisites: Environment Variables

Before running the application, you need to set up your environment variables. Create a `.env` file in the root directory of the project and add the following configuration (adjust passwords as needed):

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=mysecretpassword
POSTGRES_DB=fastapi_db
DATABASE_URL=postgresql+asyncpg://postgres:mysecretpassword@db:5432/fastapi_db
REDIS_URL=redis://redis:6379/0

```

## Setup and Installation (Local Development)

1. **Create a virtual environment:**
```bash
python -m venv venv

```


2. **Activate the virtual environment:**
* On Windows (PowerShell/CMD):
```bash
venv\Scripts\activate

```


* On macOS/Linux:
```bash
source venv/bin/activate

```


3. **Install dependencies:**
```bash
pip install -r requirements.txt

```



## Running with Docker Compose (Recommended)

The easiest and recommended way to run the application alongside its databases (PostgreSQL and Redis) is using Docker Compose.

1. **Start the infrastructure:**
From the root directory of the project (where the `docker-compose.yml` is located), run:
```bash
docker-compose up --build

```


*(Note: You can add `-d` at the end of the command to run the containers in the background).*
2. **Stop the infrastructure:**
To stop the containers, use:
```bash
docker-compose down

```

## Database Migrations (Alembic)

This project uses Alembic to manage PostgreSQL schema changes.

The project is configured to use port **5433** for local migration commands to avoid conflicts with Docker when a local PostgreSQL instance is running. 

### How to manage migrations:

1. **Generate a new migration** (Run after changing models in `app/models/`):
```bash
alembic revision --autogenerate -m "describe_your_changes"

```

2. **Apply migrations to the database**:
```bash
alembic upgrade head

```


3. **Check current migration status**:
```bash
alembic current

```


4. **Rollback last migration** (if something went wrong):
```bash
alembic downgrade -1

```



## Logging

The application uses standard Python `logging` to track system events and errors.

* **Development:** Logs are output to the console for real-time debugging.
* **Production:** In a Docker environment, you can view logs using:
```bash
docker-compose logs -f api

```


## Running the Application (Local)

To start the development server locally without Docker (requires local instances of PostgreSQL and Redis running), use:

```bash
uvicorn app.main:app --reload

```

## Accessing the API

Once the server or containers are running, you can verify the connections using the following endpoints:

* **API Health Check:** http://localhost:8000/
* **PostgreSQL Health Check:** http://localhost:8000/postgres/health
* **Redis Health Check:** http://localhost:8000/redis/health
* **Interactive API Docs (Swagger UI):** http://localhost:8000/docs

## Executing Tests

This project uses `pytest` for testing. To run the test suite, ensure your virtual environment is activated and simply run:

```bash
pytest

```