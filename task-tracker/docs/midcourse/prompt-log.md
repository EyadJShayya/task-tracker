# Prompt Log

## Feature 1 – Tags / Labels

### Weak Prompt → Stronger Prompt Example

Before beginning Feature 1, I considered how a vague prompt could give the AI too much freedom and lead to unnecessary assumptions or changes.

#### Weak Prompt

> Add tags to the Task Tracker. Update the backend and add tests.

#### Why the Prompt Was Weak

This prompt gives the general feature goal but does not define how tags should be represented or validated. It does not specify PATCH behavior, tag filtering, edge cases, test scope, or which existing behavior must remain unchanged. It also asks for implementation immediately without first inspecting the existing project.

#### Stronger Prompt

I rewrote this into **Prompt 1 – Backend Analysis and Planning** below. Instead of immediately asking the AI to implement the feature, the stronger prompt first asks it to inspect the existing project and propose a small implementation plan. It defines the expected tag behavior and validation rules, identifies important PATCH and filtering requirements, asks for risks and focused pytest tests, and explicitly prevents code changes and unrelated refactoring.

This stronger prompt gave me a response that I could inspect, verify, and refine before allowing implementation.

### Prompt 1 – Backend Analysis and Planning

#### Goal

Understand the existing backend architecture and identify the smallest implementation plan before making any code changes.

#### Prompt

You are helping me extend an existing FastAPI Task Tracker project for a mid-course AI-assisted coding project.

Feature to implement: Tags / Labels

Before writing any code, inspect the existing project and analyze the current backend implementation.

Requirements for the feature:
- A task may have zero or more tags.
- Tags should be represented as a list of strings.
- The default should be an empty list.
- Trim leading and trailing whitespace.
- Reject empty or whitespace-only tags.
- Limit each task to a maximum of 5 tags.
- Limit each tag to a maximum of 20 characters.
- Preserve existing tags when performing an unrelated PATCH update.
- Sending tags: [] should remove all tags.
- The existing GET /tasks endpoint should support an optional case-insensitive tag filter.
- Do not implement frontend changes yet.

Your task is ONLY to analyze the project.

Please:

1. Explain how the current backend is organized.
2. Identify the exact files that will need to change.
3. Explain what needs to change in each file.
4. Identify any risks or edge cases, especially around PATCH updates and validation.
5. Suggest the smallest implementation plan.
6. Suggest the backend pytest tests that should be added.

Constraints:

- Do NOT write or modify any code.
- Do NOT create new endpoints unless absolutely necessary.
- Do NOT create a separate Tag model or database table.
- Do NOT refactor unrelated code.
- Keep the implementation as small as possible.

#### AI Response Summary

Claude analyzed the existing FastAPI backend architecture without generating code. It identified the HTTP layer, Pydantic models, business rules, storage layer, and existing test structure. It proposed storing tags directly within the existing task model, extending the existing `GET /tasks` endpoint with an optional tag filter, preserving partial update behavior using the existing `exclude_unset=True` implementation, and highlighted several implementation risks including mutable list defaults, explicit `null` handling, duplicate tags, response-model validation, and existing tests that would require updates.

#### Accepted

- Store tags directly on each task as a list of strings.
- Reuse the existing task endpoints.
- Extend the existing `GET /tasks` endpoint instead of creating a new endpoint.
- Keep validation inside `models.py`.
- Preserve omitted tags during PATCH operations using the existing `exclude_unset=True` behavior.
- Keep `business_rules.py` unchanged.
- Leave the frontend unchanged during the backend implementation.

#### Edited

- Reduced the proposed initial test suite to a smaller focused set for the first backend implementation.
- Confirmed duplicate tags will be removed case-insensitively while preserving the first spelling.
- Confirmed that `"tags": null` should return HTTP 422 instead of being treated as an empty list.
- Corrected the baseline test count from 15 to the actual 18 passing tests.

#### Rejected

- Implementing the full set of suggested boundary tests during the first implementation iteration because it exceeded the intended scope of the initial backend feature.

#### Verification

