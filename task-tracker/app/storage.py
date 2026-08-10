from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from app.models import TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate

_tasks: dict[str, TaskResponse] = {}


def add_task(payload: TaskCreate) -> TaskResponse:
    """Build a task from a create payload and store it.

    ``description`` falls back to ``""`` when the payload's description is
    ``None`` or empty. ``created_at`` and ``updated_at`` are both set to the
    same UTC timestamp.

    Args:
        payload: The validated create payload.

    Returns:
        TaskResponse: The stored task, keyed in the module-level dict under its
            newly generated uuid4 ``id``.
    """
    now = datetime.now(timezone.utc)
    task_id = str(uuid4())
    task = TaskResponse(
        id=task_id,
        title=payload.title,
        description=payload.description or "",
        status=payload.status,
        priority=payload.priority,
        assignee=payload.assignee,
        tags=payload.tags,
        created_at=now,
        updated_at=now,
    )
    _tasks[task_id] = task
    return task


def get_all_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    tag: Optional[str] = None,
    search: Optional[str] = None,
    assignee: Optional[str] = None,
) -> list[TaskResponse]:
    """Return the stored tasks, narrowed by whichever filters are supplied.

    Every supplied filter is applied, so they combine with AND. ``None`` means
    a filter was not supplied; for ``tag``, ``search`` and ``assignee`` a blank
    or whitespace-only string is likewise treated as "not filtering" rather
    than "match nothing".

    Args:
        status: Exact status match when given.
        priority: Exact priority match when given.
        tag: Compared case-insensitively for equality against each of a task's
            tags; a task matches if any one of its tags matches.
        search: Case-insensitive substring, matched against the title or the
            description.
        assignee: Case-insensitive substring, matched against the assignee.
            Tasks whose assignee is ``None`` never match.

    Returns:
        list[TaskResponse]: A new list holding the matching tasks, in insertion
            order. The stored tasks themselves are neither copied nor modified.
    """
    tasks = list(_tasks.values())
    if status is not None:
        tasks = [task for task in tasks if task.status == status]
    if priority is not None:
        tasks = [task for task in tasks if task.priority == priority]
    # A blank `?tag=` is treated as no tag filter at all.
    wanted_tag = tag.strip().lower() if tag is not None else ""
    if wanted_tag:
        tasks = [
            task
            for task in tasks
            if any(existing.lower() == wanted_tag for existing in task.tags)
        ]
    # Like `?tag=`, a blank `?search=` / `?assignee=` means no filter at all.
    wanted_search = search.strip().lower() if search is not None else ""
    if wanted_search:
        tasks = [
            task
            for task in tasks
            if wanted_search in task.title.lower()
            or wanted_search in (task.description or "").lower()
        ]
    wanted_assignee = assignee.strip().lower() if assignee is not None else ""
    if wanted_assignee:
        # `assignee` is nullable, so unassigned tasks simply never match.
        tasks = [
            task
            for task in tasks
            if task.assignee is not None
            and wanted_assignee in task.assignee.lower()
        ]
    return tasks


def get_task_by_id(task_id: str) -> Optional[TaskResponse]:
    """Look up a single stored task by id.

    Args:
        task_id: The id to look up.

    Returns:
        Optional[TaskResponse]: The stored task, or ``None`` when the id is
            unknown. Mapping ``None`` to a ``404`` is the caller's job; this
            layer knows nothing about HTTP.
    """
    return _tasks.get(task_id)


def update_task(task_id: str, payload: TaskUpdate) -> Optional[TaskResponse]:
    """Apply a partial update to a stored task.

    Fields the client did not send are left as they are (``exclude_unset``).
    When nothing at all was sent, the stored task is returned untouched and
    ``updated_at`` is not bumped. Otherwise a copy carrying the sent fields and
    a fresh ``updated_at`` replaces the stored task.

    Status transition rules are *not* checked here —
    :func:`app.main.update_task` validates them before calling this function.

    Args:
        task_id: Id of the task to update.
        payload: The partial update to apply.

    Returns:
        Optional[TaskResponse]: The task after the update, or ``None`` when the
            id is unknown.

    """
    existing = _tasks.get(task_id)
    if existing is None:
        return None

    updates = payload.model_dump(exclude_unset=True)
    
    if not updates:
        return existing

    updated = existing.model_copy(
        update={**updates, "updated_at": datetime.now(timezone.utc)}
    )
    _tasks[task_id] = updated
    return updated


def delete_task(task_id: str) -> bool:
    """Remove a task from the store.

    Args:
        task_id: Id of the task to remove.

    Returns:
        bool: ``True`` when a task was removed, ``False`` when the id was
            unknown. The caller maps ``False`` to a ``404``.
    """
    if task_id not in _tasks:
        return False
    del _tasks[task_id]
    return True


def _reset() -> None:
    """Clear every stored task.

    Test-support hook: the autouse fixture in ``tests/conftest.py`` calls this
    before and after each test so the in-memory store does not leak between
    them.
    """
    _tasks.clear()
