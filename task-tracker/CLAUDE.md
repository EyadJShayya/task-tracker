# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A learning-project task tracker: a **FastAPI + Pydantic** REST API plus a single-file static **Kanban board** frontend (`frontend/index.html`, no build step). Tasks live in an **in-memory dictionary** — all data is lost on server restart.

## Commands

Activate the venv first (`venv\Scripts\Activate.ps1` on Windows, `source venv/bin/activate` on Linux/macOS) or invoke `venv\Scripts\python.exe` directly.

```bash
# Run the backend (from the task-tracker/ root)
uvicorn app.main:app --reload --port 8000

# Run the full test suite (37 tests)
python -m pytest

# Run a single test file / test
python -m pytest tests/test_tasks.py
python -m pytest tests/test_tasks.py::test_name -v

# Standalone print-based model checks (predates the pytest suite; every line should print PASS)
python -m tests.verify_a
```

Test deps (`pytest`, `httpx`) are **not** in `requirements.txt` — install separately: `pip install pytest httpx`. `httpx` is required by `fastapi.testclient.TestClient`.

There is no lint/format command configured in this repo.

### Frontend

`frontend/index.html` must be served over HTTP on **port 5500** (e.g. VS Code Live Server) — the API's CORS allow-list only contains `http://localhost:5500` and `http://127.0.0.1:5500`. Opening the file via `file://` gives a `null` origin and every API call will be blocked by the browser. The board's API base is hardcoded to `http://localhost:8000`.

## Architecture

The real application lives in `app/`, structured as four layers:

| Layer | File | Responsibility |
|---|---|---|
| HTTP | `app/main.py` | Parse the request, call storage (and the transition rule on status changes), map the result to a status code. |
| Rules | `app/business_rules.py` | Decide whether a status change is allowed. Raises `422` when it is not. |
| Contract | `app/models.py` | Define and validate the shape of data (`TaskCreate`/`TaskUpdate`/`TaskResponse`), including tag normalization. Invalid input is rejected before a route runs. |
| Data | `app/storage.py` | Owns the task dict and all filtering logic. Returns `None`/`False` for "not found" — it knows nothing about HTTP. |

`backend/` is a thin, mostly-empty scaffold: `backend/main.py` just re-exports `app.main:app` as an ASGI entry point, and `backend/routes/`, `backend/services/`, `backend/storage/` are placeholder packages with no code — `uvicorn backend.main:app` and `uvicorn app.main:app` start the same application. Don't add logic under `backend/` unless asked to migrate the app there; the live code is `app/`.

### Key behaviors to preserve when touching this code

- **Status transitions** (`app/business_rules.py`): only `ToDo→InProgress`, `InProgress→Done`, `Done→InProgress` are valid. Same→same is explicitly invalid, not a no-op. This is checked in `app/main.py`'s `update_task` *before* calling `storage.update_task`, so a rejected transition leaves the task unchanged.
- **Tags** (`normalize_tags` in `app/models.py`): trimmed, blank tags rejected, max 5 tags of max 20 chars each, case-insensitive de-dup keeping first spelling. On `PATCH`, omitting `tags` preserves existing tags, `tags: []` clears them, `tags: null` is rejected (`TaskUpdate.validate_tags`) rather than treated as "no change."
- **Filtering** (`app/storage.get_all_tasks`): `search` and `assignee` are case-insensitive substring matches; `tag` is case-insensitive exact match against any one tag; `status`/`priority` are exact enum matches. All filters combine with AND. Blank `search`/`assignee`/`tag` values mean "not filtering," not "match nothing."
- **Models use `extra="forbid"`** everywhere — unknown JSON fields (e.g. a client trying to set `id` or `created_at`) are rejected with `422`. Keep this when adding fields.
- **CORS**: only `GET`, `POST`, `PATCH` are allowed cross-origin from the two port-5500 origins. `DELETE` works via the API directly but is intentionally not callable from the browser frontend — don't add it to `allow_methods` without checking whether that's actually wanted.
- Tests reset the in-memory store before and after every test via the autouse `_reset_storage` fixture in `tests/conftest.py` (calls `app.storage._reset()`). Any new storage state should be cleared there too.

## Documentation

Mid-course project deliverables (user stories, ADRs, prompt log, verification records, reflection) live under `docs/midcourse/` — check there for the rationale behind the tags and search/filter features before changing their behavior.
