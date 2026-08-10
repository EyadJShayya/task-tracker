# ---- Stage 1: build dependencies into a self-contained venv ----
FROM python:3.11-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copied on its own so this layer is cached until requirements.txt changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---- Stage 2: runtime ----
FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

# Non-root user; no password, no interactive shell.
RUN useradd --create-home --shell /usr/sbin/nologin --uid 1000 app

WORKDIR /app

# Installed packages only — no pip cache, no build scratch.
COPY --from=builder /opt/venv /opt/venv

# The API package is all the runtime needs: no tests, docs, frontend, or backend/ scaffold.
COPY app/ ./app/

EXPOSE 8000

USER app

# Uses the stdlib rather than adding curl/wget just for this check.
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health').read()"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
