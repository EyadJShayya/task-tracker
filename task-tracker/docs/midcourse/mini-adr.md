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
- `GET /tasks?tag=...` performs case-insensitive exact-match tag filtering.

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



## Feature 2: Search + Combined Filters

### Context

The second mid-course feature extends the existing Task Tracker filtering capabilities.

Before this feature, `GET /tasks` already supported filtering by status, priority, and tag. Feature 1 also added a frontend tag filter.

Feature 2 needed to add:

- text search across task title and description
- assignee filtering
- combined filtering across Search, Status, Priority, Assignee, and Tag
- a compact frontend interface for applying and clearing filters
- clear no-match states while keeping all Kanban columns visible

### Decision

The existing `GET /tasks` endpoint is extended rather than creating a separate search endpoint.

Backend filtering behavior:

- Search performs case-insensitive substring matching across title and description.
- Assignee performs case-insensitive substring matching.
- Status remains an exact enum filter.
- Priority remains an exact enum filter.
- Tag retains the case-insensitive exact-match behavior introduced in Feature 1.
- Active filters are applied together using AND logic.
- Blank Search and Assignee values behave as no filter.
- Requests with no matching tasks return `200` with an empty list.
- Existing FastAPI validation continues to handle invalid Status and Priority values.

Frontend behavior:

- The existing Feature 1 tag filter bar is extended instead of creating a second filter interface.
- Search, Status, Priority, Assignee, and Tag are available in one compact filter bar.
- One Filter action applies all active filters.
- One Clear action resets all filters and restores the full board.
- Only non-empty filter values are included in requests.
- Empty Status and Priority values are omitted so they do not trigger enum validation errors.
- All Kanban columns remain visible while filtering.
- Empty lanes display `No matches` when filters are active.
- Active filters remain applied during normal board refreshes.

### Alternatives Considered

Claude suggested or discussed implementation choices including:

- Creating a separate search endpoint.
- Performing filtering in the frontend after loading all tasks.
- Creating a second filter/search interface instead of extending the existing tag filter bar.
- Using live search or debounced requests.
- Refactoring the different filter types into shared filtering abstractions.

### Rejected Alternatives

- A separate search endpoint was rejected because the existing `GET /tasks` endpoint already supports filtering and can naturally be extended.
- Client-side filtering was rejected so filtering behavior remains centralized in the backend.
- A second filter interface was rejected because extending the existing filter bar provides a simpler UI.
- Live search and debouncing were rejected as unnecessary complexity for the project scope.
- Broader filtering refactors were rejected to avoid changing working Feature 1 behavior unnecessarily.
- Tag filtering was not changed to substring matching because Feature 1 established case-insensitive exact-match semantics.
- Drag-and-drop and status-transition logic were deliberately left unchanged.
- No new libraries or frameworks were introduced.

### Rationale

Extending the existing task-list endpoint keeps search and filtering within the project's current architecture and avoids introducing an unnecessary API resource.

Applying filters sequentially provides straightforward AND behavior while preserving the existing Status, Priority, and Tag implementations.

Extending the existing frontend filter bar similarly minimizes UI changes and allows all filtering controls to share the same request and refresh flow.

The implementation was completed incrementally: the backend was planned, reviewed, corrected, implemented, and independently verified before frontend work began. Automated tests, manual API checks, browser verification, and a Break Test were then used to confirm the final behavior.