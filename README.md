
# Backend API Task

This is the backend application built with FastAPI, integrating PostgreSQL and Redis via Docker Compose.

## Prerequisites: Environment Variables

Before running the application, you need to set up your environment variables. Create a `.env` file in the root directory of the project and add the following configuration (adjust passwords as needed):

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=mysecretpassword
POSTGRES_DB=fastapi_db
POSTGRES_HOST=db
REDIS_HOST=redis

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
From the root directory of the project, run:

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

### How to manage migrations:

1. **Generate a new migration** (Run after changing models in `app/models/`):

```bash
docker-compose exec api alembic revision --autogenerate -m "describe_your_changes"

```

2. **Apply migrations to the database**:

```bash
docker-compose exec api alembic upgrade head

```

3. **Check current migration status**:

```bash
docker-compose exec api alembic current

```

## Logging

The application uses standard Python `logging` to track system events and errors.

* **Development:** Logs are output to the console for real-time debugging.
* **Production:** In a Docker environment, you can view logs using:

```bash
docker-compose logs -f api

```

## Executing Tests (Isolated Docker Environment)

Tests run in a dedicated Docker container (`tests`) built from `Dockerfile.dev` and use a separate, temporary PostgreSQL database (`db_test`).

The test suite includes:

* **API Tests:** Integration tests verifying FastAPI endpoints, HTTP statuses, and routing.
* **Service Tests:** Unit tests covering internal business logic and direct database interactions.

**To run the entire test suite, use the `testing` Docker Compose profile:**

```bash
docker-compose --profile testing up --build tests

```

*Docker will automatically build the test environment, start the temporary database, execute `pytest`, and shut down the test runner container upon completion.*

## Accessing the API

Once the server or containers are running, you can verify the connections using the following endpoints:

* **API Health Check:** http://localhost:8000/healthcheck
* **PostgreSQL Health Check:** http://localhost:8000/healthcheck/postgres
* **Redis Health Check:** http://localhost:8000/healthcheck/redis
* **Interactive API Docs (Swagger UI):** http://localhost:8000/docs