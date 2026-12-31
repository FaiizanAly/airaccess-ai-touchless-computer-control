# AirAccess AI development guide

Write readable Python for an MCA student who will explain the code in a viva. Use descriptive names, direct control flow, small functions and short English comments only where the reason is unclear. Avoid unnecessary layers, generated boilerplate, duplicate logic and extra dependencies. Explain each changed file in plain language. Include tests and report anything left unverified.

Keep camera processing offline. Never record frames or send them to a server. Start in preview, require explicit activation for system input and preserve pause, exit and tracking-loss safeguards. Run python -m unittest -v and verify hardware behavior separately on Windows.

## Permanent workflow

Read README.md, PROJECT_STATUS.md, ANTIGRAVITY.md and requirements.txt before edits. Inspect the workspace and establish the baseline with Python 3.12 exclusively in .venv. Use the existing pins unless compatibility requires a documented change. Work only on the approved phase. Preserve working behavior and unrelated files. Never commit, push, publish or release without explicit permission.

Keep the code understandable in an MCA viva. Prefer small functions, descriptive names, direct control flow and brief English comments explaining non-obvious calculations. Avoid duplicate logic, unnecessary classes, dependencies, boilerplate, decorative banners, fake features and placeholders. Keep configuration, gesture rules, system output and application state independent of rendering. Keep processing local, use no paid services and measure before making performance claims. Target 8 GB RAM and integrated graphics.

Keep explicit activation, pause, global emergency stop, corner fail-safe and button release on tracking loss, errors and exit. Mock system input in automated tests. Use synthetic frames. Test live hardware only under safe supervision. Report failures, limitations, changed files in plain language, launch commands and pending manual checks. Wait for approval before starting the next phase.

## Interface and documentation

Keep the preview lightweight until phase 9. Follow ANTIGRAVITY.md for the later PySide6 Liquid Glass design, real refraction, light and dark themes, keyboard access, high contrast, reduced motion and transparency.

Update PROJECT_STATUS.md each phase with version, status, implemented and verified features, automated results, manual checks, issues, files, decisions and next phase. Require verification before completion. Update README.md after every phase, including the version badge, features, installation, gesture table, roadmap, version-specific What's New, limitations and collapsed 🛠️ Developer Documentation. Keep the user guide first and preserve useful content. Never invent evidence or license claims.