Compared Claude's analysis against the project structure and verified the current backend architecture and baseline test results before accepting the proposed implementation approach.

---

### Prompt 2 – Refined Backend Planning

#### Goal

Finalize the backend implementation plan after reviewing and refining the initial analysis.

#### Prompt

Your analysis is mostly accepted.

I confirm these API decisions:

1. Duplicate tags are removed case-insensitively while preserving the first spelling.
2. The maximum of 5 tags is enforced after duplicate removal.
3. An explicit `"tags": null` in POST or PATCH must return 422.
4. Omitting `tags` in PATCH preserves existing tags.
5. Sending `"tags": []` removes all tags.
6. A blank tag query value should behave as no tag filter.

One correction: the current pytest baseline collected 18 tests, not 15.

For the first implementation step, keep the test scope focused. Plan only these cases:
- Create without tags returns an empty list.
- Create with valid tags trims and deduplicates them.
- Blank tag is rejected.
- More than five distinct tags is rejected.
- Unrelated PATCH preserves tags.
- PATCH with an empty list removes tags.
- PATCH with null returns 422.
- Case-insensitive tag filtering works.
- No tag match returns 200 with an empty list.

Do not modify any code yet.

Please return a final concise implementation plan, listing only:
- files to change now,
- exact behavior per file,
- tests to add now,
- files deliberately left unchanged.

#### AI Response Summary

Claude incorporated the confirmed API decisions and produced a final implementation plan. It limited the work to three backend source files (`models.py`, `storage.py`, and `main.py`), one test file (`test_tasks.py`), and later documentation updates. It specified the validation rules, filtering behavior, PATCH semantics, the initial backend test cases, and explicitly identified files that should remain unchanged.

#### Accepted

- The proposed implementation plan.
- The validation order for tag normalization.
- Case-insensitive duplicate removal while preserving the original casing.
- Case-insensitive filtering while preserving stored tag values.
- Rejecting explicit `null` values with HTTP 422.
- Using `default_factory=list`.
- Leaving `update_task()` unchanged because the existing PATCH implementation already satisfies the required behavior.
- Restricting backend changes to the identified files.

#### Edited

- README updates will be completed after the backend and frontend implementations have been verified.
- Additional boundary tests suggested by Claude will be considered later if needed, but only the agreed focused test set will be implemented during the first backend iteration.

#### Rejected

- No major architectural suggestions were rejected in this refinement because the implementation plan matched the desired project scope.

#### Verification

Reviewed the refined implementation plan against the project requirements and confirmed that it remains small, uses the existing architecture, avoids unnecessary complexity, and satisfies the selected Tags / Labels feature requirements.



### Prompt 3 – Frontend Analysis and Planning

#### Goal

Inspect the existing frontend and identify the smallest safe implementation plan for adding Tags / Labels without changing the backend or unrelated UI behavior.

#### Prompt

You are helping me extend an existing Task Tracker frontend for Feature 1: Tags / Labels.

The backend for tags is already implemented and verified.

Current backend behavior:
- Tasks include `tags: list[str]`.
- Tags are optional and default to an empty list.
- Tags are trimmed and de-duplicated case-insensitively.
- Invalid blank tags return 422.
- PATCH preserves tags when the field is omitted.
- Sending `tags: []` removes all tags.
- `GET /tasks?tag=...` supports case-insensitive tag filtering.

Your task is ONLY to analyze the existing frontend.

Please:

1. Inspect the current frontend structure and identify the exact files/functions involved in:
   - task creation
   - task editing
   - request payload construction
   - card rendering
   - filter controls
   - API error display

2. Propose the smallest frontend plan to:
   - add a tags input to the create/edit modal
   - send tags to the backend
   - preserve existing tags when editing
   - allow clearing tags
   - render tags as simple chips on task cards
   - add a simple tag filter
   - display backend validation errors clearly

3. Identify any risks, especially around:
   - accidentally wiping tags during edits
   - parsing user-entered tags
   - preserving existing drag-and-drop/status behavior
   - empty states and filtering

