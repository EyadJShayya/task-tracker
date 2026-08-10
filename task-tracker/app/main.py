import os
from datetime import datetime, timezone
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from app import storage
from app.business_rules import validate_status_transition
from app.models import TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate

load_dotenv()

APP_ENV = os.getenv("APP_ENV", "development")

app = FastAPI(
    title="Task Tracker API",
    description="Module 1 learning project — in-memory Task Tracker.",
    version="0.1.0",
)

# Browser origins allowed to call this API. The static frontend is served
# separately (e.g. Live Server), so it is cross-origin and needs this.
# Note: localhost and 127.0.0.1 are distinct origins and both must be listed.
ALLOWED_ORIGINS = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    # PATCH is needed by the board's drag-and-drop status moves and by the edit
    # modal; POST by the create modal. Content-Type needs no entry here: it is
    # in Starlette's safelisted request headers.
    allow_methods=["GET", "POST", "PATCH"],
)


@app.get("/health")
def health() -> dict:
    """Report that the API process is up.

    Does not touch storage, so it says nothing about the task store.

    Returns:
        dict: ``status`` is always the literal ``"ok"``; ``timestamp`` is the
            current UTC time as an ISO-8601 string, generated per request.

    Example:
        ``GET /health`` -> ``200``::

            {"status": "ok", "timestamp": "2026-08-11T09:15:00.123456+00:00"}
    """
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/tasks", response_model=list[TaskResponse], tags=["tasks"])
def list_tasks(
    # Aliased so the query parameter stays `?status=` without shadowing the
    # `fastapi.status` module imported above.
    status_filter: Optional[TaskStatus] = Query(default=None, alias="status"),
    priority: Optional[TaskPriority] = Query(default=None),
    tag: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    assignee: Optional[str] = Query(default=None),
) -> list[TaskResponse]:
    """List tasks, optionally narrowed by one or more filters.

    Filtering is delegated to :func:`app.storage.get_all_tasks`, where every
    supplied filter combines with AND. ``status`` and ``priority`` are exact
    enum matches; ``tag`` is a case-insensitive exact match against any one of
    a task's tags; ``search`` and ``assignee`` are case-insensitive substring
    matches, with ``search`` covering both title and description. A blank or
    whitespace-only ``tag``, ``search`` or ``assignee`` means "do not filter on
    this field", not "match nothing".

    Args:
        status_filter: Exact status to match. Bound to the ``?status=`` query
            parameter through an alias so it does not shadow the imported
            ``fastapi.status`` module.
        priority: Exact priority to match.
        tag: Tag to match case-insensitively against a task's tags.
        search: Substring to look for in the title or description.
        assignee: Substring to look for in the assignee. Tasks with no
            assignee never match this filter.

    Returns:
        list[TaskResponse]: Matching tasks, in the order they were created. An
            empty list when nothing matches — that is a ``200``, not a ``404``.

    Raises:
        fastapi.exceptions.RequestValidationError: ``422``, raised by FastAPI
            before this function runs, when ``status`` or ``priority`` is not
            one of the enum values.

    Example:
        ``GET /tasks?status=InProgress&tag=backend&search=login`` -> ``200``::

            [
              {
                "id": "3f1c9b2e-...", "title": "Fix login", "description": "",
                "status": "InProgress", "priority": "High",
                "assignee": "eyad", "tags": ["backend"],
                "created_at": "2026-08-11T09:00:00+00:00",
                "updated_at": "2026-08-11T09:05:00+00:00"
              }
            ]
    """
    return storage.get_all_tasks(
        status=status_filter,
        priority=priority,
        tag=tag,
        search=search,
        assignee=assignee,
    )


