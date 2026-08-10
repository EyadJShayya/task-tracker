# Technical Decision Notes

Decision notes for the Task Tracker. Each note records a decision that was already made and is visible in the code, along with what was considered instead and what it costs.

---

# Dockerfile Design

**Project:** Task Tracker (AI-Assisted Coding, Module 4)
**Status:** Draft
**Scope:** `Dockerfile`, `.dockerignore` — how the API is packaged into an image
**Date:** 2026-08-11

---

## 1. Context

The Task Tracker is a learning project: a FastAPI + Pydantic REST API (`app/`) with a single-file static Kanban frontend (`frontend/index.html`) and an in-memory dictionary store (`app/storage.py`). All task data is lost when the process restarts. There is no database, no authentication, and no deployment target — the image is run locally with `docker run --rm -p 8000:8000 task-tracker`.

Before containerization, the only way to run the API was the documented venv path: create a virtualenv, `pip install -r requirements.txt`, copy `.env.example` to `.env`, then `uvicorn app.main:app --reload --port 8000`. That works but is host-dependent (the README carries separate PowerShell and bash instructions for every step) and requires a matching Python on the machine.

Constraints that shaped the design:

- The runtime dependency set is small and pinned in `requirements.txt` (`fastapi`, `uvicorn[standard]`, `pydantic`, `python-dotenv`). Test dependencies (`pytest`, `httpx`) are deliberately *not* in that file.
- Configuration is minimal: `app/main.py` calls `load_dotenv()` and reads a single `APP_ENV` variable (defaulting to `development`). The port is a uvicorn CLI argument, not an environment variable.
- The frontend is served separately on port 5500 and the CORS allow-list in `app/main.py` is hardcoded to `http://localhost:5500` and `http://127.0.0.1:5500`, so the container must publish the API on host port 8000 for the existing board to keep working unchanged.
- CI (`.github/workflows/ci.yml`) installs dependencies directly on `ubuntu-latest` with Python 3.11 and runs `pytest -v`. It does not build or use the image.

The decision to record: what the image contains, how it is built, and who it runs as.

---

## 2. Decision

The API is packaged as a **two-stage `python:3.11-slim` image that contains the application package and its runtime dependencies, and nothing else**.

Concretely:

- **Stage 1 (`builder`)** creates a virtualenv at `/opt/venv`, copies `requirements.txt` on its own, and installs into that venv. Copying the requirements file before any source guarantees the dependency layer is cached and only re-installed when `requirements.txt` changes.
- **Stage 2 (`runtime`)** starts from a fresh `python:3.11-slim`, copies `/opt/venv` from the builder, and puts it on `PATH`. No pip cache and no build scratch reach the final image (`PIP_NO_CACHE_DIR=1` in the builder, plus `--no-cache-dir`).
- **Only `app/` is copied into the runtime stage.** Tests, `docs/`, `frontend/`, and the empty `backend/` scaffold are excluded — both by not being copied and by being listed in `.dockerignore`.
- The container runs as a **non-root user `app` (uid 1000)** with `--shell /usr/sbin/nologin` and no password.
- A **`HEALTHCHECK`** polls `GET /health` every 30s using `urllib.request` from the standard library, so no `curl` or `wget` is installed purely for the check.
- The entrypoint is `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]` — exec form, bound to `0.0.0.0` so the published port is reachable from the host, with `EXPOSE 8000` as documentation of that contract.
- `.dockerignore` excludes `.env` and `.env.*` from the build context entirely, alongside VCS, venvs, caches, build artifacts, and editor cruft.
- The Python version is pinned to `3.11` to match the version CI already tests against.

---

## 3. Alternatives Considered

**A. Single-stage build (`FROM python:3.11-slim`, `COPY . .`, `pip install`).**
Fewer lines and easier to read. Rejected because the pip download cache and the whole repository — tests, docs, the frontend, the `backend/` placeholder tree — would end up in the shipped image, and because `COPY . .` makes the image contents depend entirely on `.dockerignore` being exhaustive.

**B. `python:3.11` (full) or `python:3.11-alpine` as the base.**
The full image was rejected as unnecessarily large for a four-dependency app. Alpine was rejected because musl-based wheels are less reliably prebuilt, which risks a source compile of `uvicorn[standard]`'s extras and a slower, more fragile build [VERIFY — this was reasoned about rather than measured for this specific dependency set].

**C. Installing into the system site-packages instead of a `/opt/venv` virtualenv.**
Simpler, and arguably the venv is redundant inside an already-isolated container. The venv was kept because it makes the stage-2 copy a single self-contained directory (`COPY --from=builder /opt/venv /opt/venv`) rather than several paths whose locations depend on the base image layout.

**D. Running as root.**
The default, and it works. Rejected because dropping to a non-root user is a one-line change with no cost to this project, and because running as root inside the container was not something worth carrying just to save a `useradd`.

**E. Adding `curl` for the health check.**
Rejected: it adds a package and its dependencies to the runtime image to make one HTTP request that the standard library already covers.

**F. `docker-compose.yml` for the API plus a static server for the frontend.**
Deferred, not rejected on principle. The board is a single static file that developers already serve with Live Server on port 5500; a compose file would add a second service and another moving part to explain for no behavior change.

**G. Building the image in CI.**
Considered and not done. CI currently only runs the pytest suite, so a broken Dockerfile is not caught by the pipeline (see Open Questions).

