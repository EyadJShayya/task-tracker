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


## Feature 2 – Search + Combined Filters

### Automated Backend Tests

After implementing the backend changes for Search + Combined Filters, the full pytest suite was run.

Command:

```text
pytest -v
```

**Result**

- 37 tests collected.
- 37 tests passed.
- 0 tests failed.

The suite includes 10 new focused tests for Feature 2 while retaining the existing Feature 1 and regression tests.

The new automated tests verify:

- Case-insensitive substring search by task title.
- Case-insensitive search by task description.
- Search with no matches returns `200` with an empty list.
- Case-insensitive substring filtering by assignee.
- Blank search behaves as no filter.
- Blank assignee behaves as no filter.
- Search, status, and priority filters combine using AND logic.
- Search, status, priority, assignee, and tag can all be combined.
- Combined filters with no matches return `200` with an empty list.
- Invalid status filter values return `422`.
- Existing tag filtering tests continue to pass unchanged.

### Manual Backend Checks

Verified through FastAPI Swagger (`/docs`):

- Created a `ToDo` task titled `Fix Login Bug` with priority `High`, assignee `Joe`, and tag `backend`; received `201 Created`.
- Created a `Done` task titled `Update Documentation` with priority `Low`, assignee `Sara`, and tag `docs`; received `201 Created`.
- Searched using `search=login` and received only `Fix Login Bug`, confirming case-insensitive substring search by title.
- Combined `search=login`, `status=ToDo`, `priority=High`, `assignee=Joe`, and `tag=backend` and received only the task satisfying all five conditions, confirming AND behavior across filters.
- Changed the combined priority filter from `High` to `Low` and received `200` with `[]`, confirming correct no-match behavior.
- Filtered using the assignee substring `Jo` and received the task assigned to `Joe`, confirming case-insensitive substring matching for assignee.

**Result**

- Search behavior worked as expected.
- Assignee filtering worked as expected.
- Multiple filters combined correctly using AND logic.
- No-match combinations returned `200` with an empty list.
- Existing tag filtering remained compatible with the new filters.
- Backend automated and manual verification passed before frontend implementation.

### Frontend Manual Verification

Verified in the browser after implementing Search + Combined Filters:

- Confirmed the filter bar displays Search, Status, Priority, Assignee, Tag, Filter, and Clear controls.
- Confirmed all three Kanban columns remain visible while filters are active.
- Searched by title using `login` and confirmed only matching tasks were shown.
- Confirmed empty filtered lanes display `No matches`.
- Filtered by Status and confirmed only tasks in the selected status matched.
- Filtered by Priority and confirmed only tasks with the selected priority matched.
- Filtered by Assignee using a partial value and confirmed case-insensitive substring matching worked.
- Filtered by Tag and confirmed case-insensitive exact-match behavior remained unchanged from Feature 1.
- Combined Search, Status, Priority, Assignee, and Tag filters and confirmed only tasks satisfying all active filters were returned.
- Tested multiple filter combinations and confirmed AND behavior remained correct.
- Added a new task with the tag `design` and confirmed it participated correctly in filtering.
- Confirmed that searching for `des` in the Tag field did not match `design`, which is expected because tag filtering uses exact matching rather than substring matching.
- Used Clear and confirmed all filter controls reset and the full board returned.
- Confirmed the existing board, cards, tags, assignees, priorities, and Edit controls continued to render correctly.

**Result**

- All planned frontend manual checks passed.
- Search and combined filters behaved as expected.
- Search and Assignee used case-insensitive substring matching.
- Tag filtering remained case-insensitive exact matching.
- Multiple active filters combined correctly using AND logic.
- No-match states displayed correctly without hiding Kanban columns.
- Existing Feature 1 tag behavior remained compatible with Feature 2.


### Break Test

A deliberate temporary bug was introduced to verify that the automated tests would detect a regression in the new search behavior.

The title-search implementation was temporarily changed from case-insensitive substring matching to exact matching.

The targeted test was then run:

```text
pytest -v tests/test_tasks.py::test_list_tasks_search_matches_title_case_insensitive_substring
```

**Broken-code result**

- 1 test collected.
- 1 test failed.
- The search for `login` returned no tasks instead of matching the title `Fix Login Bug`.
- The failure occurred at the assertion expecting one matching task.

The original substring-search implementation was then restored.

The same targeted test was run again:

```text
pytest -v tests/test_tasks.py::test_list_tasks_search_matches_title_case_insensitive_substring
```

**Restored-code result**

- 1 test collected.
- 1 test passed.
- 0 tests failed.

The complete regression suite was then run:

```text
pytest -v
```

**Final regression result**

- 37 tests collected.
- 37 tests passed.
- 0 tests failed.

**Result**

The Break Test demonstrated that the automated test protects the required case-insensitive substring-search behavior. The deliberately introduced regression was detected, and after restoring the correct implementation, both the targeted test and the complete test suite passed.


## Behavior Contract Before and After Refactor

The existing Task Tracker behavior was treated as a behavior contract that had to remain valid while the two mid-course features were added and refined.

### Before the feature work

Before implementing Feature 1, the existing application behavior was verified through the baseline test suite and manual browser checks:

- All 18 existing pytest tests passed.
- Existing task creation and editing worked.
- Existing Status, Priority, and Assignee behavior worked.
- Existing valid status transitions succeeded.
- Existing invalid status transitions were rejected as expected.
- The frontend loaded and displayed tasks correctly.

### After the feature work and focused refinements

After implementing and refining both features, the behavior contract was checked again:

- The complete regression suite passed with 37 tests.
- Existing task creation and editing continued to work.
- Existing Status, Priority, and Assignee behavior remained working.
- Existing status-transition rules remained unchanged.
- Existing drag-and-drop behavior remained working.
- Feature 1 tag behavior continued to work after Feature 2 was added.
- All Kanban columns continued to render correctly.
- No unrelated existing behavior was intentionally changed during the feature work.

### Result

The baseline behavior remained intact after the feature implementations and focused refinements. The final full regression suite completed with 37 passed and 0 failed.