4. Suggest focused manual browser checks for this frontend feature.

Constraints:
- Do NOT modify code yet.
- Do NOT redesign the whole UI.
- Do NOT change backend files.
- Do NOT add new libraries or frameworks.
- Do NOT refactor unrelated frontend code.
- Keep the solution small and consistent with the existing UI.

#### AI Response Summary

Claude inspected the single-file frontend and identified the existing task creation/edit flow, payload construction, card rendering, error handling, and board refresh behavior. It proposed adding a comma-separated Tags input to the existing modal, rendering tags as non-clickable chips, extending the existing fetch flow with a server-side tag filter, and routing backend tag validation errors to the Tags field.

Claude also identified several frontend risks, including accidentally wiping tags during unrelated edits, losing the active filter after a board refresh, and preserving existing drag-and-drop behavior.

#### Accepted

- Keep all frontend changes inside `frontend/index.html`.
- Add a Tags input to the existing create/edit modal.
- Populate the Tags input from existing task data when editing.
- Render tags as simple non-clickable chips on task cards.
- Use the existing backend `GET /tasks?tag=...` endpoint for filtering rather than filtering tasks locally.
- Keep the active tag filter applied during board refreshes.
- Route backend tag validation errors to the Tags field.
- Leave drag-and-drop and status-transition code unchanged.

#### Edited

- Reduced the proposed manual verification list to a smaller focused set.
- Changed the proposed client-side parsing behavior so blank values between commas are not silently removed.
- Removed client-side tag de-duplication so the backend remains the source of truth for normalization and validation.

#### Rejected

- Silently dropping blank tag entries in the frontend.
- Performing client-side tag de-duplication.
- Adding clickable tag chips or other UI behavior beyond the selected feature scope.

#### Verification

Reviewed Claude's proposed frontend plan against the existing backend contract and the project scope before allowing any frontend code changes.


### Prompt 4 – Refined Frontend Planning

#### Goal

Refine the frontend plan so that the backend remains the source of truth for tag validation while keeping the implementation small and testable.

#### Prompt

The frontend analysis is mostly accepted.

I confirm the following approach:

- Keep all frontend changes in frontend/index.html.
- Add a comma-separated Tags input to the existing create/edit modal.
- Populate the input from the task's existing tags when editing.
- Send tags through the existing payload-building flow.
- Render simple non-clickable tag chips on cards.
- Add a small server-side tag filter using the existing GET /tasks?tag= endpoint.
- Preserve the active tag filter when the board refreshes after create/edit.
- Route backend tag validation errors to the Tags field.
- Do not modify drag-and-drop/status logic.
- Do not add libraries or redesign/refactor unrelated UI.

One change to your proposal:

Do not silently remove blank tag values during parsing. Split the input on commas and trim each value, but allow invalid blank values to reach the backend so the backend remains the source of truth for validation and can return its existing 422 error. For example, `bug,   , urgent` should be rejected rather than silently becoming `bug, urgent`.

Keep the implementation small.

Reduce the initial manual verification plan to these focused behaviors:
1. Create with tags and display chips.
2. Edit an unrelated field and preserve tags.
3. Clear tags.
4. Invalid blank tag displays the backend validation error at the Tags field.
5. Case-insensitive tag filtering.
6. Clear filter restores all tasks.
7. Active filter remains applied after editing a task.
8. Dragging a tagged task preserves its tags.

Do not modify code yet.

Return a final concise frontend implementation plan listing:
- exact areas/functions in index.html to change,
- behavior to add,
- behavior deliberately left unchanged,
- focused risks we should verify after implementation.

#### AI Response Summary

Claude accepted the refinement and produced a smaller frontend plan. It added one necessary exception for parsing: an entirely empty Tags field should send `[]` so tags can be cleared, while blank entries between commas should remain in the payload and be rejected by the backend.

It also removed client-side de-duplication, confirmed the exact frontend areas to change, and reduced the verification plan to the agreed focused checks.

#### Accepted

