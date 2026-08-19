# AGENTS.md

## Project summary

This repository contains a learning-project task tracker with:

- A FastAPI REST API in `app/`.
- Pydantic request and response models in `app/models.py`.
- An in-memory, dictionary-backed task store in `app/storage.py`.
- Status-transition rules in `app/business_rules.py`.
- A single-file HTML/CSS/JavaScript Kanban frontend in `frontend/index.html`.
- API tests in `tests/`.

The live application is `app.main:app`. `backend/main.py` only re-exports that application; the remaining `backend/` packages are placeholders.

Task data is not persisted to disk. Restarting the API clears all tasks. `backend/data/tasks.json` is an unused placeholder, not an active persistence layer.

## Final project working guardrails

- Work docs-first: read `README.md` and relevant files under `docs/` before investigating or proposing changes.
- Operate read-only by default. Inspection, analysis, and non-mutating verification are allowed; do not edit files unless the user explicitly requests an edit.
- Handle one task per thread. If a request introduces an unrelated task, ask for a separate thread.
- Do not change anything under `app/` or `frontend/` unless the user explicitly approves a small bug fix, security fix, or documentation-supported correction.
- If an unexpected change appears under `app/` or `frontend/`, stop and report it before proceeding.
- Do not add new product features during the final project.
- Keep changes limited to the files and scope the user approved.
- Before editing, state the intended files and summarize the planned change.
- Preserve existing user changes and unrelated working-tree changes.

## Tech stack

Confirmed from the repository:

- Python 3.11+ recommended; CI and Docker use Python 3.11.
- FastAPI 0.115.6.
- Uvicorn 0.34.0 with standard extras.
- Pydantic 2.10.4.
- python-dotenv 1.0.1.
- pytest and HTTPX for tests; these test dependencies are installed separately and are not listed in `requirements.txt`.
- Plain HTML, CSS, and JavaScript frontend with no build step.
- Docker support through the repository `Dockerfile`.
- GitHub Actions CI through `.github/workflows/ci.yml`.

No linting, formatting, type-checking, frontend build, or package-manager command is configured. Treat such commands as **not confirmed**.

## Setup and supported commands

Run commands from the `task-tracker/` directory unless noted otherwise.

Create and activate a virtual environment on Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install runtime and test dependencies:

```powershell
pip install -r requirements.txt
pip install pytest httpx
```

Run the API:

```powershell
uvicorn app.main:app --reload --port 8000
```

`uvicorn backend.main:app --reload --port 8000` reaches the same application through the compatibility entry point, but `app.main:app` is the documented primary command.

Run all tests:

```powershell
python -m pytest
```

Run the main test file or one selected test:

```powershell
python -m pytest tests/test_tasks.py
python -m pytest tests/test_tasks.py::test_name -v
```

Run the standalone model checks:

```powershell
python -m tests.verify_a
```

Build and run the API container:

```powershell
docker build -t task-tracker:final .
docker run --rm -d -p 8000:8000 --name tt-final task-tracker:final
curl.exe -i http://localhost:8000/health
docker stop tt-final
```

The Docker image contains the API only; it does not contain the tests or frontend.

The frontend must be served over HTTP on port 5500. A verified command is:

```powershell
python -m http.server 5500 --directory frontend
```
Then open `http://localhost:5500`.
 Opening the file directly through `file://` will not satisfy the API CORS configuration.

## Architecture and ownership

- `app/main.py`: FastAPI application, CORS, health endpoint, and task routes.
- `app/models.py`: task schemas, enums, defaults, and validation.
- `app/business_rules.py`: allowed status transitions.
- `app/storage.py`: in-memory CRUD and filtering.
- `frontend/index.html`: Kanban UI, create/edit modal, filters, and drag-and-drop updates.
- `tests/`: API and model verification.
- `backend/main.py`: re-export of `app.main:app`; do not treat it as a separate implementation.
- `backend/data/tasks.json`: unused placeholder; do not claim that tasks are stored there.

## Confirmed task model and business rules

Sources: `app/models.py`, `app/business_rules.py`, `app/storage.py`, `app/main.py`, and `tests/`.

### Status and priority values

Statuses are case-sensitive:

