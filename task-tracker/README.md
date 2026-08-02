# Task Tracker API (Module 1)

A minimal learning-project REST API built with **FastAPI** and **Pydantic**. Tasks are held in an **in-memory dictionary**, so all data is lost when the server restarts. Module 1 covers the full CRUD surface for a single `Task` resource; persistence and status-workflow rules come in later modules.

## Project Structure

```
task-tracker/
├── app/                  # ← the live application
│   ├── __init__.py
│   ├── main.py           # FastAPI app instance + all route handlers
│   ├── models.py         # Pydantic request/response models + validation
│   └── storage.py        # In-memory task store (dict-backed CRUD)
├── backend/              # Reserved scaffold for later modules (no code yet)
│   ├── routes/           # Route modules, once main.py is split up
│   ├── services/         # Status-workflow enforcement (Part 2.3)
│   ├── storage/          # JSON file read/write layer
│   └── data/
│       └── tasks.json    # Placeholder for future file persistence
├── tests/
│   └── verify_a.py       # Validation checks for the Pydantic models
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

`backend/` is intentionally empty. Nothing imports from it, and it is **not** the app you run — see the run command below.

### Architecture in three layers

| Layer | File | Responsibility |
|---|---|---|
| HTTP | `app/main.py` | Parse the request, call one storage function, map the result to a status code. No business logic. |
| Contract | `app/models.py` | Define and validate the shape of data. Invalid input is rejected before a route runs. |
| Data | `app/storage.py` | Own the task store. Returns `None` / `False` for "not found" — it knows nothing about HTTP. |

## Requirements

- Python 3.10+

## Setup

1. Create and activate a virtual environment:

   **Linux/macOS:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

   **Windows (PowerShell):**
   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Copy the example environment file:

   **Linux/macOS:**
   ```bash
   cp .env.example .env
   ```

   **Windows (PowerShell):**
   ```powershell
   Copy-Item .env.example .env
   ```

## Running the server

From the `task-tracker/` project root:

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.

## Endpoints

| Method | Path | Success | Errors |
|---|---|---|---|
| `GET` | `/health` | `200` — status + UTC timestamp | — |
| `POST` | `/tasks` | `201` — the created task | `422` invalid body |
| `GET` | `/tasks/{task_id}` | `200` — the task | `404` unknown id |
| `PATCH` | `/tasks/{task_id}` | `200` — the updated task | `404` unknown id, `422` invalid body |
| `DELETE` | `/tasks/{task_id}` | `204` — empty body | `404` unknown id |

### Task fields

| Field | Type | Notes |
|---|---|---|
| `id` | `str` | Server-generated UUID4. Read-only. |
| `title` | `str` | Required. Trimmed; must be non-blank and ≤ 200 characters. |
| `description` | `str` | Defaults to `""`. |
| `status` | enum | `ToDo` \| `InProgress` \| `Done`. Defaults to `ToDo`. |
| `priority` | enum | `Low` \| `Medium` \| `High`. Defaults to `Medium`. |
| `assignee` | `str \| null` | Defaults to `null`. |
| `created_at` | datetime | Set on creation. Read-only. |
| `updated_at` | datetime | Bumped on every successful update. Read-only. |

All models use `extra="forbid"`, so unknown fields are rejected with `422`. This is what prevents a client from setting server-owned fields such as `id` or `created_at`.

`PATCH` is a **partial** update: send only the fields you want to change. Omitted fields keep their current values.

## Trying it out

### Windows (PowerShell)

Do **not** use `curl` here. In PowerShell 5.1 `curl` is an alias for `Invoke-WebRequest`, and passing inline JSON to the real `curl.exe` fails because PowerShell mangles the quotes before curl receives them. Use the native cmdlets instead.

Create a task and keep its id:
```powershell
$t = Invoke-RestMethod -Method Post -Uri http://localhost:8000/tasks `
  -ContentType 'application/json' `
  -Body '{"title": "Write the README", "priority": "High"}'
$t
$id = $t.id
```

For anything with quotes or apostrophes in it, build the body as a hashtable and let PowerShell do the escaping:
```powershell
$body = @{ title = "Fix the client's typo"; priority = "High" } | ConvertTo-Json
$t = Invoke-RestMethod -Method Post -Uri http://localhost:8000/tasks -ContentType 'application/json' -Body $body
```

Read it back:
```powershell
Invoke-RestMethod -Uri http://localhost:8000/tasks/$id
```

Update just the status — omitted fields keep their values:
```powershell
Invoke-RestMethod -Method Patch -Uri http://localhost:8000/tasks/$id `
  -ContentType 'application/json' -Body '{"status": "Done"}'
```

Delete it. `Invoke-RestMethod` prints nothing on a `204`, so use `Invoke-WebRequest -UseBasicParsing` to see the status code:
```powershell
$r = Invoke-WebRequest -Method Delete -Uri http://localhost:8000/tasks/$id -UseBasicParsing
"$($r.StatusCode) / $($r.RawContentLength) bytes"   # -> 204 / 0 bytes
```

Error responses raise exceptions rather than returning a body, so catch them:
```powershell
try { Invoke-RestMethod -Uri http://localhost:8000/tasks/nope }
catch { $_.Exception.Response.StatusCode.value__ }   # -> 404
```

If you want real `curl.exe` on Windows, put the JSON in a file — this is the only inline-free form that survives PowerShell's quoting:
```powershell
'{"title":"From a file","priority":"Low"}' | Out-File -Encoding ascii body.json
curl.exe -s -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "@body.json"
```

### Linux/macOS (and Git Bash on Windows)

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Write the README", "priority": "High"}'
```

Update just the status (substitute the `id` from the response above):
```bash
curl -X PATCH http://localhost:8000/tasks/<id> \
  -H "Content-Type: application/json" \
  -d '{"status": "Done"}'
```

Delete it — note `-i`, since a `204` has no body to print:
```bash
curl -i -X DELETE http://localhost:8000/tasks/<id>
```

### Health check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "ok",
  "timestamp": "2026-07-19T12:34:56.789012+00:00"
}
```

### Easiest option: Swagger UI

Open `http://localhost:8000/docs` and use **Try it out** on any endpoint. No quoting problems, and it shows you the exact request it sent.

## Model validation checks

From the `task-tracker/` project root:

```bash
python -m tests.verify_a
```

Every line should print `PASS`.

## API Documentation (Swagger UI)

With the server running, open your browser to:

```
http://localhost:8000/docs
```

## Known gaps

- `storage.get_all_tasks()` supports filtering by status and priority, but no `GET /tasks` route exposes it yet. Until it exists there is no way to list tasks or look up an id you did not save — record the `id` from each `POST` response.
- No status-transition rules — any status may currently change to any other. Enforcement lands in Part 2.3.
- Data is in-memory only; restarting the server clears every task.
