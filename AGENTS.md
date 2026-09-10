# Repository development

This repository distributes a reusable operating and improvement procedure for business agents.

- Preserve existing user and sibling-agent work; edit only the task's files.
- Keep business-specific data, credentials, runtime memory, and live operation receipts out of this repository.
- The installed project entry point is `templates/AGENTS.md`. Keep it consistent with `core/`, `templates/project.md`, and the installer.
- Installation must preserve existing project instructions and project-owned settings. Refuse conflicting edits to managed files rather than overwrite them.
- Never modify agent global settings, runtime directories such as `.gjc`, or `.env` files as an installation shortcut.
- Distinguish installing instructions from proving an agent follows them. Document-only rules do not enforce service permissions or idempotency.
- Before publishing installer changes, exercise its CLI with a new project, existing instructions, repeated installation, a managed-file conflict, and a symlink target. Use temporary fixtures; do not run live business operations.
- Update the version and documentation together when the distributed contract changes.
