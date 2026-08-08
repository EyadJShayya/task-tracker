# Prompt Log

## Feature 1 – Tags / Labels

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


---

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

---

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