**H. Baking the frontend into the image and serving it from FastAPI via `StaticFiles`.**
Rejected for this module: it would make the frontend same-origin, which changes the CORS story the project has deliberately documented and tested against.

---

## 4. Trade-offs

**DRAFT - REWRITE IN MY OWN WORDS**

- **Smaller, cleaner image vs. a harder-to-read Dockerfile.** Two stages and a copied venv are more machinery than a beginner-friendly single stage. The payoff is that everything in the final image is either the base OS, an installed dependency, or `app/`.
- **Excluding tests vs. testability inside the container.** Because `tests/` never enters the image, `python -m pytest` cannot be run inside a running container — the suite has to run on the host or in CI. That is a real loss of a convenient "does this exact artifact pass?" check, traded for an image that carries only what it runs.
- **Non-root user vs. debugging friction.** `app` has no interactive shell, so `docker exec` for poking around is more awkward than it would be as root [VERIFY — the exact behavior of `docker exec -it ... sh` under a `nologin` shell has not been tried here]. For a container that only ever runs uvicorn, that seems like the right side of the trade.
- **Layer caching vs. build-order rigidity.** Copying `requirements.txt` before `app/` makes source-only edits rebuild fast, but it means the Dockerfile's line order is load-bearing and easy to break by "tidying" the COPYs together.
- **Pinning `python:3.11-slim` vs. floating.** Pinning the minor version matches CI and avoids surprise breakage on a new Python release; it also means the base is only updated when someone deliberately edits the file. The tag itself still floats on patches and security updates.
- **A healthy container does not mean healthy data.** `GET /health` in `app/main.py` does not touch storage — it returns a literal `"ok"` and a fresh timestamp. So `docker ps` reporting `healthy` says the process is accepting requests, nothing more. Given the store is an in-memory dict, there is arguably nothing deeper to check.
- **The image inherits the app's ephemerality.** Nothing about containerizing changes the fact that every restart empties the task store. The container makes that more visible, because `--rm` and restarts are cheap and frequent.
- **Excluding `.env` from the build context vs. configuration convenience.** `load_dotenv()` finds no `.env` inside the image, so `APP_ENV` falls back to `development` unless passed with `-e` [VERIFY — not exercised; the value is read but does not currently branch any behavior in `app/`]. Keeping secrets out of the context is worth the small loss of convenience, even for a project with no real secrets yet.

*I would do this differently by...*

---

## 5. Consequences

**What this enables now**

- The API can be run on any machine with Docker using two commands, with no Python, venv, or `.env` on the host — the README documents this as an alternative to the venv path.
- The existing frontend keeps working unchanged: the container publishes 8000, the board's hardcoded `http://localhost:8000` base and the port-5500 CORS allow-list in `app/main.py` are unaffected.
- `/docs` (Swagger UI) is available from the container exactly as it is under plain uvicorn.
- Dependency-only rebuilds are cheap; source edits rebuild only the final `COPY app/ ./app/` layer and below.

**What this constrains**

- The Dockerfile's `COPY app/ ./app/` hardcodes the assumption from `CLAUDE.md` that the live code lives in `app/`. If logic is ever migrated into `backend/`, the Dockerfile (and `.dockerignore`, which currently excludes `backend/`) must change with it, or the image will silently ship an incomplete application.
- Any new runtime dependency must go into `requirements.txt` to exist in the image; adding an import without it produces an ImportError that neither the venv workflow nor CI would necessarily surface first [VERIFY — depends on what is already installed in the developer's venv].
- Nothing verifies the image automatically. A change that breaks the build or the health check is only caught when someone builds it by hand.
- The image is a run-the-API artifact, not a deployment artifact. There is no registry, no tagging scheme, no orchestration, and no attempt at production hardening beyond the non-root user; treating it as deployable would be reading more into it than exists.

---

## 6. Open Questions

**DRAFT - REWRITE IN MY OWN WORDS**

- Should CI build the image (and perhaps run the container and hit `/health`) so a broken Dockerfile fails the pipeline the way a broken test does? Right now the workflow's only gate is `pytest -v`.
- Is there a way to keep the image lean and still run the suite against the exact built artifact — a separate test stage in the same Dockerfile that CI targets, without shipping tests in the runtime stage?
- Should the CORS allow-list and the frontend's API base become configuration (env vars) rather than hardcoded values, now that the API's host and port are a container-level concern? [VERIFY — would require changes in `app/main.py` and `frontend/index.html`, and would alter behavior the tests and docs currently assume.]
- Does `APP_ENV` need to be passed into the container at all, given nothing in `app/` currently branches on it? If it stays decorative, is it worth documenting as such rather than implying it does something?
- Is pinning to `python:3.11-slim` the right policy, or should the base version be driven from a single place shared with `.github/workflows/ci.yml` so the two cannot drift?
- Should the health check reach further than `/health` — for example, listing tasks — or is a process-liveness check exactly right for a service whose entire state is a dictionary that is meant to be empty on start?
- Is a `docker-compose.yml` worth adding to serve the frontend on 5500 alongside the API, or does that duplicate what Live Server already does well enough for this project?
- Should `frontend/` be excluded from the image at all, or is there a future where FastAPI serves it and the CORS configuration goes away entirely?
