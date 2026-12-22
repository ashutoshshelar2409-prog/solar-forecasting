# Manual adapter prompts

Replace <root> with the current absolute directory and <project> with the authorized project location. These are prompts, not installed integrations.

- Codex Desktop — Open the intended project. Ask “Read <root>/AGENTS.md and its mandatory sources. List the rule IDs you read and any inaccessible paths. Review <project> without edits. Wait for my goal.”
- Antigravity — In a session with approved file access, provide the same path. Ask “Apply A5 to <project>. Compare the latest handoff with actual files and report differences before edits.”
- VS Code — Open MINIBRAIN.code-workspace for validation tasks. In your chosen assistant, supply the Codex Desktop prompt. Check the assistant separately from the editor.
- Codex CLI, Gemini CLI, Claude Code, Cursor and Copilot — Start in the authorized repository. Supply the path and ask for a read-only summary of A7, B6 and C5. If access fails, use a reviewed engineering bundle.
- Other hosts — Attach approved offline text manually if permitted. Ask the host to identify omissions. Treat unsupported file access as a limitation.

## Adding an adapter

Verify current publisher documentation and supported file scope. Test in an isolated project with [these cases](../tests/COMPATIBILITY.md). Preserve existing instructions and preview a minimal reference change. Obtain permission before applying it. Keep an external backup and verify restoration. Record host version, date, access limitations and test results. No global loader is enabled by this package.
