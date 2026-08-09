# User Stories

## Feature 1: Tags / Labels

### Story 1 — Create a task with tags

As a team member, I want to add tags when creating a task so that I can categorize related work.

#### Acceptance criteria

- A task can be created without tags.
- A task can be created with up to five tags.
- Leading and trailing whitespace is removed from each tag.
- Empty or whitespace-only tags are rejected.
- Each tag is limited to 20 characters.
- Valid tags are returned in the created task response.

### Story 2 — Update or remove task tags

As a team member, I want to update or remove a task's tags so that its categories remain accurate.

#### Acceptance criteria

- Existing tags can be replaced with a new list.
- Sending an empty tag list removes all tags.
- Updating another field without sending `tags` preserves the existing tags.
- Invalid tags are rejected.
- The updated task response contains the current tags.

### Story 3 — View and filter tasks by tag

As a team member, I want to see tags on task cards and filter tasks by tag so that I can find related work quickly.

#### Acceptance criteria

- Tags are displayed on task cards.
- Tag filtering is case-insensitive.
- Only tasks containing the selected tag are returned.
- No matches return `200 OK` with an empty list.
- Clearing the tag filter restores the full task list.


### Corrected AI Assumptions

During planning, the AI identified several behaviors that required clarification before implementation:

- The original pytest baseline was corrected from 15 tests to the actual 18 passing tests.
- Duplicate tags were explicitly defined as case-insensitive duplicates, while preserving the spelling of the first occurrence.
- The maximum of 5 tags was confirmed to apply after duplicate removal.
- Explicit `tags: null` was confirmed to return HTTP 422 rather than being treated as an empty list.
- Omitting `tags` during PATCH was confirmed to preserve existing tags.
- Sending `tags: []` was confirmed to intentionally remove all tags.
- The initial suggested test scope was reduced to a smaller focused set appropriate for the feature.


## Feature 2: Search + Combined Filters

### Story 1 — Search tasks by text

As a user, I want to search tasks by title or description so that I can quickly find tasks related to specific work.

#### Acceptance criteria

- The user can search tasks by title or description.
- Search is case-insensitive.
- Search supports partial text matches.
- Blank or whitespace-only search behaves as no filter.
- A search with no matching tasks returns `200 OK` with an empty list.

### Story 2 — Filter tasks by task properties

As a user, I want to filter tasks by status, priority, assignee, or tag so that I can narrow the board to relevant tasks.

#### Acceptance criteria

- The user can filter tasks by Status.
- The user can filter tasks by Priority.
- The user can filter tasks by Assignee.
- Assignee filtering is case-insensitive and supports partial matches.
- The user can filter tasks by Tag.
- Tag filtering preserves the existing case-insensitive exact-match behavior from Feature 1.
- Blank or whitespace-only Assignee values behave as no filter.
- Empty Status and Priority selections behave as no filter.
- Invalid Status or Priority values continue to be rejected by backend validation.

### Story 3 — Combine multiple filters

As a user, I want to combine search and filtering criteria so that I can narrow the task list more precisely.

#### Acceptance criteria

- Search, Status, Priority, Assignee, and Tag can be used individually or together.
- When multiple filters are active, a task must satisfy all active filters.
- A combination with no matching tasks returns `200 OK` with an empty list.
- Existing tag-filter behavior remains unchanged when combined with the new filters.

### Story 4 — Use filters without losing the Kanban board context

As a user, I want filtering to preserve the Kanban board structure so that I can understand filtered results by task status.

#### Acceptance criteria

- All Kanban columns remain visible while filters are active.
- A column with no matching tasks displays `No matches` while filtering.
- With no active filters, the existing `No tasks` empty state is preserved.
- The user can clear all filters with one Clear action and restore the full board.
- Active filters remain applied during normal board refreshes.
- Existing task creation, editing, drag-and-drop, and status-transition behavior remain unchanged.

### Corrected AI Assumptions

During planning, the AI made or proposed several points that were reviewed and corrected or clarified before implementation:

- The AI described the focused test set as 9 tests even though it had actually listed 10. The count was corrected to 10.
- The AI initially described the new `get_all_tasks` parameters as keyword-only. This was corrected because the existing function signature uses ordinary parameters with default values.
- Search behavior was explicitly defined as case-insensitive substring matching across title and description.
- Assignee filtering was explicitly defined as case-insensitive substring matching.
- Tag filtering was deliberately kept as the existing case-insensitive exact-match behavior rather than changing it to substring matching.
- Empty Status and Priority selections were required to be omitted from frontend query strings rather than sent as blank enum values.
- Backend implementation and verification were completed before frontend implementation to keep the work incremental and easier to review.