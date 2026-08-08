# Verification

## Baseline Check

Branch: `mid-course-project`

### Automated tests

Command:

```text
pytest -v
```

**Result**

- 18 tests collected.
- 18 tests passed.
- 0 tests failed.
- Baseline test suite completed successfully before implementing the mid-course features.

### Manual Browser Verification

Verified before implementing Feature 1:

- Backend started successfully.
- Frontend loaded successfully.
- Existing tasks were displayed.
- Created new tasks successfully.
- Edited existing tasks successfully.
- Verified Save Changes functionality.
- Verified Cancel functionality.
- Verified updating Status.
- Verified updating Priority.
- Verified updating Assignee.
- Verified valid status transition: ToDo → InProgress.
- Verified valid status transition: InProgress → Done.
- Verified valid status transition: Done → InProgress.
- Verified invalid status transition: InProgress → ToDo (rejected as expected).
- Verified invalid status transition: Done → ToDo (rejected as expected).



## Feature 1 – Tags / Labels Backend Verification

### Automated Tests

Command:

```text
pytest -v
```
**Result**

- 27 tests collected.
- 27 tests passed.
- 0 tests failed.
- 18 existing tests continued to pass.

### Manual Backend Checks

Verified through FastAPI Swagger (`/docs`):

- Created a task with tags and received `201 Created`.
- Confirmed leading/trailing whitespace was trimmed from tags.
- Confirmed duplicate tags were removed case-insensitively.
- Updated an unrelated field with PATCH and confirmed existing tags were preserved.
- Sent `tags: []` with PATCH and confirmed all tags were removed.
- Sent a whitespace-only tag and confirmed the backend returned `422`.
- Filtered tasks with `tag=bug` and confirmed tasks tagged `Bug` were returned, proving case-insensitive tag filtering.

**Result**

- All planned manual backend checks passed.
- Valid tag operations behaved as expected.
- Invalid tag input was rejected with the expected `422` response.
- Existing tags were preserved during unrelated updates.
- Case-insensitive tag filtering worked as expected.

### Regression Test After Frontend Implementation

Command:

```text
pytest -v
```
**Result**

- 27 tests collected.
- 27 tests passed.
- 0 tests failed.

### Frontend Manual Verification

Verified in the browser after implementing the Tags / Labels frontend:

- Created a task with `Bug, frontend` through the frontend and confirmed both tags appeared as chips on the task card.
- Edited an unrelated field and confirmed the existing tags were preserved.
- Cleared the Tags field and confirmed all tags were removed successfully.
- Entered `bug,   , frontend` and confirmed the task was rejected with the validation message `Value error, tags must not be blank`.
- Filtered using `bug` and confirmed tasks tagged `Bug` were returned, verifying case-insensitive filtering.
- Cleared the tag filter and confirmed all tasks were displayed again.
- Edited a task while the `bug` filter was active and confirmed the filter remained active after the board refreshed.
- Dragged tagged tasks through valid status transitions and confirmed their tags were preserved.
- Rechecked existing task movement behavior and confirmed valid transitions still worked.
- Confirmed the invalid `InProgress → ToDo` transition was still rejected.

**Result**

- All planned frontend manual checks passed.
- Tags could be created, displayed, preserved, removed, and filtered successfully.
- Backend validation errors were displayed correctly in the frontend.
- Existing drag-and-drop and status-transition behavior remained working as expected.

## Break Test – Feature 1: Tags / Labels

### Protected Behavior

Sending this PATCH payload:

```json
{
  "tags": []
}
```

must remove all existing tags from the task.

### Test Used

```text
test_patch_empty_tags_list_removes_all_tags
```

### Temporary Break

A temporary bug was introduced in `app/storage.py` so that an empty tag list was removed from the update payload instead of being applied.

This intentionally caused `tags: []` to preserve the existing tags instead of clearing them.

### Failure Verification

Command:

```text
pytest -v tests/test_tasks.py::test_patch_empty_tags_list_removes_all_tags
```

**Result**

- 1 test collected.
- 1 test failed as expected.
- The failure showed that the task still contained `["backend"]` instead of the expected empty list `[]`.

This confirmed that the test correctly detects a regression in the tag-clearing behavior.

### Restoration Verification

The temporary bug was removed and the original implementation was restored.

Command:

```text
pytest -v tests/test_tasks.py::test_patch_empty_tags_list_removes_all_tags
```

**Result**

- 1 test collected.
- 1 test passed.

### Full Regression Verification After Restore

Command:

```text
pytest -v
```

**Result**

- 27 tests collected.
- 27 tests passed.
- 0 tests failed.

The implementation was fully restored after the Break Test.