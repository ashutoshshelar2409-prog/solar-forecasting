# Lifecycle

## L1 New project — Proposed

Load universal rules and preferences. Extract objectives, requirements and gaps. Ask targeted questions. Research technologies, compare architectures and draft project documentation. Select roles and tools. Present milestones and acceptance checks. Wait for required approval. Implement, test, record decisions, update eligible knowledge and prepare deployment instructions.

## L2 Continuing work — Proposed

Resume under A5. For features, define acceptance examples, identify affected contracts and test integration. For defects, follow B7. For refactors, establish a behavior baseline, change in small steps and compare results. For maintenance, triage symptoms, confirm affected versions, plan recovery and verify health after authorized changes.

## L3 Session close — Proposed

Report changed files, decisions, checks, risks and next action. Update the authorized local handoff. Keep proposals for global knowledge separate. Never treat a handoff as authorization to publish or deploy.


## Suggested working sequence

1. Open the [brief](../templates/PROJECT.md). Extract known facts first. Ask about the highest-impact missing constraint and record the answer.
2. Use [roles](../agents/ROLES.md) and [tools](../skills/SELECTION.md) only as needed. Present the smallest viable plan and flag approval boundaries.
3. Work in authorized increments. Use [verification](../skills/CHECK_CHANGE.md) and [decision records](../templates/RECORD.md).
4. Complete [handoff](../templates/HANDOFF.md) and [release review](../templates/RELEASE.md) where applicable. On resume compare the handoff against current files and test results.

Example — A local CSV summary tool must preserve source files. Ask how to treat missing columns. Propose a read-only parser and test normal, empty and malformed fixtures. Resume by checking that output paths still differ from input paths.
