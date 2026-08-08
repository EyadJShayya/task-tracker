from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from app.models import TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate

_tasks: dict[str, TaskResponse] = {}


def add_task(payload: TaskCreate) -> TaskResponse:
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
    return _tasks.get(task_id)


def update_task(task_id: str, payload: TaskUpdate) -> Optional[TaskResponse]:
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
    if task_id not in _tasks:
        return False
    del _tasks[task_id]
    return True


def _reset() -> None:
    _tasks.clear()