- Empty Tags input maps to `tags: []`.
- Non-empty input is split on commas and trimmed without removing blank entries.
- Backend remains responsible for validation and de-duplication.
- Existing fetch logic will use the active tag filter so the filter survives refreshes.
- Existing drag-and-drop and status behavior remains unchanged.
- Focused browser verification will cover eight agreed behaviors.

#### Edited

- No additional changes were needed after this refinement.

#### Rejected

- No major suggestions were rejected in this refinement because the plan matched the intended scope.

#### Verification

Confirmed that the refined plan preserved the backend contract and kept the frontend change limited to the selected feature.

---

### Prompt 5 – Frontend Implementation

#### Goal

Implement the approved frontend Tags / Labels plan without changing backend files or unrelated frontend behavior.

#### Prompt

Implement the approved frontend plan for Feature 1: Tags / Labels.

Modify only:

- frontend/index.html

Required behavior:

1. Add a Tags field to the existing create/edit modal
- Comma-separated text input.
- Populate it from existing task tags when editing.
- Empty input must send `tags: []`.
- Otherwise split on commas and trim each value.
- Do NOT silently remove blank values between commas.
- Do NOT perform client-side de-duplication.
- Let the backend remain the source of truth for tag validation.

2. Request payload behavior
- Include `tags` in the existing create/edit payload flow.
- Preserve the existing status PATCH logic.
- Do not change drag-and-drop/status behavior.

3. Card rendering
- Render existing tags as simple non-clickable chips on task cards.
- Keep styling consistent with the current UI.
- Do not redesign cards.

4. Tag filtering
- Add a small tag filter control above the board.
- Use the existing backend endpoint `GET /tasks?tag=...`.
- Matching is handled by the backend.
- Keep the active filter applied when the board refreshes after create/edit.
- Add a Clear control that restores all tasks.
- When a tag filter is active and a lane has no matching tasks, show “No matches” instead of “No tasks”.

5. Error handling
- Route backend tag validation errors to the Tags field using the existing modal error system.
- Keep existing title/status error handling unchanged.

6. Constraints
- Do not modify backend files.
- Do not add libraries or frameworks.
- Do not refactor unrelated frontend code.
- Do not change drag-and-drop/status transition logic.
- Keep the implementation small and consistent with the existing single-file frontend.

After making the change:
1. Summarize exactly what changed in `frontend/index.html`.
2. Do not claim browser behavior works unless you actually tested it.
3. Do not modify any other file.

#### AI Response Summary

Claude modified only `frontend/index.html`. It added the Tags input, tag chips, a tag filter with Clear behavior, tag-aware error routing, tag parsing, and persistent filter state. Existing drag-and-drop/status logic was left unchanged.

Claude also noted that backend de-duplication remains authoritative, so values such as `Design, design` may return as a single stored tag after save and refresh.

#### Accepted

- All frontend changes were limited to `frontend/index.html`.
- Tags input was integrated into the existing create/edit modal.
- Existing tags are populated during edit.
- Tags are included in create/edit request payloads.
- Empty input sends an empty tag list.
- Tag chips are rendered without adding extra interaction.
- Tag filtering uses the backend endpoint.
- Clear filter restores the full board.
- Active filters remain applied after refresh.
- Backend tag validation messages are routed to the Tags field.
- Existing drag-and-drop/status behavior remains unchanged.

#### Edited

- No manual code edits were needed after reviewing the generated diff.

#### Rejected

- No implementation changes were rejected because the generated frontend code matched the approved scope and design.

#### Verification

- Reviewed the actual Git diff for `frontend/index.html`.
- Ran the full pytest suite after the frontend implementation: 27 tests passed, 0 failed.
- Performed manual browser verification for task creation, tag display, editing, clearing tags, validation errors, tag filtering, filter clearing, filter persistence after edit, and drag-and-drop behavior.


---

## Feature 2 – Search + Combined Filters

### Weak Prompt → Stronger Prompt Example

Before writing the detailed Feature 2 prompts, a weak version could have been:

> Add search and filters to the Task Tracker. Update the backend and frontend so users can search and filter tasks, and add tests for it.

