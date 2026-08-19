# Final AI Review and Ownership Evidence

## AGENTS.md guardrails

- Repo-specific stack and commands included: yes
- Docs-first/read-first guardrail included: yes
- Unexpected `app/` / `frontend/` edits rule included: yes
- Final-project no-new-features rule included: yes

## AI code review mini-log

Changed file reviewed: `README.md`

| AI comment | Grade: Useful / Noise / Wrong | Reason | Verification or decision |
|---|---|---|---|
| The README claim that `updated_at` is bumped on every successful update was inaccurate. | Useful | `app/storage.py` returns the existing task unchanged when an empty PATCH produces no updates. | Checked the storage implementation and corrected the README to say `updated_at` changes when a non-empty update is applied. |
| The README should include the exact frontend command used during final-project verification. | Useful | The previous README mainly described VS Code Live Server, while the final baseline used Python's built-in HTTP server. | Added `python -m http.server 5500 --directory frontend` and verified the frontend at `http://localhost:5500`. |
| The project should immediately fix every issue found during the review before continuing documentation work. | Wrong | The final project is primarily a release-check and ownership exercise and explicitly protects `app/` and `frontend/` from unnecessary changes. Not every reviewed issue requires a code change in this submission. | Kept application behavior unchanged and recorded relevant findings and accepted risks instead of expanding the project scope. |

## AI security mini-review

The detailed review is recorded in `docs/security-review.md`.

| Finding | File evidence | Grade: Valid / False Positive / Noise | Reason | Next action |
|---|---|---|---|---|
| Explicit `null` values on PATCH can enter fields that are non-null in the stored task model. | `app/models.py`, `app/storage.py`, `app/main.py` | Valid | `TaskUpdate` permits null for several fields and `model_copy(update=...)` applies those values without rebuilding a validated `TaskResponse`. Manual probes reproduced the behavior. | Record as an unfixed backend issue. Reject explicit null and add regression tests before a future production/shared release. |
| Task endpoints have no authentication or authorization. | `app/main.py`, `Dockerfile` | Valid | CRUD routes are public and CORS is not access control. However, this is an accepted limitation of the local learning-project scope rather than something to add during the final project. | Keep the local-only boundary documented. Add authentication/authorization before any shared deployment. |
| CI and dependency inputs are only partly reproducible. | `.github/workflows/ci.yml`, `requirements.txt`, `Dockerfile` | Valid | Runtime dependencies are version-pinned, but test dependencies and some CI/container inputs are not fully pinned, and CI does not build or scan the image. | Treat as low-priority release-hardening backlog rather than expanding the current course scope. |

## Manual security check

I manually checked the frontend for stored cross-site scripting risk. User-controlled task text is rendered through `textContent` and form `.value` assignments rather than `innerHTML`, `insertAdjacentHTML`, or `document.write`. Based on that inspection, I did not find a stored-XSS path in the current frontend. I will preserve this rendering pattern in future changes.

## One AI output I rejected or corrected

The AI security review rated unbounded inputs as a medium-severity issue. I agreed that the inputs are not fully bounded, but I downgraded the practical severity for the current project because it is a local, single-process, in-memory course application rather than an internet-facing production service. I kept the finding in the backlog instead of changing the application immediately. This preserved the final-project scope while still recording the risk for a future shared deployment.

## Three AI usage rules

1. Never paste: real secrets, credentials, tokens, `.env` contents, production logs, or personal/customer data into an AI tool.
2. Always verify: inspect the relevant repository files, review the diff, and run the smallest relevant check plus the full test suite when code changes are made.
3. Record AI contributions by: documenting meaningful AI findings, how they were graded, what was verified manually, and which suggestions were corrected, rejected, or deliberately deferred.

## Ownership statement

I am comfortable submitting this repository as my own work because I reviewed the AI-assisted changes and verified the important claims against the actual code and runtime behavior. I ran the application locally, manually checked the frontend flow, ran the complete pytest suite, and verified the Docker build and health endpoint. I also reviewed AI security findings rather than accepting them automatically, including changing severity or deferring recommendations when they did not fit the current project scope. I can explain the final commands, configuration choices, documentation changes, and the reasons behind the decisions recorded in this repository.