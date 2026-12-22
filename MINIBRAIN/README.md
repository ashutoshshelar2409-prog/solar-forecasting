# MINIBRAIN

Personal AI engineering instructions · Review edition 0.1 · 15 December 2026

## Start here

Give a compatible assistant the folder path and this prompt.

> Read AGENTS.md in the MINIBRAIN folder I supplied. Follow its required references. Tell me what you could access. My objective is ____. Start with discovery and identify anything that requires my approval.

For ongoing work add “Resume project. Check actual files against the last handoff before editing.” For review only say “Review project. Report findings without editing.” A path alone cannot grant access. See [host prompts](integrations/START.md).

## Review

[Decision register](DECISIONS.md) maps IDs to canonical Markdown. A1–D2 are owner decisions. D3–L3 are proposals. Review [directory ownership](core/STRUCTURE.md), [permissions](core/PERMISSIONS.md), [roles](agents/ROLES.md) and [lifecycle](workflows/LIFECYCLE.md). The Word copy is a dated review snapshot. Reconcile edits by ID, record the decision and update only the authoritative source. Preserve prior revisions before changing it.

## Local commands

Run from this folder with Python 3.10+ on PATH. No packages, accounts or network required. On Windows use py -3.14 if python resolves incorrectly. On macOS or Linux use python3. Setup validates and prints the entry path. It never installs anything.

~~~powershell
python scripts/brain.py setup
python scripts/brain.py validate
python tests/smoke.py
python scripts/brain.py init "../My Project"
python scripts/brain.py init "../My Project" --apply
python scripts/brain.py bundle "../engineering-v1.md" --profile engineering
python scripts/brain.py bundle "../engineering-v1.md" --profile engineering --apply
python scripts/brain.py check "../engineering-v1.md" --profile engineering
python scripts/brain.py sync "../engineering-v2.md" --profile engineering --apply
~~~

Use an existing authorized project directory instead of My Project. Preview first. Init creates only a new .minibrain directory with four records. Review repository ignore rules before adding personal records. Keep private project data outside public history. Init never edits root instructions. Give the agent the path to .minibrain/START.md. Fill in the brief and complete the handoff after work. For launch use [release review](templates/RELEASE.md).

## Portable access

Profiles in [configuration](config/system.json) are essential, engineering, project, specialized, knowledge and custom. Essential safeguards accompany every selection. Project includes reusable workflow and blank templates only. Supply separately approved, sanitized project details manually. Custom example uses --profile custom --include standards/CODING_STANDARDS.md. Repeat --include for each file and use identical options for check. Review all output before sharing. Personal preferences may be sensitive.

Sync generates a fresh version. Compare old and new, retain the old file for rollback and switch the reference only with approval. Existing outputs are protected. No background updates, links, uploads or global settings. A mismatched check means the selection, file or source changed. Compare before regenerating.

## Maintenance and moving

Consult [memory policy](memory/POLICY.md), [lesson index](knowledge/INDEX.md) and [reference policy](references/SOURCES.md). Review unresolved knowledge before promotion. For another computer copy the whole folder, rerun setup, update external paths and repeat [host trials](tests/COMPATIBILITY.md). Recheck the [machine inventory](reports/INVENTORY.md). A relocated copy of the .code-workspace file should stay beside this README.

See [validation results](reports/VALIDATION.md). Local checks cover structure and simple patterns. They cannot certify agent behavior or detect every secret. This directory is under a OneDrive path. Verify sync settings before storing private content. Git and remote backups have not been enabled.
