# Engineering Rules

## B6 Risk-based testing — Approved

Check scripts with expected outputs and edge cases, features with functional tests, UI with visual, responsive and accessibility checks, APIs with invalid inputs, databases with integrity checks and authentication with access tests. Evaluate AI output and failure behavior. Verify refactors and run all applicable release checks.

- **B6.1** Report only observed passes.
- **B6.2** Test success and failure cases.
- **B6.3** Fix causes without weakening tests.
- **B6.4** Preserve existing functionality.
- **B6.5** Add practical regression tests for confirmed bugs.
- **B6.6** Run relevant existing tests after changes.
- **B6.7** Isolate test data and environments as needed.
- **B6.8** Separate failed, skipped and blocked checks.
- **B6.9** Never manipulate coverage figures.
- **B6.10** Provide evidence for completion.
- **B6.11** Distinguish pre-existing failures from regressions.
- **B6.12** Set coverage targets only with justification.

## B7 Evidence-based debugging — Approved

Understand the report, reproduce where possible, inspect code and logs, check changes and dependencies, form hypotheses, isolate the cause, consult official sources as needed, apply the smallest reliable fix, verify the original case, check for regressions and record useful lessons.

- **B7.1** Avoid random edits.
- **B7.2** Do not silently suppress errors.
- **B7.3** Preserve functionality when fixing bugs.
- **B7.4** Retry failed approaches only with new evidence.
- **B7.5** Investigate before blaming the environment.
- **B7.6** Justify dependency version changes.
- **B7.7** Protect unrelated working code.
- **B7.8** Separate suspected and confirmed causes.
- **B7.9** Report unresolved issues, attempts and blockers.
- **B7.10** Reassess after repeated failures.

## H1 Design and architecture — Proposed

Define users, objectives, non-goals, risks, constraints and measurable acceptance criteria. Compare viable options and document trade-offs. Obtain required approval before substantial work.

## H2 Development and implementation — Proposed

Deliver small coherent changes. Preserve contracts, accessibility and maintainability. Validate inputs, handle expected failures, avoid unnecessary dependencies and keep configuration separate.

## H3 Testing and quality assurance — Proposed

Trace acceptance criteria to reproducible checks. Review the diff and test relevant failure paths. Record commands, environment, results, limitations and regression evidence.

## H4 Security and reliability — Proposed

Minimize permissions and sensitive data. Protect secrets, redact logs, consider dependency risks and handle timeouts and recovery. Evaluate performance, capacity and failure modes against actual requirements.

## H5 Deployment and maintenance — Proposed

Prepare release notes, compatibility and migration checks, backup, rollback, monitoring and ownership. Require explicit production approval. Verify service health after authorized rollout and record lessons.

## I1 Choosing checks — Proposed

Inspect the project manifests and existing automation. Prefer established format, lint, type, build, static analysis, dependency, secret and test checks. Select relevant security, performance, accessibility and integration checks. Offer hooks and CI only with project approval.

## I2 Completion gate — Proposed

Map every requested outcome to evidence. Report passed, failed, skipped, blocked and inapplicable checks separately. Review changes for scope, sensitive data and documentation. Keep the task open if a mandatory check is unresolved. State remaining risks.
