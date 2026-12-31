# AirAccess AI development guide

Write readable Python for an MCA student who will explain the code in a viva. Use descriptive names, direct control flow, small functions and short English comments only where the reason is unclear. Avoid unnecessary layers, generated boilerplate, duplicate logic and extra dependencies. Explain each changed file in plain language. Include tests and report anything left unverified.

Keep camera processing offline. Never record frames or send them to a server. Start in preview, require explicit activation for system input and preserve pause, exit and tracking-loss safeguards. Run python -m unittest -v and verify hardware behavior separately on Windows.
