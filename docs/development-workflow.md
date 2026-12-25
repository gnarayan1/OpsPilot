# Development workflow — VS Code and Codex

Open the OpsPilot folder itself as the workspace root, rather than Jobs. Use the Codex integration for editing, terminal commands, tests, diffs and repository management. Keep this conversation for architectural discussions, learning and historical context if helpful. Both can work on the same local files; do not simultaneously edit the same files in multiple sessions.

Start new sessions by asking the assistant to read README.md, AGENTS.md, and latest docs/journal entry. These are durable project context, independent of the current chat history.

Do not publish or configure GitHub remotes without owner approval. Keep the initial repo private, sanitize before publication, and scan for secrets before commit/push. No live AWS actions without verifying the intended sandbox profile, safeguards and explicit approval. Read project-specific AGENTS.md and relevant installed AWS skills before implementing.

Use explicit profile opspilot, no cloud deployment or paid experiment until Phase 0 gates are verified; record actual outcomes and costs in journal.
