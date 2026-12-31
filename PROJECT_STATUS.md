# AirAccess AI project status

**Current version v0.5 · Phase 4 · Awaiting Manual Verification**

| Phase | Version | Module | Assigned tool | Status | Next phase |
|---|---|---|---|---|---|
| 0 | v0.1 | Initial Prototype | Completed prototype | Completed prototype | 1 |
| 1 | v0.2 | AirMouse | Codex | Implemented, awaiting manual verification | 2 approved |
| 2 | v0.3 | AirType | Codex | Implemented, awaiting manual verification | 3 approved |
| 3 | v0.4 | AirHead | Codex | Implemented, awaiting manual verification | 4 approved |
| 4 | v0.5 | AirClick | Codex | Implemented, awaiting manual verification | 5 after approval |
| 5 | v0.6 | AirVoice | Codex | Pending approval | 6 |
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

**Phase 1 handoff** — Hardware verification remains open. Phase 2 was approved separately before these checks were completed.


## Phase 2 · v0.3 · 2026-12-31

**Status** — Implemented, awaiting manual verification. The existing Python 3.12.10 environment and package pins were reused. No previous app was running at baseline.

**Features** — Five-row QWERTY keyboard with numbers, punctuation, shifted symbols, case controls, caret editing and practice-only Clear. Pinch selects once, editing keys repeat on hold, and dwell shows progress. Size, spacing, reach, sound and flash are adjustable. The same camera session serves Preview, AirMouse, Practice and System.

**Verification** — All 19 baseline tests passed before edits. All 42 passed after implementation, including the 19 original tests. Added coverage for layout boundaries, rendering, editing, modifiers, pinch and dwell, repeat limits, explicit activation, zero mouse output during typing, focus changes, blocked input, tracking loss, pause, exit, paired Windows events and overlay handles. OS actions were mocked. Protobuf import deprecation warnings remain.

**Live practice check** — In the first 10-second run, 289 frames were processed, 228 had usable landmarks and 221 mapped to a key. Pinning failed. After fixing the pointer-sized Windows handle, pinning and unpinning succeeded in a separate five-second check with 143 frames, 92 usable hands and 84 frames over a key. These counts do not measure selection accuracy. No frames or practice text were saved. No real Windows keyboard or mouse actions were sent.

**Decisions** — UI and hit testing share rectangles. The keyboard accepts normalized positions from any pointing source. T selects Practice, S requests target selection and a fresh F8 with a tracked open hand selects the external foreground control. Windows stacking changes avoid activation. Check the target on the safety thread, on each frame and just before delivery. Batch key down and up with SendInput. Local Shift and Caps reset with mode or tracking changes. System text is never copied to the practice field or logged.

**Limits** — Windows may block injection or an app may ignore Unicode. Focus polling cannot distinguish every browser field or prevent a change in the instant before delivery. Physical shortcuts also reach the active app. Enter may submit a form. Acknowledgment does not confirm text insertion. Real delivery, modifier handling in recipient apps, audio, comfort and accuracy need supervision.

| Changed file | Purpose |
|---|---|
| airtype.py (new) | Defines the keyboard, selection timers and practice editor. |
| keyboard_view.py (new) | Draws the keyboard, status, feedback and live thumbnail. |
| windows_input.py (new) | Checks Windows focus, pins the preview and sends paired key events. |
| core.py | Adds keyboard settings and holds a typing target steady during a pinch. |
| control.py | Separates practice, target selection and system output from AirMouse. |
| main.py | Connects the view and settings to the shared camera loop. |
| test_airtype.py (new) | Covers keyboard behavior, rendering and Windows safeguards. |
| README.md | Documents v0.3 setup, activation, controls, accessibility and limitations. |
| PROJECT_STATUS.md | Preserves prior history and adds Phase 2 evidence and pending checks. |

### AirType manual checklist

- [ ] Launch in Preview. Press T and practice mixed case, digits, punctuation and Space. Check insertion, Backspace, Delete, arrows, Tab, Enter and Clear. Verify no external edits.
- [ ] Check both hands, dwell progress, duplicate prevention, controlled repeat, keyboard width, key spacing, flash and optional sound.
- [ ] Open a disposable blank Notepad document. Press T then S in AirAccess. Focus the blank document, keep the hand open over the header, tap F8 and check SYSTEM ON and the title. Type a short test sentence. Confirm focus and correct characters.
- [ ] Change windows, close the target and hide the hand in separate trials. Check output stops, no automatic restart and no stuck modifiers. Check F9, P and Esc. Repeat with a disposable Word document or a local browser test field if available.
- [ ] Switch between M and T during a drag. Confirm release, no simultaneous output and a single camera session. Record failures before marking either phase verified.

