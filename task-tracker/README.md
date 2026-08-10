# Task Tracker

A learning-project task tracker: a **FastAPI + Pydantic** REST API plus a single-file static **Kanban board** frontend. Tasks are held in an **in-memory dictionary**, so all data is lost when the server restarts.

## Current state

The Module 1 CRUD surface is complete, and the mid-course project is implemented and verified on top of it:

- Full CRUD for a single `Task` resource, including a `GET /tasks` list endpoint.
- **Status-transition rules** are enforced on `PATCH`.
- **Feature 1 — Tags / Labels:** tags stored as a list of strings, validated on create and update, rendered as chips on the board, filterable by exact tag (case-insensitive).
- **Feature 2 — Search + Combined Filters:** substring search over title and description, plus status, priority, assignee and tag filters that combine with AND logic, driven from a frontend filter bar.
- A drag-and-drop Kanban frontend (`frontend/index.html`) that talks to the API over CORS.
- A pytest suite covering the API surface (37 tests).
- **CI:** a GitHub Actions workflow that runs the suite on every push and pull request.
- **Docker:** a multi-stage `Dockerfile` that runs the API as a non-root user with a built-in health check.

## Project structure

```
task-tracker/
├── app/                    # ← the live application
│   ├── __init__.py
│   ├── main.py             # FastAPI app instance, CORS, all route handlers
│   ├── models.py           # Pydantic request/response models + validation
│   ├── business_rules.py   # Status-transition rules
│   └── storage.py          # In-memory task store (dict-backed CRUD + filtering)
├── backend/                # Thin scaffold; only main.py has working code
│   ├── main.py             # Re-exports app.main:app as an ASGI entry point
│   ├── routes/             # Placeholder package (no code)
│   ├── services/           # Placeholder package (no code)
│   ├── storage/            # Placeholder package (no code)
│   └── data/
│       └── tasks.json      # Unused placeholder for future file persistence
├── frontend/
│   └── index.html          # Single-file Kanban board (HTML + CSS + JS, no build step)
├── tests/
│   ├── conftest.py         # TestClient + storage-reset fixtures
│   ├── test_tasks.py       # pytest suite for the API (37 tests)
│   └── verify_a.py         # Standalone print-based model validation checks
├── docs/
│   ├── decisions.md        # Technical decision notes
│   └── midcourse/          # Mid-course project documentation
├── Dockerfile              # Multi-stage image for the API
├── .dockerignore
├── requirements.txt
├── .env.example
├── .gitignore
├── CLAUDE.md               # Guidance for Claude Code
└── README.md
```

The CI workflow lives outside this directory, at `.github/workflows/ci.yml` in the repository root — GitHub Actions only reads workflows from there.

`backend/routes/`, `backend/services/` and `backend/storage/` are still empty placeholders — the real logic lives in `app/`. `backend/main.py` only re-exports the app, so `uvicorn backend.main:app` and `uvicorn app.main:app` start the same application.

### Architecture in four layers

| Layer | File | Responsibility |
|---|---|---|
| HTTP | `app/main.py` | Parse the request, call storage (and the transition rule on status changes), map the result to a status code. |
| Rules | `app/business_rules.py` | Decide whether a status change is allowed. Raises `422` when it is not. |
| Contract | `app/models.py` | Define and validate the shape of data, including tag normalization. Invalid input is rejected before a route runs. |
| Data | `app/storage.py` | Own the task store and all filtering. Returns `None` / `False` for "not found" — it knows nothing about HTTP. |

## Requirements

