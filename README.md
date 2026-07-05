# Weather Monitoring Service

A FastAPI + Celery + Redis service that periodically fetches and stores
weather data for a configurable list of cities, using the free
[Open-Meteo](https://open-meteo.com/) API (no API key required).

## Tech Stack

- **FastAPI** - REST API
- **Celery** - background task execution
- **Celery Beat** - periodic task scheduling (runs every 1 minute)
- **Redis** - Celery broker + result backend
- **SQLAlchemy** - ORM (SQLite by default, swappable to PostgreSQL)

## Project Structure

```
weather_monitor/
├── app/
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                 # All configuration (DB, Redis, Celery, API URL)
│   ├── database.py                # SQLAlchemy engine/session setup
│   ├── exceptions.py               # Custom exception classes
│   ├── exception_handling.py       # Global FastAPI exception handlers
│   ├── models/
│   │   ├── city.py               # monitored_cities table
│   │   └── weather.py            # weather_history table
│   ├── schemas/
│   │   ├── city.py               # Pydantic request/response models
│   │   └── weather.py
│   ├── routers/
│   │   ├── cities.py              # POST /cities, GET /cities
│   │   └── weather.py             # GET /cities/{city}/history
│   ├── services/
│   │   ├── city_service.py        # City business logic
│   │   ├── weather_service.py     # Weather history business logic
│   │   └── open_meteo_client.py   # External API client
│   └── tasks/
│       ├── celery_app.py          # Celery app + Beat schedule
│       └── weather_tasks.py       # Periodic weather-fetch task
├── requirements.txt
├── postman_collection.json       # Postman collection for all API endpoints
├── run.sh                        # Starts everything (Linux/WSL environments)
├── run.ps1                       # Starts FastAPI + Celery worker + Celery beat (Windows)
├── .env                          # Environment variables (see below)
└── README.md
```

---

## 1. Project Setup

### Prerequisites
- Python 3.10+
- Redis server (installed locally on Ubuntu - no Docker required)

### Clone / unzip the project, then create a virtual environment

```powershell
cd weather_monitor
python -m venv venv
```

Activate it (PowerShell):

```powershell
venv\Scripts\Activate.ps1
```

> If PowerShell blocks the script with an "execution policy" error, run
> this once (as the current user, no admin needed) and try again:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

---

## 2. Dependency Installation

```bash
pip install -r requirements.txt
```

---

## 3. Database Setup

This project uses **SQLite** (`weather_monitor.db`), which requires
zero setup - no server to install, no credentials to configure. The
database file and all tables are created automatically the first time
the FastAPI app starts (see `init_db()` in `app/database.py`, called on
startup from `app/main.py`).

`DATABASE_URL` in `.env` is already set to:
```
DATABASE_URL=sqlite:///./weather_monitor.db
```

No manual migration step is needed - SQLAlchemy's `create_all()` handles
table creation automatically on first run.

> **Note:** SQLAlchemy also supports PostgreSQL - simply changing
> `DATABASE_URL` to a `postgresql://...` connection string and installing
> `psycopg2-binary` would work without any code changes. This project
> uses SQLite by default and that's what's actually running.

---

## 4. Redis Setup (WSL Ubuntu)

This project runs Redis inside **WSL (Ubuntu)**, while FastAPI and
Celery run natively on Windows. WSL2 automatically forwards Redis's
port to `localhost` on the Windows side, so no extra networking setup
is needed - the app just connects to `localhost:6379` as normal.

### Install Redis inside WSL (one-time setup)
Open your WSL Ubuntu terminal:
```bash
sudo apt update
sudo apt install redis-server -y
```

### Start Redis inside WSL
Each time before running the project, open a WSL terminal and start Redis:
```bash
sudo service redis-server start
```

> WSL doesn't run `systemd` by default in all configurations, so
> `sudo service redis-server start` is more reliable across WSL setups
> than `systemctl`. If your WSL does have systemd enabled, `sudo
> systemctl start redis-server` works too.

### Verify Redis is reachable from WSL
```bash
redis-cli ping
# should return: PONG
```

### Verify Redis is reachable from Windows (where FastAPI/Celery actually run)
Since `redis-cli` isn't installed on Windows itself, check the port
directly in PowerShell:
```powershell
Test-NetConnection -ComputerName localhost -Port 6379
```
Look for `TcpTestSucceeded : True` in the output.

By default the app connects to `localhost:6379`, db `0` - adjust via
`REDIS_HOST` / `REDIS_PORT` / `REDIS_DB` in `.env` if needed.

---

## 5. Running the FastAPI Application

```powershell
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.
Interactive docs (Swagger UI): `http://127.0.0.1:8000/docs`

---

## 6. Running the Celery Worker

In a **separate PowerShell window** (with the venv activated):

```powershell
celery -A app.tasks.celery_app worker --loglevel=info --pool=solo
```

> **Windows-specific:** the `--pool=solo` flag is required. Celery's
> default worker pool relies on `os.fork()`, which doesn't exist on
> Windows - without this flag the worker will crash on startup.

This process executes the actual weather-fetch task whenever it's
triggered.

---

## 7. Running the Scheduled Task (Celery Beat)

In **another separate PowerShell window** (venv activated):

```powershell
celery -A app.tasks.celery_app beat --loglevel=info
```

Celery Beat triggers `fetch_weather_for_all_cities` every 60 seconds
(configurable via `WEATHER_FETCH_INTERVAL_SECONDS` in `.env` /
`app/config.py`). The worker (step 6) picks up and executes the task
each time Beat fires it.

**Summary - you need 4 processes running simultaneously:**
1. Redis server (inside WSL Ubuntu)
2. `uvicorn app.main:app --reload` (API)
3. `celery -A app.tasks.celery_app worker --loglevel=info --pool=solo` (worker)
4. `celery -A app.tasks.celery_app beat --loglevel=info` (scheduler)

### Shortcut: run everything with `run.ps1`

Instead of opening 3 separate PowerShell windows and running the
commands above by hand, `run.ps1` (included in the project root)
starts FastAPI, the Celery worker, and Celery beat together:

```powershell
.\run.ps1
```

Each process's output is logged separately under `logs\`:
- `logs\fastapi.log`
- `logs\celery_worker.log`
- `logs\celery_beat.log`

Press `Ctrl+C` to stop all three processes together.

> Note: `run.ps1` only manages FastAPI, the Celery worker, and Celery
> beat - it does not start Redis. Since Redis runs inside WSL, start
> it there first:
> ```bash
> sudo service redis-server start
> ```
> Then, from Windows PowerShell, run `.\run.ps1`.
>
> A `run.sh` file is also included for environments where the entire
> project (not just Redis) is run on Linux/WSL directly - use whichever
> matches where the project is actually being executed.

---

## 8. Testing the APIs

### Option A: Swagger UI
Visit `http://127.0.0.1:8000/docs` and try each endpoint interactively.

### Option B: curl / PowerShell

PowerShell's quoting for JSON bodies differs from bash, so both are
shown below.

**Using `Invoke-RestMethod` (native PowerShell, recommended on Windows):**
```powershell
# Add a city
Invoke-RestMethod -Uri "http://127.0.0.1:8000/cities" -Method Post -ContentType "application/json" -Body '{"city": "Mumbai", "latitude": 19.0760, "longitude": 72.8777}'

# List all cities
Invoke-RestMethod -Uri "http://127.0.0.1:8000/cities" -Method Get

# Get weather history (populated once Celery Beat + worker have run at least once)
Invoke-RestMethod -Uri "http://127.0.0.1:8000/cities/Mumbai/history" -Method Get
```

**Using `curl.exe` (built into Windows 10/11 - note the escaped quotes):**
```powershell
curl.exe -X POST http://127.0.0.1:8000/cities -H "Content-Type: application/json" -d '{\"city\": \"Mumbai\", \"latitude\": 19.0760, \"longitude\": 72.8777}'

curl.exe http://127.0.0.1:8000/cities

curl.exe http://127.0.0.1:8000/cities/Mumbai/history
```

### Sample responses

```json
// POST /cities -> 201
{"id": 1, "city": "Mumbai", "latitude": 19.076, "longitude": 72.8777, "created_at": "2026-07-05T07:23:46.49Z"}

// GET /cities/{city}/history when city isn't monitored -> 404
{"detail": "City 'Unknown' is not being monitored."}
```

---

## Error Handling

The app uses a layered exception-handling approach:

- **Custom exceptions** (`app/exceptions.py`) represent specific failure
  modes: `CityAlreadyExistsError`, `CityNotFoundError`,
  `InvalidCoordinatesError`, `WeatherAPIError`, `DatabaseOperationError`.
- **Service layer** functions raise these exceptions instead of letting
  raw `SQLAlchemyError` / `requests` exceptions propagate.
- **Global FastAPI exception handlers** (`app/exception_handling.py`)
  catch each custom exception and return a clean JSON response with the
  appropriate HTTP status code (409, 404, 422, 502, 500), plus a
  catch-all handler so no unhandled exception ever leaks a raw
  traceback to the client.
- **Celery task** (`app/tasks/weather_tasks.py`) isolates failures per
  city - if fetching weather for one city fails (API down, bad data),
  it's logged and skipped without blocking the rest of the batch.
  Unexpected task-level errors (e.g. DB connection lost) trigger an
  automatic Celery retry (up to 3 times, 30s apart).

## Notes

- `latitude`/`longitude` are validated to be within valid geographic
  ranges (-90 to 90, -180 to 180) at the schema level before ever
  reaching the database.
- City name lookups (`GET /cities/{city}/history`) are case-insensitive.
- Deployment/Docker is intentionally out of scope per the assignment -
  everything here runs via a plain Python venv.