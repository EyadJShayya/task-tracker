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

### Corrected AI assumption

To be completed after reviewing the AI planning response.