
# Backend API Task

This is the backend application built with FastAPI.

## Setup and Installation

1. **Create a virtual environment:**
   ```bash
   python -m venv venv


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



## Running the Application (Local)

To start the development server, run the following command from the root directory:

```bash
uvicorn app.main:app --reload

```
## Running with Docker

You can also run this application in an isolated Docker container.

1. **Build the Docker image:**
From the root directory of the project (where the `Dockerfile` is located), run:
```bash
docker build -t fast-api-int .

```


2. **Run the container:**
Once the image is built, start the container and map the ports:
```bash
docker run -p 8000:8000 fast-api-int

```

Once the server is running, you can access:

* **API Health Check:** [http://localhost:8000/](https://www.google.com/search?q=http://localhost:8000/)
* **Interactive API Docs (Swagger UI):** [http://localhost:8000/docs](https://www.google.com/search?q=http://localhost:8000/docs)

## Executing Tests

This project uses `pytest` for testing. To run the test suite, ensure your virtual environment is activated and simply run:

```bash
pytest

```