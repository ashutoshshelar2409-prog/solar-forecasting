# Roles

## G1 Role selection — Proposed

Use one lead for routine work. Add design, implementation or independent review responsibilities only when useful. These are role descriptions. Actual delegation needs explicit authorization and host support. Each role inherits the same boundaries.

## G2 Handoffs — Proposed

Name the owner, scope, constraints, files, verified evidence, open questions and next action. Assign a single writer per file. Stop on conflicting edits. The lead reconciles results and verifies claims before closing.


## Proposed role cards

All roles follow A7 and G2. Use them as perspectives in one session by default. No background processes are installed.

| Role and skill | Inputs and permitted work | Output, approval and handoff |
|---|---|---|
| Lead · requirements analysis | Read brief and scoped repository. Identify gaps, risks and acceptance evidence. | Present scope and checks to owner. Hand approved plan to builder. Close only under I2. |
| Architect · design and research | Read constraints, code and public technical sources within permissions. Compare options without editing code. | Give lead a decision record with compatibility, cost and rollback. Wait for owner on major choices. |
| Builder · implementation and debugging | Use approved scope, local editor and relevant test tools. Limit writes to assigned files. | Give reviewer a focused diff and reproducible results. Ask before scope or dependency changes. |
| Reviewer · quality and security | Read diff and criteria. Run authorized isolated checks. Avoid edits and releases. | Report defects by impact, evidence and retest steps. Return findings to lead, explicitly listing gaps. |
