# Mini Architecture Decision Record (ADR)

## Feature 1: Tags / Labels

### Context

The first mid-course feature adds task tags/labels to the existing Task Tracker while keeping the implementation small and consistent with the current architecture.

The feature needed to support:

- optional tags on tasks
- tag validation
- tag updates and removal
- tag display in the frontend
- filtering tasks by tag

### Decision

Tags are stored directly on each task as a list of strings.

The implementation reuses the existing task endpoints and existing frontend structure.

Backend behavior:

- Tags default to an empty list.
- Tags are trimmed before storage.
- Blank tags are rejected.
- Each task can have at most 5 tags.
- Each tag can be at most 20 characters.
- Duplicate tags are removed case-insensitively while preserving the first spelling.
- Omitting `tags` during PATCH preserves the existing tags.
- Sending `tags: []` removes all tags.
- Sending `tags: null` is rejected with HTTP 422.
- `GET /tasks?tag=...` performs case-insensitive tag filtering.

Frontend behavior:

- Tags are entered as comma-separated text in the existing create/edit modal.
- Existing tags are populated when editing a task.
- An empty Tags field sends `tags: []`.
- Blank entries between commas are not silently removed; the backend remains the source of truth for validation.
- Tags are displayed as simple non-clickable chips.
- A small tag filter uses the existing backend filter endpoint.
- The active tag filter remains applied after board refreshes.
- Existing drag-and-drop and status-transition logic was left unchanged.

### Alternatives Considered

Claude suggested or discussed several possible alternatives during planning:

- Creating a separate Tag model and dedicated tag endpoints.
- Storing tags as a comma-separated string.
- Performing client-side tag de-duplication and blank-value cleanup.
- Adding clickable tag chips.
- Adding tag colors or autocomplete.

### Rejected Alternatives

- A separate Tag model and dedicated endpoints were rejected because they would add unnecessary complexity for a small scoped feature.
- Comma-separated backend storage was rejected because a list of strings provides clearer validation and API behavior.
- Client-side de-duplication was rejected so the backend remains the source of truth.
- Silently removing blank tag entries in the frontend was rejected because invalid input should reach the backend and return the existing 422 validation error.
- Clickable tag chips, tag colors, and autocomplete were rejected as out of scope.
- No database changes, authentication, new libraries, or unrelated refactors were introduced.

### Rationale

This approach keeps the implementation small, testable, and aligned with the existing architecture. It reuses the existing request/update flow, storage layer, GET filtering pattern, modal, card rendering, and board refresh behavior rather than introducing new resources or frameworks.

It also supports the course workflow well because the feature was implemented incrementally, reviewed before acceptance, verified with automated tests and manual checks, and protected with a Break Test.