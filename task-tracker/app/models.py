from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_TAGS = 5
MAX_TAG_LENGTH = 20


class TaskStatus(str, Enum):
    TODO = "ToDo"
    IN_PROGRESS = "InProgress"
    DONE = "Done"


class TaskPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


def normalize_tags(values: list[str]) -> list[str]:
    """Trim, validate and de-duplicate tags, keeping the first spelling seen.

    Args:
        values: The raw tag strings from the request body.

    Returns:
        list[str]: The trimmed tags in their original order, with
            case-insensitive duplicates dropped — the first spelling wins, so
            ``["Backend", "backend"]`` becomes ``["Backend"]``.

    Raises:
        ValueError: When a tag is blank or whitespace-only, when a tag exceeds
            ``MAX_TAG_LENGTH`` (20) characters after trimming, or when more
            than ``MAX_TAGS`` (5) tags remain after de-duplication. Pydantic
            surfaces this as a ``422`` for the request.
    """
    normalized: list[str] = []
    seen: set[str] = set()
    for value in values:
        stripped = value.strip()
        if not stripped:
            raise ValueError("tags must not be blank")
        if len(stripped) > MAX_TAG_LENGTH:
            raise ValueError(f"each tag must be at most {MAX_TAG_LENGTH} characters")
        lowered = stripped.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        normalized.append(stripped)
    if len(normalized) > MAX_TAGS:
        raise ValueError(f"a task must have at most {MAX_TAGS} tags")
    return normalized


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    description: Optional[str] = ""
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee: Optional[str] = None
    tags: list[str] = Field(default_factory=list)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        """Trim the title and reject blank or over-long values.

        Args:
            value: The raw title from the request body.

        Returns:
            str: The trimmed title, which is what gets stored.

        Raises:
            ValueError: When the title is empty after trimming, or longer than
                200 characters after trimming.
        """
        stripped = value.strip()
        if not stripped:
            raise ValueError("title must not be blank")
        if len(stripped) > 200:
            raise ValueError("title must be at most 200 characters")
        return stripped

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str]) -> list[str]:
        """Normalize the submitted tag list.

        Args:
            value: The raw tag list. Defaults to ``[]`` when the field is
                omitted, in which case Pydantic does not run this validator.

        Returns:
            list[str]: The normalized tags from :func:`normalize_tags`.

        Raises:
            ValueError: Propagated from :func:`normalize_tags` for a blank tag,
                an over-long tag, or too many tags.
        """
        return normalize_tags(value)


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    assignee: Optional[str] = None
    # Optional so an omitted `tags` preserves the stored ones; an explicit
    # `tags: null` is rejected by the validator below rather than silently
    # clearing them (send `[]` for that).
    tags: Optional[list[str]] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: Optional[str]) -> Optional[str]:
        """Trim a submitted title, passing ``None`` through untouched.

        Args:
            value: The raw title, or ``None`` when the client sent
                ``title: null`` explicitly. An omitted ``title`` keeps the
                field default and is not passed through this validator.

        Returns:
            Optional[str]: The trimmed title, or ``None`` unchanged.

        Raises:
            ValueError: When a title was sent and is empty after trimming, or
                longer than 200 characters after trimming.
        """
        if value is None:
            return value
        stripped = value.strip()
        if not stripped:
            raise ValueError("title must not be blank")
        if len(stripped) > 200:
            raise ValueError("title must be at most 200 characters")
        return stripped

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: Optional[list[str]]) -> list[str]:
        """Normalize a submitted tag list, rejecting an explicit ``null``.

        Args:
            value: The raw tag list, or ``None`` when the client sent
                ``tags: null``. Omitting ``tags`` altogether keeps the field
                default and does not reach this validator, which is how an
                omitted ``tags`` ends up preserving the stored tags.

        Returns:
            list[str]: The normalized tags from :func:`normalize_tags`. An
                empty list is allowed and means "clear the tags".

        Raises:
            ValueError: When ``value`` is ``None``, or propagated from
                :func:`normalize_tags` for a blank tag, an over-long tag, or
                too many tags.
        """
        if value is None:
            raise ValueError("tags must not be null; send [] to clear them")
        return normalize_tags(value)


class TaskResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    assignee: Optional[str]
    tags: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