- Python 3.10+ — or Docker instead, if you only want to run the API (see [Running with Docker](#running-with-docker))
- A way to serve `frontend/index.html` over HTTP on port **5500** (see [Opening the frontend](#opening-the-frontend))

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

   `requirements.txt` lists the runtime dependencies only: `fastapi`, `uvicorn[standard]`, `pydantic`, `python-dotenv`.

3. To run the test suite you also need the test dependencies, which are **not** in `requirements.txt`:
   ```bash
   pip install pytest httpx
   ```

   `httpx` is required by `fastapi.testclient.TestClient`, which every test uses.

4. Copy the example environment file:

   **Linux/macOS:**
   ```bash
   cp .env.example .env
   ```

   **Windows (PowerShell):**
   ```powershell
   Copy-Item .env.example .env
   ```

   `.env` is loaded with `python-dotenv` at startup. `APP_ENV` is read by the app (defaulting to `development`); the listening port is passed on the uvicorn command line rather than read from `PORT`.

## Running the backend

From the `task-tracker/` project root:

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.

### Health check

```bash
curl http://localhost:8000/health
```

**Windows (PowerShell):**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/health
```

Expected response:
```json
{
  "status": "ok",
  "timestamp": "2026-07-19T12:34:56.789012+00:00"
}
```

### Swagger UI

With the server running, open:

```
http://localhost:8000/docs
```

**Try it out** works on every endpoint, including the `GET /tasks` query parameters, and it shows you the exact request it sent — no shell-quoting problems.

## Running with Docker

The `Dockerfile` is an alternative to the venv setup above — it packages the API only. No virtual environment, `.env` file or `pip install` is needed on the host.

From the `task-tracker/` project root:

```bash
docker build -t task-tracker .
docker run --rm -p 8000:8000 task-tracker
```

The API is then reachable at `http://localhost:8000` exactly as it is when run with uvicorn directly, including `/docs`.

Notes on what the image is and is not:

- It is a **two-stage build**: the first stage installs `requirements.txt` into a `/opt/venv` virtualenv, the second copies only that venv into a fresh `python:3.11-slim` runtime. No pip cache or build scratch ends up in the final image.
- Only `app/` is copied in. The tests, docs, `frontend/` and the `backend/` scaffold are **not** in the image, so `python -m pytest` cannot be run inside the container — run the suite on the host or in CI.
- The container runs as the non-root user `app` (uid 1000), which has no password and no interactive shell.
- A `HEALTHCHECK` polls `/health` every 30s using the standard library, so no `curl` or `wget` is installed just for that. Check it with `docker ps` — the container reports `healthy` once the check passes.
- The frontend is still served separately on port 5500 (below). Because the container publishes port 8000 on the host, the board's hardcoded `http://localhost:8000` API base and the CORS allow-list both work unchanged.

## Opening the frontend

The frontend is a single static file with no build step, but it must be **served over HTTP from port 5500** — the API's CORS allow-list contains only `http://localhost:5500` and `http://127.0.0.1:5500`. Opening `index.html` directly from disk (`file://`) gives the page a `null` origin, so every request to the API will be blocked by the browser.

1. Start the backend (above) so the API is running on port 8000.
2. Serve `frontend/index.html` on port 5500. In VS Code, the **Live Server** extension does this on port 5500 by default — right-click `frontend/index.html` → *Open with Live Server*. Any other static file server works too, as long as it listens on port 5500.
3. Open `http://localhost:5500/frontend/index.html` (the exact path depends on the directory your static server is rooted at).

The board reads `http://localhost:8000` as its API base.

## Running the tests

From the `task-tracker/` project root, with the test dependencies installed:

```bash
python -m pytest
```

The suite contains 37 tests covering create/read/update/delete, validation, tag behavior, search and combined filtering, and status transitions. The project's own verification record (`docs/midcourse/verification.md`) documents all 37 as passing.

There is also a standalone, print-based model check that predates the pytest suite:

```bash
python -m tests.verify_a
```

Every line should print `PASS`.

## Continuous integration

`.github/workflows/ci.yml` (in the repository root, one level above this directory) runs the pytest suite on **every push and every pull request**, on any branch.

The job runs on `ubuntu-latest` with Python 3.11, sets its working directory to `task-tracker/`, installs `requirements.txt` plus `pytest` and `httpx`, and runs `pytest -v`. A failing test fails the build.

The workflow does not build the Docker image, and there is no lint or format step — the suite is the only gate.

## API endpoints

| Method | Path | Success | Errors |
|---|---|---|---|
| `GET` | `/health` | `200` — status + UTC timestamp | — |
| `GET` | `/tasks` | `200` — list of tasks (`[]` when nothing matches) | `422` invalid `status`/`priority` value |
| `POST` | `/tasks` | `201` — the created task | `422` invalid body |
| `GET` | `/tasks/{task_id}` | `200` — the task | `404` unknown id |
| `PATCH` | `/tasks/{task_id}` | `200` — the updated task | `404` unknown id, `422` invalid body or invalid status transition |
| `DELETE` | `/tasks/{task_id}` | `204` — empty body | `404` unknown id |

### `GET /tasks` query parameters

| Parameter | Matching | Notes |
|---|---|---|
| `search` | Case-insensitive **substring** | Matched against `title` **or** `description` |
| `status` | Exact enum | `ToDo` \| `InProgress` \| `Done`. An invalid value is a `422` |
| `priority` | Exact enum | `Low` \| `Medium` \| `High`. An invalid value is a `422` |
| `assignee` | Case-insensitive **substring** | Tasks with no assignee never match |
| `tag` | Case-insensitive **exact** match on one tag | A task matches if any of its tags equals the value |

All parameters are optional. See [Search and combined filters](#search-and-combined-filters) for how they combine.

CORS is enabled for `GET`, `POST` and `PATCH` from the two port-5500 origins only. `DELETE` is available on the API but is not in the CORS allow-list, so it cannot be called from the browser frontend.

### Task fields

| Field | Type | Notes |
|---|---|---|
| `id` | `str` | Server-generated UUID4. Read-only. |
| `title` | `str` | Required. Trimmed; must be non-blank and ≤ 200 characters. |
| `description` | `str` | Defaults to `""`. |
| `status` | enum | `ToDo` \| `InProgress` \| `Done`. Defaults to `ToDo`. |
| `priority` | enum | `Low` \| `Medium` \| `High`. Defaults to `Medium`. |
| `assignee` | `str \| null` | Defaults to `null`. |
| `tags` | `list[str]` | Defaults to `[]`. See below. |
| `created_at` | datetime | Set on creation. Read-only. |
| `updated_at` | datetime | Bumped on every successful update. Read-only. |

All models use `extra="forbid"`, so unknown fields are rejected with `422`. This is what prevents a client from setting server-owned fields such as `id` or `created_at`.

`PATCH` is a **partial** update: send only the fields you want to change. Omitted fields keep their current values.

## Tags / Labels

Tags are stored on the task itself as a list of strings; there is no separate tag resource.

- Tags are optional and default to `[]`.
- Each tag is trimmed. A blank tag (`""` or whitespace) is rejected with `422`.
- A task may have at most **5** tags, and each tag at most **20** characters; exceeding either is a `422`.
- Duplicates are removed case-insensitively, keeping the first spelling seen — `["Bug", "bug"]` is stored as `["Bug"]`.
- On `PATCH`: **omitting** `tags` preserves the stored tags, sending `tags: []` clears them, and sending `tags: null` is rejected with `422` (the tags are left untouched).
- Filtering with `?tag=` is a case-insensitive **exact** match against a single tag. A blank `?tag=` means "no tag filter".

In the frontend, tags are typed as comma-separated text in the create/edit modal and shown on each card as non-clickable chips. The frontend splits and trims the input but does not de-duplicate or prune it — the backend validator is the single source of truth, and its error message is shown next to the Tags field.

## Search and combined filters

All filtering is server-side: the board builds one `GET /tasks` request with a query parameter per active filter.

- **Search** matches a case-insensitive substring against the title **or** the description.
- **Status** and **priority** are exact enum matches.
- **Assignee** is a case-insensitive substring match. Unassigned tasks never match an assignee filter.
- **Tag** keeps its case-insensitive exact-match behavior.
- Filters used together are combined with **AND** — a task must satisfy every active filter.
- Blank `search`, `assignee` and `tag` values are treated as "not filtering" at all.
- A filter combination that matches nothing returns `200` with an empty list, not a `404`.

The frontend filter bar has **Search**, **Status**, **Priority**, **Assignee** and **Tag** controls plus **Filter** and **Clear** buttons. Only non-empty values are sent (an unset Status or Priority is omitted rather than sent empty, which the enum would reject). All three Kanban columns stay visible while filtering; a lane with no matching tasks shows **No matches** instead of **No tasks**. Active filters survive a board refresh after creating or editing a task.

## Status transitions

`PATCH` enforces a fixed set of allowed status changes. Only these three are valid:

- `ToDo` → `InProgress`
- `InProgress` → `Done`
- `Done` → `InProgress`

Anything else is rejected with `422` and a message listing the allowed transitions. That includes `ToDo` → `Done`, any move back to `ToDo`, and **setting a task to the status it already has** (same → same is not a no-op). The rule is checked before the update is applied, so a rejected transition leaves the task unchanged.

On the board this is enforced through the same rule: dragging a card to an invalid lane sends the `PATCH`, gets the `422`, and the card is moved back with the server's message shown.

## Trying it out

### Windows (PowerShell)

Do **not** use `curl` here. In PowerShell 5.1 `curl` is an alias for `Invoke-WebRequest`, and passing inline JSON to the real `curl.exe` fails because PowerShell mangles the quotes before curl receives them. Use the native cmdlets instead.

Create a task and keep its id:
```powershell
$t = Invoke-RestMethod -Method Post -Uri http://localhost:8000/tasks `
  -ContentType 'application/json' `
  -Body '{"title": "Write the README", "priority": "High", "tags": ["docs"]}'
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

List and filter — combined filters are ANDed:
```powershell
Invoke-RestMethod -Uri http://localhost:8000/tasks
Invoke-RestMethod -Uri "http://localhost:8000/tasks?search=readme&priority=High&tag=docs"
```

Move it forward. `ToDo` → `InProgress` is allowed; `ToDo` → `Done` would be a `422`:
```powershell
Invoke-RestMethod -Method Patch -Uri http://localhost:8000/tasks/$id `
  -ContentType 'application/json' -Body '{"status": "InProgress"}'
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
  -d '{"title": "Write the README", "priority": "High", "tags": ["docs"]}'
```

List with combined filters (quote the URL so the shell leaves `&` alone):
```bash
curl "http://localhost:8000/tasks?search=readme&priority=High&tag=docs"
```

Move the status forward (substitute the `id` from the create response):
```bash
curl -X PATCH http://localhost:8000/tasks/<id> \
  -H "Content-Type: application/json" \
  -d '{"status": "InProgress"}'
```

Delete it — note `-i`, since a `204` has no body to print:
```bash
curl -i -X DELETE http://localhost:8000/tasks/<id>
```

## Technical decision notes

[`docs/decisions.md`](docs/decisions.md) records decisions that are already visible in the code, along with the alternatives considered and what each choice costs.

| Note | Scope |
|---|---|
| Dockerfile Design | `Dockerfile`, `.dockerignore` — what goes in the image, how it is built, who it runs as |

## Mid-course documentation

The mid-course project deliverables live in [`docs/midcourse/`](docs/midcourse/):

| File | Contents |
|---|---|
| `user-stories.md` | User stories and acceptance criteria for both features |
| `mini-adr.md` | Architecture decisions, alternatives considered and rejected |
| `prompt-log.md` | The prompts used, with refinements and review steps |
| `verification.md` | Automated and manual verification records, including break tests |
| `reflection.md` | Reflection on the process |
