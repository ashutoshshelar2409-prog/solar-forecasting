# Local inventory · 15 December 2026

Observations from this Windows session. Presence does not prove authentication, enablement or compatibility. No remote calls or secret values were needed. Unless stated, settings and execution remain unverified.

| Item and purpose | Presence and configuration | Dependency, scope and concern |
|---|---|---|
| Windows shell / PowerShell 7.7 | Version observed | Windows session. Review commands before writes. |
| Git / history | 2.55.0.windows.3 observed. No project Git setup | Local repository. Review staged data before publishing. |
| GitHub CLI / remote management | gh absent from command lookup. Account status unknown | Optional remote credentials. No push authorization. |
| Node.js / JS runtime, npm | Node 24.18.0 observed, npm resolved | Project manifest. Review package scripts. |
| Python / automation | 3.14.7 observed, launcher lists 3.12 and 3.14 | Utilities target standard library 3.10+. Verify interpreter path. |
| Docker / containers | CLI 29.9.3 observed, engine untested | Requires engine. Review mounted directories. |
| pytest / testing | Executable located | Project interpreter and test environment. Tests execute code. |
| ESLint, Prettier, GitLens, Git History, Codespaces, Python, Pylance, Jupyter, Flutter, Dart, C++ and CMake / editor tools | VS Code extension directories observed. Enablement untested | Editor and applicable project tools. Review workspace trust. |
| Codex Desktop, VS Code, Antigravity and Antigravity IDE / primary environments | Executables found. Dedicated loading and behavior untested | Host access permissions. Use manual adapter first. |
| Codex command and Copilot / assistants | Executable and shim respectively. No login test | Check provider and workspace scope. |
| Gemini CLI, Claude, Cursor / secondary assistants | Not found on initial command path | May exist elsewhere. Confirm before installation. |
| node_repl and Sanity / MCP | Names observed in Codex and VS Code configuration respectively. No connectivity tests | Confirm server identity, permissions and data destination. |
| Neon skills / database services | Local SKILL.md files for neon, neon-ai-gateway, neon-auth, neon-functions, neon-object-storage, neon-postgres and neon-realtime | Compatible skill reader. No database access inferred. |
| Sanity skills / content | sanity-best-practices and sanity-migration skill files present | Read instructions first. Content changes require authorization. |
| Document, PDF, spreadsheet, presentation, visual and image tools | Session capabilities listed. Word export used for review | Host-specific runtimes. Check confidentiality. |
| Clerk, Sites, ChatGPT Space / connected-service tools | Session interfaces advertised. Accounts and scopes untested | Verify access separately. Avoid publishing. |
| Ponytail and RTK / unresolved | No matching initial command or inspected local skill. Purpose, dependencies and compatibility unknown | Confirm exact project and publisher before use. |
| Gitleaks, Semgrep, Ruff, ESLint CLI / quality checks | Not found on initial command path. Local project dependencies unexamined | Select by stack. Basic local scan cannot certify secret absence. |
