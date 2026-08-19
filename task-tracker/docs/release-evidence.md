# Release Evidence

## Baseline

- Branch: `final-project`
- Date: 18 August 2026
- Local app run command:

```powershell
python -m uvicorn app.main:app --reload
```

- `/health` result: `HTTP/1.1 200 OK`
- Frontend check: Served `frontend/` with `python -m http.server 5500 --directory frontend` and opened `http://localhost:5500`. The Kanban board loaded successfully. I created a task, edited it, moved it through allowed statuses, and confirmed an invalid transition back to `ToDo` was rejected.
- Test command:

```powershell
python -m pytest
```

- Test result: `37 passed in 0.74s`

## CI evidence

- Workflow file: `.github/workflows/ci.yml`
- Latest verified green run: CI #5 on `master`, commit `f275d67` (`add AI Assisted Code Review and Technical Notes`)
- Test command used by CI: `pytest -v`
- Python version used by CI: `3.11`
- Shortcut check:
  - No `continue-on-error`
  - No `|| true`
  - `pytest` is not skipped
  - Python version is explicitly set
  - Runtime and test dependencies are installed before tests run

> Before final submission, this entry will be updated with the latest successful CI run on the `final-project` branch.

## Docker evidence

- Build command:

```powershell
docker build -t task-tracker:final .
```

- Build result: successful
- Run command:

```powershell
docker run --rm -d -p 8000:8000 --name tt-final task-tracker:final
```

- `/health` check:

```powershell
curl.exe -i http://localhost:8000/health
```

- Result: `HTTP/1.1 200 OK`
- Non-root check:

```powershell
docker inspect --format '{{.Config.User}}' tt-final
```

- Result: `app`
- No-baked-secrets check:

```powershell
docker exec tt-final sh -c "find /app -maxdepth 2 -name '.env*' -print"
```

- Result: no `.env` files were found inside `/app`.

## Documentation claim-vs-reality log

| Claim checked | Evidence used | Result | Change made, if any |
|---|---|---|---|
| The full pytest suite contains 37 tests and passes. | `python -m pytest` | Verified: 37 passed in 0.74s. | README final-project baseline updated. |
| Docker builds, runs as a non-root user, and `/health` returns HTTP 200. | Docker build, run, `curl.exe`, and `docker inspect` | Verified. | No Dockerfile change required. |
| `updated_at` is bumped on every successful update. | `app/storage.py` | Inaccurate: an empty update returns the existing task without changing `updated_at`. | README wording corrected to say it is bumped when a non-empty update is applied. |