This prompt is too broad because it does not define which fields should be searchable or filterable, how matching should work, how multiple filters should combine, what existing behavior must be preserved, or what files and parts of the application are allowed to change. It also asks for implementation immediately without first inspecting the existing project.

I rewrote this into **Prompt 1 – Initial Analysis and Planning** below. The stronger prompt first asks the AI to inspect the existing implementation without modifying code, defines the required Search + Combined Filters behavior, sets scope constraints, and asks for risks and focused verification cases before implementation.

### Prompt 1 – Initial Analysis and Planning

#### Goal

Analyze the existing backend and frontend and propose the smallest implementation plan for Search + Combined Filters before making any code changes.

#### Prompt

You are helping me extend an existing FastAPI Task Tracker for Feature 2: Search + Combined Filters.

Feature 1 (Tags / Labels) is already implemented and verified.

Current relevant behavior:

- GET /tasks already supports status, priority, and tag filtering.
- Tag filtering is case-insensitive.
- The frontend currently has only a tag filter.
- The board must keep all Kanban columns visible while filtering.
- No-match results should remain a normal 200 response with an empty list.
- Invalid enum filter values should continue returning 422 where FastAPI/Pydantic already validates them.

Feature 2 requirements:

- Add text search across task title and description.
- Search should be case-insensitive.
- Add assignee filtering.
- Support combinations of search, status, priority, assignee, and tag.
- All active filters must use AND logic.
- Keep the existing GET /tasks endpoint; do not create a separate search endpoint.
- Add a compact frontend search/filter bar above the board.
- Keep existing board columns visible and preserve clear empty/no-match states.
- Add a Clear action that restores the full board.

Your task is ONLY to analyze the existing project.

Please:

1. Inspect the current backend and frontend implementation relevant to searching and filtering.
2. Identify the exact files/functions that would need to change.
3. Explain the smallest backend plan.
4. Explain the smallest frontend plan.
5. Identify risks or edge cases, especially:
   - combining filters correctly with AND logic
   - blank search/assignee values
   - case-insensitive matching
   - preserving the existing tag filter behavior
   - keeping filters active after board refreshes
   - no-match empty states
   - not breaking drag-and-drop or existing status behavior
6. Suggest a focused pytest test set.
7. Suggest a focused manual browser verification set.

Constraints:

- Do NOT write or modify code yet.
- Do NOT create a new search endpoint.
- Do NOT add libraries or frameworks.
- Do NOT refactor unrelated code.
- Do NOT redesign the board.
- Keep the implementation small and consistent with the current architecture.

#### AI Response Summary

Claude inspected the existing backend and frontend filtering flow. It identified `app/main.py`, `app/storage.py`, `frontend/index.html`, and `tests/test_tasks.py` as the only files that needed changes.

It proposed adding `search` and `assignee` to the existing `GET /tasks` flow, keeping status and priority as exact enum filters, keeping tag behavior unchanged, and applying filters sequentially so active filters use AND logic.

For the frontend, Claude proposed extending the existing tag filter bar with Search, Status, Priority, and Assignee rather than creating a second filter bar.

It also identified risks involving blank enum query values, nullable assignees, nullable descriptions during search, filter persistence after refreshes, and filtered empty states.

#### Accepted

- Reuse the existing `GET /tasks` endpoint.
- Add Search across title and description.
- Add Assignee filtering.
- Preserve existing Status, Priority, and Tag filtering.
- Use AND behavior for combined filters.
- Extend the existing frontend filter bar.
- Keep all Kanban columns visible.
- Preserve `No matches` behavior.
- Avoid changes to drag-and-drop and status-transition logic.

#### Edited

- Search behavior was clarified to case-insensitive substring matching.
- Assignee behavior was clarified to case-insensitive substring matching.
- The initial automated test proposal was reduced to a smaller focused set.

#### Rejected

- Creating a separate search endpoint.
- Adding libraries or frameworks.
- Redesigning the board.
- Refactoring unrelated filtering or task behavior.

#### Verification