**Phase 2 handoff** — Phase 3 was approved separately. External typing and Phase 1 Windows mouse actions remain pending supervised manual verification.

## Phase 3 · v0.4 · 2026-12-31

**Status** — AirHead implemented, awaiting manual verification. Python 3.12.10 and existing dependencies were reused. No previous AirAccess process was running.

**Implemented** — H switches between hand and head Preview. N samples neutral with starting ranges. C collects forward, left, right, up and down. M explicitly activates the selected pointer. D outside head typing toggles optional dwell clicking and stops output. T uses the existing AirType keyboard with the selected source. S and F8 preserve external target checks. P, F9 and Esc remain available.

**Decisions** — Use one camera and one active detector. Compare cheek and forehead-to-chin landmark depths to estimate yaw and pitch in the mirrored image. Map each calibrated direction absolutely with independent sensitivity, a neutral dead zone, smoothing and a five-pixel screen inset. This avoids drift at rest. Calibration takes medians of stable samples. Numerical settings last only for the current session. No face identity matching, stored frames or landmark recordings. Keep a physical pause option instead of treating everyday head motion as a command.

**Automated checks** — 42 baseline tests passed. All 64 passed after implementation, including 22 new tests. Coverage includes mirrored and translated landmarks, angle signs, invalid samples, both calibration paths, interruption, sensitivity, dead zone, smoothing, edge limits, startup dwell suppression, cooldown, face continuity, multiple faces, reactivation, global controls, protected typing and detector cleanup. Mouse and keyboard events were mocked. Protobuf import deprecation warnings remain.

**Live evidence** — Preview only, no Windows input. Counts include camera capture, tracking and rendering. They are not measures of control accuracy or end-to-end latency.

| Check | Frames / time | One usable face | Result |
|---|---|---|---|
| Initial full routine | 592 / 20.03 s | 591 | Rejected an unsteady sample. Retry logic added. |
| Revised full routine | 832 / 28.03 s | 812 | Lost tracking during the first step. Output remained off. |
| Quick neutral and head Practice | 382 / 13.06 s | 349 | Quick calibration succeeded. Keys highlighted in 58 frames. No mouse calls. |

**Open limitations** — A five-position live calibration has not yet succeeded. Direction, reach, deliberate selection accuracy, dwell comfort, real cursor output and real typing remain unverified. Camera interruptions can require restarting calibration. The continuity guard cannot identify users or detect every possible face substitution. Physical activation and emergency controls may require a helper. The browser focus and Windows privilege limitations from Phase 2 still apply.

| Changed file | Purpose |
|---|---|
| airhead.py (new) | Estimates orientation, checks continuity and handles calibration, mapping and click timing. |
| core.py | Adds settings and makes dwell tolerance adjustable. |
| control.py | Separates hand and head input and reuses protected typing, mouse and stop controls. |
| main.py | Switches detectors, displays head feedback and validates command-line settings. |
| keyboard_view.py | Shows the selected source and head-specific typing instructions. |
| test_airhead.py (new) | Tests head behavior with synthetic landmarks and mocked operating-system actions. |
| README.md | Adds v0.4 controls, setup, limitations and architecture while keeping earlier changelogs. |
| PROJECT_STATUS.md | Records Phase 3 results, previous pending checks and next approval. |

### AirHead manual checklist

- [ ] Launch in Preview. Use H and N with one face visible. Confirm the dot follows each gentle direction and rests at the center. Check no system output during setup.
- [ ] Press C and complete all five comfortable positions. Try interruption and invalid ranges. Confirm safe cancellation and successful recalibration.
- [ ] Open a blank Paint canvas under supervision. Use M to test real movement with dwell off. Check reach, jitter, comfort, opposite directions and screen limits.
- [ ] Press D, check dwell status and reactivate with M. Confirm no click at rest on startup, one click after intentional movement and a new click only after leaving the target.
- [ ] Test tracking loss, a second face, P, F9, Esc and window close separately. Check no unintended reactivation and verify the webcam can reopen.
- [ ] Use T to practice repeated letters, Shift, Caps and editing. Check that no simultaneous mouse events occur. Switch with H and retest hand control.
- [ ] Only with explicit supervised approval, use a disposable blank document for T, S, field focus and F8. Verify typing and check that switching targets stops output.

**Phase 3 handoff** — Phase 4 was approved separately. Full live five-position calibration and real Windows mouse and typing checks remain open.

