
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