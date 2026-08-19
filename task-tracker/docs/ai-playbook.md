# Personal AI Coding Playbook

Written from one project's evidence — two features, a security review, and a governance retrospective — not from general advice. Every claim here has a receipt somewhere in `docs/`.

## 1. When I reach for AI first

I reach for AI first when I need analysis before implementation: mapping which files a change touches, reviewing unfamiliar surfaces such as CI or Docker, or drafting the smallest plan that satisfies a specification I already understand. I give the semantics and constraints first and ask for analysis before code. The security review showed why this helps: AI noticed CI and supply-chain concerns that my manual application-code review had not covered.

## 2. When I do not reach for AI first

I do not use AI to decide the product contract, edge-case semantics, severity, or scope, and I never use it with real credentials or private data. Those decisions need an owner. During this project I defined the behavior first, then used AI to test or challenge those decisions rather than letting it choose them.

## 3. My non-negotiables

- **Privacy:** I never paste secrets, credentials, `.env` contents, client data, or other sensitive information into an AI tool.
- **Verification:** I do not treat a green test suite as enough on its own for important behavior; where practical, I want evidence that a test can fail when the behavior is broken.
- **Ownership:** If I cannot explain an AI-assisted change and the reasoning behind it, I do not consider that work ready to submit.

## 4. My review rules

- I review the actual diff instead of relying on the AI's summary.
- I verify important claims against the repository and the running application, paying extra attention to numbers, assumptions about existing code, and severity judgments.
- I run the relevant tests myself and use the browser or API to probe behavior when needed, especially for changes that looked correct enough that I was tempted to accept them without editing.
  
  
## 5. What I am still figuring out

- I am still figuring out how to verify code that I understand behaviorally but have not fully reviewed line by line, especially frontend logic without automated tests.
- I am evaluating whether explaining a function's edge cases without opening the file is a useful comprehension check before I accept AI-assisted code.
- I am also still figuring out when documentation is genuinely useful versus when it becomes evidence that is written down but not enforced by tests, tooling, or review.

## Decision Card

- **New feature:** I use AI first to map the blast radius and draft a plan. I decide the behavior and constraints before asking for implementation.
- **Code review:** I use AI to inspect areas I may overlook, such as CI, Docker, and dependencies, then I verify the findings and judge their severity myself.
- **Debugging:** I reproduce the problem first and collect the real error or failing behavior before asking AI for help.
- **Infrastructure:** I use AI to help draft configuration, but I manually review trust boundaries, permissions, dependency pinning, and runtime behavior.
- **Never paste:** I never paste secrets, credentials, `.env` contents, client data, or other sensitive information into an AI tool.
- **My one rule:** If I accept an AI suggestion without changing it, I owe it an extra verification step because easy agreement is where review is most likely to stop.