The plan was reviewed against the existing code and project requirements before any implementation was allowed.

---

### Prompt 2 – Refined Planning

#### Goal

Lock down exact filter semantics and reduce the implementation/test scope before coding.

#### Prompt

Your analysis is mostly accepted.

I confirm these Feature 2 decisions:

1. Search should use case-insensitive substring matching across both title and description.
2. Status should remain an exact enum filter.
3. Priority should remain an exact enum filter.
4. Assignee should use case-insensitive substring matching.
5. Tag should keep its existing case-insensitive exact-match behavior.
6. All active filters must combine with AND logic.
7. Blank search and assignee values should behave as no filter.
8. Empty status/priority values must be omitted from the query string rather than sent as blank values.
9. No-match results must return 200 with an empty list.
10. Keep the existing GET /tasks endpoint; do not create a new endpoint.

Reduce the initial pytest scope to these focused cases:

- search title, case-insensitive substring
- search description, case-insensitive
- search no match returns 200 with []
- assignee filter is case-insensitive substring
- blank search/assignee behave as no filter
- search + status + priority use AND logic
- all filters together return only the full match
- combined filters with no match return 200 with []
- invalid status returns 422

Keep the frontend scope small:

- extend the existing filter bar rather than creating a second one
- add Search, Status, Priority, Assignee, and keep Tag
- one Apply/Filter action and one Clear action
- keep all Kanban columns visible
- preserve “No matches” behavior
- keep filters active after board refreshes
- do not change drag-and-drop or status-transition logic

Do not modify code yet.

Return a final concise implementation plan listing only:

- files/functions to change,
- backend behavior,
- frontend behavior,
- focused tests,
- behavior deliberately left unchanged.

#### AI Response Summary

Claude incorporated the confirmed matching rules and returned a focused implementation plan.

It proposed:
- Search as case-insensitive substring matching across title and description.
- Assignee as case-insensitive substring matching.
- Status and Priority as exact enum filters.
- Tag as the existing case-insensitive exact-match filter.
- Sequential filtering to provide AND behavior.

For the frontend, it proposed replacing the single tag-filter state with combined filter state and building query parameters only for active values.

#### Accepted

- All confirmed filter semantics.
- Blank Search and Assignee meaning “no filter.”
- Omitting empty Status and Priority query parameters.
- One combined filter bar.
- One Filter action and one Clear action.
- Filter state surviving normal board refreshes.

#### Edited

- Test scope reduced to the focused Feature 2 cases.
- Frontend scope kept intentionally small.

#### Rejected

- Live filtering.
- Client-side filtering.
- Changes to drag-and-drop or status-transition logic.
- Any change to Feature 1 tag semantics.

#### Verification

The refined plan was reviewed before moving to final approval.

---

### Prompt 3 – Final Plan Corrections

#### Goal

Correct two inaccuracies in Claude's refined plan and confirm the exact backend implementation scope.

#### Prompt

The implementation plan is approved with two small corrections:

1. You listed 10 focused tests, not 9. Use the 10 tests exactly as listed.
2. Do not describe the new storage parameters as "keyword-only" unless the existing function signature already enforces that. Simply add optional `search` and `assignee` parameters while preserving existing call behavior.

Everything else in the plan is accepted.

Do not modify code yet.

Return only a short confirmation of the final approved scope and the exact files that will be modified during the backend implementation step.

#### AI Response Summary

Claude accepted both corrections.

It confirmed:
- the focused test count is 10;
- the existing function parameters are ordinary parameters with defaults, not keyword-only;
- only `app/storage.py`, `app/main.py`, and `tests/test_tasks.py` would be modified during the backend implementation step.

Frontend work remained deferred.

#### Accepted

- Corrected test count of 10.
- Corrected description of the existing function signature.
- Final backend scope.
- Frontend deferred until backend verification was complete.

#### Edited

- Test-count description corrected.
- “Keyword-only” wording removed.

#### Rejected

- The incorrect count of 9 tests.
- The incorrect description of existing parameters as keyword-only.