## Phase 4 · v0.5 · 2026-12-31

**Status** — AirClick implemented, awaiting manual verification. The existing Python 3.12.10 environment was reused. No previous AirAccess process was running. No new dependencies or personal configuration files.

**Implemented** — Eye openness and blink timing from the active Face Mesh, guided session calibration, stable-target selection, a one-use mouse action menu, blink-controlled AirType and optional adaptive dwell. The preview shows individual eye ratios, states, timing, selection mode and calibration prompts. Activation remains explicit. Emergency keyboard controls remain available.

**Decisions** — Six mirrored landmarks per eye supply a size-normalized ratio. Open-eye medians set individual thresholds. Two natural and two deliberate blink durations must separate before the detector can be enabled. A longer blink selects only after both eyes reopen. The pointer stays at its last open-eye position. Movement, changed keys, stale or missing samples and tracking loss cancel candidates. Long closure cancels and can optionally pause. R offers left, right or double without requiring rapid blinking. Right and double reset to left after use. A enables bounded extra dwell time based on drift. No winks or identity recognition.

**Automated evidence** — All 64 baseline tests passed before edits. All 100 tests passed after implementation, including 36 new tests with synthetic landmarks, controlled timing and mocked OS input. Coverage includes invalid measurements, calibration through Preview, overlap rejection, timing boundaries, reopening, cooldown, prolonged closure, target locks, all three mouse actions, adaptive and fixed dwell, keyboard selection, focus loss, mode changes, stops and cleanup. Dependency check passed. Protobuf import deprecation warnings remain.

**Live evidence** — The local preview processed 441 frames in 15.00 seconds with one usable face and valid eye pairs in all 441 frames, averaging 29.4 FPS. Prior AirHead preview runs ranged from about 29.2 to 29.7 FPS. These separate runs are not a controlled performance benchmark. System output stayed off and the mock mouse received zero calls. No camera images or eye records were saved. This check measured landmark availability only.

**Known limitations** — No supervised live blink calibration or intentional blink recognition test has been completed. Natural and deliberate closures can overlap. Glasses, lighting, partial obstruction and head movement can affect the mesh. A stable-looking measurement cannot establish intent. No claim of click accuracy, usability or clinical effectiveness. Physical activation and emergency controls may require a helper. Real cursor movement, mouse clicks, external typing and full live head calibration remain pending from earlier phases.

| Changed file | Purpose |
|---|---|
| airclick.py (new) | Measures eyelids, calibrates blink timing and computes bounded dwell delays. |
| test_airclick.py (new) | Tests simulated eye samples and selection behavior without real input. |
| core.py | Provides preferences, cooldown and shared dwell progress. |
| airhead.py | Holds the pointer during blinks and handles the action selector. |
| airtype.py | Adds optional adaptive timing to the existing keyboard. |
| control.py | Coordinates setup, selection and protected output, including cancellation. |
| main.py | Reuses the live mesh, checks eye image quality and draws feedback. |
| keyboard_view.py | Identifies the active typing method and blink state. |
| README.md | Explains setup, manual use, settings and limits while preserving earlier releases. |
| PROJECT_STATUS.md | Records evidence and outstanding verification for each phase. |

### AirClick manual checklist

- [ ] With assistance as needed, open Preview. Press H, N or C to calibrate the head, then E. Follow the eye prompts with comfortable movements. Check that setup cannot move, click or type into Windows.
- [ ] Press B. Test ordinary blinks first in Preview. Record false detections, missed deliberate blinks and the displayed timings. Check that acceptance occurs only on reopening. If classifications overlap, stop and use dwell.
- [ ] Press T for local Practice. Test key highlighting, Shift, Caps, punctuation and corrections. Move across a key boundary during a candidate and verify cancellation. Check that no mouse click is sent.
- [ ] In a supervised blank Paint canvas, try M and check direction, movement and one deliberate left click. Refocus AirAccess and test R with each menu option, followed by M. Confirm right and double return to left.
- [ ] Compare D and A with stable holds and slight drift. Verify no stationary repetition, cooldown and cancellation on larger movement.
- [ ] Separately test a second face, loss of face or eye visibility, P, F9, Esc and closing the window. Verify no output after recovery without activation.
- [ ] Only with approval and supervision, use a disposable Notepad document for T, S, field focus and F8. Verify typing stops on target changes. Record comfort and remaining assistance needs.

**Next** — Phase 5 AirVoice awaits approval. No speech recognition, custom training, final integration or premium UI work was started.