@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(payload: TaskCreate) -> TaskResponse:
    """Create a task and store it.

    Args:
        payload: The validated request body. Only ``title`` is required;
            omitted fields fall back to ``description=""``, ``status="ToDo"``,
            ``priority="Medium"``, ``assignee=None`` and ``tags=[]``.

    Returns:
        TaskResponse: The stored task, with a server-generated uuid4 ``id`` and
            ``created_at``/``updated_at`` both set to the same UTC timestamp.

    Raises:
        fastapi.exceptions.RequestValidationError: ``422``, raised by FastAPI
            before this function runs, when the body is invalid — a blank or
            over-200-character title, a blank tag, a tag longer than 20
            characters, more than 5 tags, an unknown status or priority, or any
            field not declared on the model (``extra="forbid"``, so a client
            cannot supply ``id``, ``created_at`` or ``updated_at``).

    Example:
        ``POST /tasks`` with::

            {"title": "Fix login", "priority": "High",
             "tags": ["Backend", "backend"]}

        -> ``201`` (the duplicate tag is dropped, first spelling kept)::

            {"id": "3f1c9b2e-...", "title": "Fix login", "description": "",
             "status": "ToDo", "priority": "High", "assignee": null,
             "tags": ["Backend"],
             "created_at": "2026-08-11T09:00:00+00:00",
             "updated_at": "2026-08-11T09:00:00+00:00"}
    """
    return storage.add_task(payload)


@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def get_task(task_id: str) -> TaskResponse:
    """Fetch a single task by id.

    Args:
        task_id: Id of the task to fetch. Any string is accepted by the route;
            an id that is not in the store is simply a miss.

    Returns:
        TaskResponse: The stored task.

    Raises:
        HTTPException: ``404`` when no task has that id.

    Example:
        ``GET /tasks/3f1c9b2e-...`` -> ``200`` with the task object, or
        ``404``::

            {"detail": "Task with id 3f1c9b2e-... not found"}
    """
    task = storage.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found",
        )
    return task


@app.patch("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def update_task(task_id: str, payload: TaskUpdate) -> TaskResponse:
    """Partially update a task, enforcing the status transition rule.

    Only the fields present in the body are changed. When ``status`` is
    present, the task is loaded and the transition validated *before* storage
    is written, so a rejected transition leaves the task untouched. An empty
    body (``{}``) is accepted and returns the task unchanged, without bumping
    ``updated_at``.

    Args:
        task_id: Id of the task to update.
        payload: The validated partial body. Omitting ``tags`` preserves the
            stored tags, ``tags: []`` clears them, and ``tags: null`` is
            rejected rather than treated as "no change".

    Returns:
        TaskResponse: The task after the update. ``updated_at`` is refreshed to
            the current UTC time whenever at least one field was sent.

    Raises:
        HTTPException: ``404`` when no task has that id; ``422`` from
            :func:`app.business_rules.validate_status_transition` when the
            requested status change is not one of ``ToDo->InProgress``,
            ``InProgress->Done`` or ``Done->InProgress`` — a same-to-same
            change such as ``Done->Done`` is invalid, not a no-op.
        fastapi.exceptions.RequestValidationError: ``422``, raised by FastAPI
            before this function runs, for an invalid body — the same rules as
            ``POST /tasks``, plus ``tags: null``.

    Example:
        ``PATCH /tasks/3f1c9b2e-...`` with ``{"status": "InProgress"}`` on a
        ``ToDo`` task -> ``200`` with the updated task. Sending the same body
        again -> ``422``, with a detail naming both statuses and listing the
        allowed transitions.
    """
    if payload.status is not None:
        existing = storage.get_task_by_id(task_id)
        if existing is None:
            raise HTTPException(
                status_code=404,
                detail=f"Task with id {task_id} not found",
            )
        validate_status_transition(existing.status, payload.status)

    task = storage.update_task(task_id, payload)
    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found",
        )
    return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task(task_id: str) -> None:
    """Delete a task.

    Args:
        task_id: Id of the task to delete.

    Returns:
        None: The route is declared ``204 No Content``, so no body is sent.

    Raises:
        HTTPException: ``404`` when no task has that id, which is also what a
            repeated delete of the same id returns.

    Note:
        ``DELETE`` is deliberately absent from the CORS ``allow_methods`` list,
        so the port-5500 browser frontend cannot call this route. It stays
        reachable from non-browser clients and same-origin callers.

    Example:
        ``DELETE /tasks/3f1c9b2e-...`` -> ``204`` with an empty body.
    """
    deleted = storage.delete_task(task_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found",
        )
    return None