#### Verification

The corrections were checked against the actual code before backend implementation began.

---

### Prompt 4 – Backend Implementation

#### Goal

Implement the approved Feature 2 backend and tests while leaving the frontend untouched.

#### Prompt

Implement the approved backend plan for Feature 2: Search + Combined Filters.

Modify only:

- app/storage.py
- app/main.py
- tests/test_tasks.py

Required backend behavior:

1. Extend GET /tasks with optional:

- search
- assignee

2. Search behavior

- Case-insensitive substring match.
- Search across both title and description.
- Blank/whitespace-only search behaves as no filter.
- Guard description with `(task.description or "")` so a null description cannot crash search.

3. Assignee behavior

- Case-insensitive substring match.
- Blank/whitespace-only assignee behaves as no filter.
- Tasks with assignee = None must be skipped safely.

4. Existing filters

- Status remains exact enum filtering.
- Priority remains exact enum filtering.
- Tag remains its existing case-insensitive exact-match behavior.
- Do not refactor or alter tag-filter semantics.

5. Combined filtering

- All active filters must use AND logic.
- No-match results return 200 with an empty list.
- Invalid status values continue returning 422 via existing FastAPI enum validation.
- Keep the existing GET /tasks endpoint; do not add another endpoint.

6. Tests

Add exactly these 10 focused pytest tests:

- test_list_tasks_search_matches_title_case_insensitive_substring
- test_list_tasks_search_matches_description_case_insensitive
- test_list_tasks_search_no_match_returns_200_and_empty_list
- test_list_tasks_filter_by_assignee_is_case_insensitive_substring
- test_list_tasks_blank_search_returns_all_tasks
- test_list_tasks_blank_assignee_returns_all_tasks
- test_list_tasks_search_status_and_priority_use_and_logic
- test_list_tasks_all_filters_combined_returns_only_full_match
- test_list_tasks_combined_filters_no_match_returns_200_and_empty_list
- test_list_tasks_invalid_status_returns_422

Constraints:

- Do not modify frontend/index.html yet.
- Do not modify app/models.py.
- Do not modify app/business_rules.py.
- Do not add libraries or frameworks.
- Do not refactor unrelated code.
- Keep the implementation small and consistent with the current architecture.
- Existing tag-filter tests must continue to pass unchanged.

After making the changes:

1. Summarize exactly what changed by file.
2. Run the relevant tests.
3. Do not claim tests passed unless you actually ran them.
4. Show any failures exactly as they occurred.

#### AI Response Summary

Claude modified only the approved backend files.

In `app/storage.py`, it added optional `search` and `assignee` filters. Search performs case-insensitive substring matching across title and description. Assignee performs case-insensitive substring matching and safely skips unassigned tasks.

In `app/main.py`, it added optional `search` and `assignee` query parameters to the existing `GET /tasks` route.

In `tests/test_tasks.py`, it added the 10 approved tests and left the existing tag tests unchanged.

Claude reported that all 37 tests passed.

#### Accepted

- Backend changes limited to the approved files.
- Search and Assignee behavior.
- AND behavior across combined filters.
- Preservation of existing Status, Priority, and Tag behavior.
- Ten new focused tests.

#### Edited

- Claude's own test report was independently verified rather than accepted on trust.

#### Rejected

- No unrelated backend refactors were accepted.
- No frontend changes were allowed during this step.

#### Verification

The actual diff was reviewed.

Then the full suite was independently run:

```text
37 tests collected
37 tests passed
0 tests failed
```

Manual Swagger verification also confirmed:
- title search,
- Assignee substring filtering,
- combined filtering across all five fields,
- no-match combinations returning `200` with `[]`.


### Prompt 5 – Frontend Implementation

#### Goal

Expose the verified backend Search + Combined Filters behavior through the existing frontend.

#### Prompt

Implement only the approved frontend portion of Feature 2: Search + Combined Filters.

The backend is already implemented and verified.

Current backend GET /tasks supports:

