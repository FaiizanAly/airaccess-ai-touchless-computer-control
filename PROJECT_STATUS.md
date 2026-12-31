# AirAccess AI project status

**Current version v0.2 · Phase 1 · Awaiting Manual Verification**

| Phase | Version | Module | Assigned tool | Status | Next phase |
|---|---|---|---|---|---|
| 0 | v0.1 | Initial Prototype | Completed prototype | Completed prototype | 1 |
| 1 | v0.2 | AirMouse | Codex | Awaiting Manual Verification | 2 after approval |
| 2 | v0.3 | AirType | Codex | Pending | 3 |
| 3 | v0.4 | AirHead | Codex | Pending | 4 |
| 4 | v0.5 | AirClick | Codex | Pending | 5 |
| 5 | v0.6 | AirVoice | Codex | Pending | 6 |
| 6 | v0.7 | AirGesture and Custom ML Training | Codex | Pending | 7 |
| 7 | v0.8 | Accessibility and Integration | Codex | Pending | 8 |
| 8 | v0.9 | Performance and Core Testing | Codex | Pending | 9 |
| 9 | v0.10 Beta | macOS-inspired Liquid Glass UI | Antigravity | Pending | 10 |
| 10 | v0.11 Beta | Final Integration and Usability Testing | Antigravity | Pending | 11 |
| 11 | v1.0 | Stable Windows Release | Antigravity and Codex | Pending | Maintenance |

For each pending row, implementation, verification and file changes are empty. Automated tests have not run for that phase. Manual acceptance checks remain to be defined and performed. Issues are unassessed. Decisions are deferred except for the shared guides. Replace these defaults with a dated phase record when work begins. Include implementation, evidence, tests, remaining checks, issues, files, decisions and next steps.

## Phase 0 · v0.1

The delivered prototype included hand tracking, a preview dot, practice typing, pinch, dwell and optional primary-screen control. Baseline files were core.py, main.py, test_core.py, requirements.txt, README.md, AGENTS.md and ANTIGRAVITY.md. All six original tests passed on Python 3.12.10. Simulated frames showed zero moves in Preview, a move after M with a tracked hand and a return to Preview on the first missed frame. Live input was unconfirmed. The decision to require opt-in input carries forward into AirMouse.

## Phase 1 · v0.2

**Implemented** — See the [gesture table](README.md#-first-session). Includes index movement, left, right and double click, hold, drag, drop, scroll, dwell, adjustable tracking and visible state. Practice typing remains local.

**Verified by software** — Python 3.12.10 in .venv, pip 26.3.1, unchanged package pins, pip check clean. All 19 unittest cases passed. Coverage includes mapping, jitter, smoothing, scaled and reflected landmarks, gesture timing, conflict handling, dwell rearming, mocked mouse dispatch, pause, resume, held activation key, global key logic, stale frames, loss, corner release and simulated disconnect during drag. MediaPipe processed a synthetic blank frame and OpenCV rendered a preview in memory. No OS input was sent. Protobuf emitted deprecation warnings during import.

**Live webcam** — Initial camera access was denied. On recheck Windows reported Allow and the default camera opened. The agent did not change privacy settings. A 12-frame smoke test passed. A separate 15-second offline run processed 443 mirrored frames, with usable hand landmarks in 282 and an index x range of 0.175 image widths. No frames were saved. Hand visibility was uncontrolled, so these counts do not measure accuracy or full application FPS.

**Known issues** — The visible interface and real Windows input still need supervised checks. Live accuracy, false clicks, latency and accessibility remain unmeasured. Single primary display, one hand, five-pixel inset. A single missed hand pauses output. Driver stalls can delay UI shutdown.

**Decisions** — Mirror once, scale gaps by palm width, freeze the target while pinching, click on release and separate dwell from pinch. Require an open hand and M after loss. Check P, Esc and frame age independently of camera reads. Keep the UI replaceable.

| Changed file | Purpose |
|---|---|
| core.py | Measures the hand, filters movement and recognizes gestures. |
| control.py (new) | Manages activation, Windows output and safe release. |
| main.py | Runs tracking, shows feedback and cleans up resources. |
| test_core.py | Checks rules and simulated Windows behavior. |
| README.md | Explains installation, use, safety and development. |
| AGENTS.md | Sets permanent development and reporting rules. |
| ANTIGRAVITY.md | Records future UI and handoff requirements. |
| .gitignore (new) | Excludes environments, caches, credentials and build files. |
| PROJECT_STATUS.md (new) | Records progress and evidence across phases. |

### Manual checklist

Use the [launch instructions](README.md#-install-and-launch). Keep a physical keyboard and mouse within reach. Record pass or fail and observed problems for each step.

- [ ] Check Windows Camera access and desktop app permissions. Close other webcam apps. Launch and verify Preview, landmarks, dot, FPS and zero Windows movement or clicks. Start with a closed pinch and confirm it does nothing.
- [ ] With each hand, check mirrored direction, centre, four edges, steady targets and shorter reach settings. Press T and practice HELLO, Space, Delete and Enter. Press P.
- [ ] Open blank Paint. Focus the preview, show an open hand and tap M. Confirm MOUSE ON and real pointer movement. Make isolated dots and a continuous drag line. Check release ends the line.
- [ ] In disposable Notepad text, check right-click menu, double-click word selection and scrolling both ways in a long document. Check that ambiguous pinches do nothing. Count missed and extra actions over ten trials per gesture.
- [ ] Focus preview and press D. Confirm output stops. Reactivate over a safe canvas, check one dwell per resting point, rearm by moving and repeat with --dwell-seconds 2.
- [ ] During separate drags, hide the hand and hold P with Paint focused. Confirm release, no movement after recovery and explicit M to resume. Hold Esc with Paint focused and confirm release and exit.
- [ ] Relaunch separately for window close, physical corner fail-safe and safe camera disconnect if available. Confirm no stuck button and that the camera can reopen. Record FPS, lighting, display scaling, comfort and any tracking interruptions.

**Next** — Resolve hardware findings, record results and obtain approval before phase 2. No system-wide typing or final interface work has begun.