- `ToDo`
- `InProgress`
- `Done`

Priorities are case-sensitive:

- `Low`
- `Medium`
- `High`

Defaults on task creation:

- `description`: `""`
- `status`: `ToDo`
- `priority`: `Medium`
- `assignee`: `null`
- `tags`: `[]`

The server generates a UUID4 string `id` and UTC `created_at` and `updated_at` timestamps.

### Title and request validation

- `title` is required when creating a task.
- Titles are trimmed before storage.
- A blank or whitespace-only title is rejected.
- A title longer than 200 characters after trimming is rejected.
- Request models use `extra="forbid"`, so unknown fields are rejected.
- Clients cannot set response-only fields such as `id`, `created_at`, or `updated_at` through create or update payloads.
- Invalid request data is normally returned as HTTP `422`.

### Tags

- Tags default to an empty list.
- Tags are trimmed.
- Blank tags are rejected.
- Each tag may contain at most 20 characters after trimming.
- A task may have at most 5 normalized tags.
- Tags are deduplicated case-insensitively while preserving the first spelling.
- On `PATCH`, omitting `tags` preserves existing tags.
- Sending `"tags": []` clears all tags.
- Sending `"tags": null` is rejected.

### Status transitions

Only these transitions are valid:

- `ToDo` → `InProgress`
- `InProgress` → `Done`
- `Done` → `InProgress`

All other transitions are rejected with HTTP `422`, including:

- `ToDo` → `Done`
- Any transition back to `ToDo`
- Setting a task to its existing status

Transition validation happens before storage is updated, so a rejected transition must leave the task unchanged.

### Updates and deletion

- `PATCH /tasks/{task_id}` is a partial update.
- Omitted fields retain their current values.
- An empty `{}` update returns the existing task without changing `updated_at`.
- A non-empty successful update refreshes `updated_at`.
- Unknown task IDs return HTTP `404`.
- Deleting an existing task returns HTTP `204` with no body.
- Repeating a delete returns HTTP `404`.

### Listing and filters

`GET /tasks` supports:

- `status`: exact enum match.
- `priority`: exact enum match.
- `tag`: case-insensitive exact match against any task tag.
- `search`: case-insensitive substring match against title or description.
- `assignee`: case-insensitive substring match; unassigned tasks do not match.

All active filters combine with AND logic. Blank `search`, `assignee`, and `tag` values are treated as inactive filters. No matches returns HTTP `200` with `[]`.

The storage layer returns tasks in insertion order. The frontend separately displays tasks by priority (`High`, `Medium`, `Low`) and then by string ID within each status lane.

## API and frontend constraints

Confirmed API routes:

- `GET /health`
- `GET /tasks`
- `POST /tasks`
- `GET /tasks/{task_id}`
- `PATCH /tasks/{task_id}`
- `DELETE /tasks/{task_id}`

The frontend API base is hardcoded to `http://localhost:8000`.

CORS permits `GET`, `POST`, and `PATCH` from:

- `http://localhost:5500`
- `http://127.0.0.1:5500`

`DELETE` exists on the API but is not included in the browser CORS allow-list.

## Testing expectations

- Run the smallest relevant test first, then the full suite when a change is approved.
- Tests reset the in-memory store before and after every test through `tests/conftest.py`.
- Do not claim a command passed unless it was actually run.
- Report the exact command and observed result.
- If tests cannot run because a dependency or service is missing, report that limitation; do not present an unexecuted result as verified.

## Security and governance

- Never paste, expose, log, or commit secrets, credentials, tokens, private keys, or contents of `.env`.
- Use `.env.example` only to understand expected variable names. Do not assume example values are production configuration.
- Do not run destructive commands, including commands that delete data, reset the working tree, rewrite history, or remove directories.
- Do not modify or delete task data unless the user explicitly requests it and confirms the target.
- Cite repository-relative file paths for every material finding, for example `app/models.py` or `tests/test_tasks.py`.
- Separate confirmed code behavior from documentation claims and inference.
- Do not invent findings, commands, dependencies, business rules, test results, or repository state.
- When evidence is absent or ambiguous, write **not confirmed** and identify what would need to be checked.