- search: case-insensitive substring match across title and description
- status: exact enum filter
- priority: exact enum filter
- assignee: case-insensitive substring match
- tag: existing case-insensitive exact-match filter

All active filters use AND logic.

Modify only:

- frontend/index.html

Requirements:

1. Extend the existing tag filter bar. Do not create a second filter bar.

2. The filter bar must contain:

- Search text input
- Status select
- Priority select
- Assignee text input
- existing Tag text input
- one Filter/Apply button
- one Clear button

3. Status options:

- All / empty
- ToDo
- InProgress
- Done

4. Priority options:

- All / empty
- Low
- Medium
- High

5. Replace the existing single activeTag state with filter state covering:

- search
- status
- priority
- assignee
- tag

6. fetchTasks() must build the GET /tasks query string from the active filters.

- Send only non-empty values.
- In particular, do not send blank status or priority query parameters because FastAPI enum validation would return 422.
- URL-encode query values appropriately.

7. Applying filters:

- Read all five controls.
- Store the active filter state.
- Reload the board.
- Multiple filters must be sent together so the backend can apply AND logic.

8. Clearing filters:

- Reset all five controls.
- Reset active filter state.
- Reload the full board.

9. Empty states:

- Keep all Kanban columns visible.
- When any filter is active and a lane has no matching tasks, show "No matches".
- With no filters active, retain the existing "No tasks" behavior.

10. Refresh behavior:

- Active filters must remain applied when the board refreshes after task creation/editing.
- Do not reset filters during normal refreshes.

11. Preserve existing behavior:

- Do not modify drag-and-drop logic.
- Do not modify status-transition logic.
- Do not modify task creation/editing behavior.
- Do not modify tag parsing or validation behavior from Feature 1.
- Do not modify backend files.
- Do not add libraries or frameworks.
- Do not perform unrelated refactors or redesign the board.

After implementation:

1. Summarize exactly what changed.
2. Identify any risks or behavior we should manually verify.
3. Do not modify any other files.

#### AI Response Summary

Claude modified only `frontend/index.html`.

The existing tag-only filter bar was extended with:
- Search,
- Status,
- Priority,
- Assignee,
- Tag,
- Filter,
- Clear.

The previous `activeTag` state was replaced with shared filter state for all five filters.

`fetchTasks()` now builds the query string using `URLSearchParams` and sends only non-empty filter values.

The empty-lane logic was updated so any active filter causes empty lanes to display `No matches`.

Filter and Clear actions now operate across all five controls.

Claude reported that drag-and-drop, status transitions, task creation/editing, Feature 1 tag parsing, and backend files were left unchanged.

#### Accepted

- Extending the existing filter bar.
- Shared state across all five filters.
- `URLSearchParams` for query construction.
- Omitting empty values.
- One combined Filter action.
- One Clear action.
- Preserving all Kanban columns.
- Preserving `No matches` behavior.
- Keeping filters active after refreshes.
- Leaving existing task and drag/drop behavior unchanged.

#### Edited

- The implementation was manually reviewed after Claude completed it.
- The frontend was exercised with multiple combinations rather than relying only on Claude's syntax check.
- The difference between substring Search/Assignee behavior and exact Tag behavior was explicitly confirmed during manual testing.

#### Rejected

- No live search.
- No debounce.
- No client-side filtering.
- No changes to Feature 1 tag semantics.
- No changes to drag-and-drop or status transitions.
- No unrelated UI redesign.

#### Verification

The frontend diff was reviewed.

The full regression suite was run again:

```text
37 passed
```

Manual browser verification confirmed:
- Search worked.
- Status filtering worked.
- Priority filtering worked.
- Assignee substring filtering worked.
- Tag exact matching remained unchanged.
- Combined filters used AND behavior.
- All Kanban columns stayed visible.
- Empty filtered lanes displayed `No matches`.
- Clear restored the full board.
- Existing task creation and tag behavior continued to work.

The Feature 2 Break Test also confirmed that the search test detects a regression when substring matching is temporarily replaced with exact matching.

After restoration:
- the targeted test passed;
- the complete suite passed with 37 tests.