# AirAccess AI

**Use a webcam to point, click and type on Windows with hand or head movement.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Version](https://img.shields.io/badge/version-v0.5-185ABD)
![Platform](https://img.shields.io/badge/platform-Windows-0078D4)
![Offline](https://img.shields.io/badge/processing-offline-087F5B)
![Status](https://img.shields.io/badge/status-awaiting%20hardware%20tests-B45309)

Using a physical mouse can be difficult for people with limited grip or fine motor control. AirAccess AI uses a webcam to follow a fingertip or a gentle turn of the head. People who find pinching difficult can try holding still or using a calibrated blink to select.

AirAccess AI is an experimental assistive input option for people who can comfortably move one hand or their head in view of a camera. It has not been clinically validated. **Windows typing, mouse actions and gesture comfort still need live testing.** Keep a keyboard and a conventional pointing device within reach.

## ✨ What's New in v0.5

**AirClick** adds deliberate blink selection to AirHead and AirType. A menu lets you choose a right-click or double-click without learning extra blink patterns. Optional adaptive dwell gives you more time when the pointer drifts. Fixed dwell remains available.

The webcam preview measured both eyes in a live check. Simulated tests cover the selection rules. **Personalized blink recognition, real Windows clicks and external typing still need supervised testing.** Natural and deliberate blinks can overlap. Use Practice first and keep a physical stop control within reach.

## ✨ What's New in v0.4

**AirHead** lets you steer a pointer and use the AirType keyboard with head movements. Choose quick neutral calibration or set your own comfortable limits in four directions. You can enable dwell clicking separately from movement. A missing, uncertain or second detected face stops active output.

Live checks confirmed facial landmarks, quick calibration and head-based key highlighting. The five-position routine passed simulated tests but has not completed a live trial. **Real Windows cursor actions and external typing with either input method still need supervised verification.** You may need a keyboard or a helper to activate, pause or stop control.

## ✨ What's New in v0.3

**AirType** adds a five-row keyboard for practicing locally and typing into a Windows app you choose. Aim with your index finger and select with a pinch or dwell. A yellow key shows your selection. A green border acknowledges a key action. You can adjust the size, spacing and feedback.

Live webcam tracking, key highlighting and keeping the keyboard on top have been checked on Windows. Automated tests simulate keyboard events. **Delivery into real applications is still awaiting supervised verification.**

## What's new in v0.2

- Practice with a mirrored preview, hand landmarks, a tracking area and a pointer dot. The status bar shows the gesture, mouse state, dwell setting and measured frame rate.
- Try right click, double click, drag and vertical scrolling alongside left click and dwell.
- Adjust reach, pointer response and dwell time. Tracking loss pauses output and cancels a drag.
- The original practice keyboard remains available. Its text stays in the app and disappears on exit.

A live webcam check confirmed hand landmarks and changing fingertip coordinates. Gesture rules and simulated mouse output have automated coverage. Preview never sends mouse input. Camera frames stay in memory on your computer. AirMouse does not record or upload them.

## 🪟 Install and launch

You need Windows, 64-bit Python 3.12, a webcam and a keyboard. Internet access is needed to install packages. No microphone, paid service or dedicated graphics card is required for this phase.

1. Extract the project. Open PowerShell in the folder containing main.py.
2. In Windows Settings, search for **Camera privacy settings**. Check **Camera access** and **Let desktop apps access your camera**. Close other programs using the camera.
3. Run these commands once. If the project already has a Python 3.12 environment, skip the first line.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If the launcher misses an existing per-user Python 3.12 installation, use this first line instead.

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv
```

**Launch** from the same folder each time.

```powershell
.\.venv\Scripts\python.exe main.py
```

## 👁️ AirClick

### Set up your eyes in Preview

1. Sit comfortably in even light with both eyes visible. Focus AirAccess. Press **H** for head tracking, then **N** to set neutral or **C** for [full head calibration](#calibrate-in-preview).
2. Press **E**. Mouse and keyboard output stop. Look naturally toward the screen while the app takes 24 open-eye samples. EAR is a measure of eyelid opening for each eye.
3. At the next prompt, blink naturally twice. When prompted again, make two comfortable, slightly longer blinks with a rest between them. Do not squeeze or force a long hold. **P** cancels. If the readings overlap, tracking drops or setup times out after 60 seconds, retry E or choose dwell.
4. When **Eyes ready** appears, press **B**. Check for **Blink** and the minimum time displayed beside it. Stay in Preview and check ordinary blinking first. If ordinary blinks register as intentional, keep system input off and recalibrate or use dwell.

E starts a fresh eye calibration. It clears the old eye profile. Closing the app clears both head and eye calibration. No images, eye measurements or landmark recordings are written to disk.

### Select an action

Keep your head steady over the target before blinking. The pointer freezes during a candidate blink. Both eyes must reopen before an action can fire. A changed target, unreliable tracking or an overlong closure cancels the attempt.

| Goal | Controls |
|---|---|
| Test blink selection safely | With Blink selected, press **T**. Aim at a key, settle, then blink deliberately and reopen. A green border confirms a key action. Try Shift, Caps, editing and numbers. |
| Left-click | In head Preview with Blink selected, open both eyes, hold steady, then tap **M**. Check **MOUSE ON**. Aim, settle and complete one deliberate blink. |
| Right-click or double-click | Refocus AirAccess and press **R** in blink mode. Output stops. Move the head pointer and hold over the desired third of the screen, or press **1** left, **2** right or **3** double. Check the selected action in Preview. Press **M** to activate. One accepted blink performs it, then the action returns to left-click. |
| Blink type in an app | With supervision, use a disposable blank Notepad document. From blink Practice press **S**, focus the text field and tap **F8** with eyes open. Confirm **SYSTEM ON** and the title. Blink selects a key only. It cannot click the mouse during typing. |
| Switch selection | **B** toggles blink selection after calibration. Turning it off returns to movement only for the head pointer or fixed dwell for head typing. **D** selects fixed dwell from blink or adaptive mode. **A** toggles adaptive and fixed dwell. Changing method stops Windows output. Reactivate explicitly. |
| Pause and quit | Hold **P** or **F9** during head control, or hold **Esc** to exit. If tracking fails, check Preview before activating again. Physical controls or a helper are still needed for setup and reliable emergency stopping. |

The optional **--pause-closed** setting pauses blink mode on prolonged closure. Without it, an overlong closure cancels that blink. This experimental option is not a substitute for the keyboard stop controls. No wink gestures are used.

### Adaptive dwell

Press **A** in hand or head mode to enable adaptive dwell. Hold over a target while the progress indicator fills. With default settings a steady hold takes 1.2 seconds. Drift can add up to 0.4 seconds. Moving beyond the tolerance restarts the hold. Move away after a click to select again. In AirType, visit a different key before repeating a dwell selection. Press **A** again for fixed dwell. A longer delay cannot guarantee that an unwanted selection will be avoided.

## 🧭 AirHead

Start with one face in view, even lighting and a comfortable posture. Keep the whole face visible. Use a keyboard or ask a helper to handle the shortcuts. The app always starts in hand Preview.

### Calibrate in Preview

1. Focus AirAccess and press **H**. Confirm **AirHead** and **OFF**. The green dots show the tracked face.
2. Look toward the screen in a relaxed position. Choose **N** for quick setup or **C** for the full routine. Both stop output and clear the old calibration.
3. **N** samples only your neutral position. **C** guides you through forward, left, right, up and down. Follow each prompt with a small comfortable turn or nod. There are two seconds to settle before each 12-sample hold. No need to strain or move as far as possible.
4. Wait for **Calibrated**. The cross marks screen center. Check the dot moves in the same direction as your head and rests near the cross when you return to neutral. If tracking drops or the range is rejected, try N or restart with C. **P** cancels calibration.

Calibration stays in memory for this session. Recalibrate if you move the camera or change seats. Closing the app clears the settings. No face images or landmark recordings are saved.

| Goal | With AirHead selected |
|---|---|
| Move the Windows pointer | After calibration, face forward briefly and tap **M**. Check **MOUSE ON**. Turn left or right and nod slightly up or down. |
| Left click | Outside typing, **D** switches dwell on or off and returns to Preview. Wait briefly and press **M** again. Move away from the starting point, then hold steady as the green ring fills. |
| Click again | Move away from the last click and settle over a target. A default 0.6-second cooldown follows each click. |
| Practice typing | Press **T**. Move from your starting position onto a key and let its bar fill. Head typing uses dwell by default. Choose B after eye calibration for blink selection. Visit another key before repeating a letter. |
| Type in a selected app | In Practice press **S**, focus the disposable text field, keep your face visible and tap **F8**. Check **SYSTEM ON** and the target title. Move onto the intended key. No mouse clicks are sent during typing. |
| Pause or exit | Hold **P** or **F9** to pause active output. Hold **Esc** to exit. A helper can operate these keys while you use the pointer. |
| Return to hand tracking | **H** switches input sources, stops active output and returns to Preview. Press **T** for hand typing or open your hand and press **M** for AirMouse. |

If tracking is lost, another face is detected, or the tracked position changes abruptly, output stops. Returning to view does not resume Windows input. Check the preview and use **M** again for cursor control or repeat **T → S → focus field → F8** for system typing. Physical pause and exit keys remain important. No head gesture is reserved for emergency stop.

## ⌨️ AirType

### Practice first with hand tracking

1. Focus AirAccess and press **T**. The Practice field stays in memory while the app is open. It never sends keys to Windows. **Clear** erases only this field.
2. Keep your fingers apart and guide the highlighted key with your index fingertip. Move down from the header into the keyboard. Use either hand.
3. Pinch thumb and index for at least 0.09 seconds and release. Open fully for at least 0.12 seconds before your next pinch. A long pinch selects once, with repeats only for the editing keys below.
4. For hands-free selection without pinching, press **D** in Practice. Hold still over a key until the bar fills. Visit a different key to rearm. D toggles back to pinch.

| Keys | Action |
|---|---|
| A–Z, 0–9 | Type lowercase letters and numbers by default. |
| Shift, Caps | Shift changes the next key. Caps toggles letter case. Together they give lowercase letters. Active modifiers are highlighted. |
| Punctuation and symbols | Use the visible punctuation keys or Shift for symbols such as ! @ # $ % & * ( ) ? and braces. Labels change with Shift. |
| Space, Enter, Tab | Insert a space, line break or tab in Practice. In apps, Enter can submit and Tab can move focus. |
| Left, Right | Move the caret. |
| Backspace, Delete | Remove the character before or after the caret. Hold either key or an arrow to repeat after a delay. |
| Clear | Erase practice text. Hidden during system typing. |

### Type in a Windows app with hand tracking

Use an empty, disposable Notepad document for the first test. Keep the keyboard beside your document so you can see the result.

1. In AirAccess press **T** and choose pinch or dwell with **D**. Press **S** to enter **Select target**. No keys are sent yet.
2. Click the intended text field in Notepad. Leave that app focused. Keep an open hand in view and tap **F8** deliberately. If the laptop uses media keys, try **Fn + F8**.
3. Check **SYSTEM ON** and the target title. Keep your finger over the header until ready, especially with dwell. Point and select without clicking the AirAccess window. The app does not keep a copy of system text.
4. Hold **F9** or **P** to pause, or hold **Esc** to exit. Refocus AirAccess and press **T** for Practice or **M** with an open hand for AirMouse. To resume system typing, repeat **T → S → focus field → F8**.

**Focus safety.** A detected target change, lost hand, stalled tracking or rejected input stops system typing. The app does not switch focus back. Do not use passwords or sensitive fields. Avoid system prompts and elevated apps. Some programs ignore simulated input. The green border confirms the action was processed, not that the app inserted text. Browser fields or tabs can share one Windows control, and focus can change between the final check and delivery. Pause before moving between fields or tabs. Physical shortcuts including F8, F9, P and Esc may also reach the focused app. Use F9 to avoid typing a literal P.

## 🖐 First session

These AirMouse controls apply in hand mode. Press **H** if the preview shows AirHead.

Open a blank Paint canvas. Keep the preview focused and show one open hand in even light. Move your index finger within the outlined rectangle. Check that the dot follows and **Mouse off** is visible. Practice gestures here before pressing **M**. Wait for **Move**, press **M** once, then keep the hand open until tracking resumes. Check for **MOUSE ON** before expecting Windows movement.

| Goal | Gesture or key |
|---|---|
| Move | Keep fingers apart and guide the dot with your index fingertip. Either hand can be used. |
| Left click | Touch thumb to index for about 0.1–0.4 seconds, then open. |
| Right click | Pinch thumb and middle finger briefly, then open. |
| Double click | Pinch thumb and ring finger briefly, then open. |
| Hold | Keep thumb and index pinched until **Drag** appears at about 0.45 seconds. |
| Drag and drop | Move while holding the pinch. Open to drop. |
| Scroll | Pinch thumb and little finger for at least 0.15 seconds. Move the hand up or down with the index extended. Open to finish. |
| Dwell click | Press **D** to switch between dwell and pinch. In dwell mode hold the open hand steady for 1.2 seconds, then move away to rearm. |
| Activate or resume | Focus the preview, open your hand and tap **M**. |
| Pause | Hold **P** until mouse output stops, even in another app. |
| Emergency stop | Hold **Esc** even outside the preview. Closing the preview also exits. |
| Practice typing | Press **T** to leave mouse mode and open AirType Practice. **P** leaves practice. |

Open fully between gestures for at least 0.12 seconds. Touch only one fingertip at a time. Dwell replaces pinch actions. Switching with D while active turns mouse output off. Press M again only when ready for automatic clicks.

## Safety and adjustments

- Hiding your hand, missing a detection or going over 0.4 seconds without a tracking update pauses active control. For AirMouse, show an open hand and tap M again. For AirType, repeat the target selection steps. Camera read failure ends the session.
- The PyAutoGUI corner fail-safe stays enabled. Move a physical pointer to a primary-screen corner to trigger it on the next mouse operation. Hold Esc if needed. A stalled camera driver may delay window closure.
- Try a smaller movement area or longer dwell time with the following optional launch settings. D still turns dwell on.

```powershell
.\.venv\Scripts\python.exe main.py --area 0.65 --sensitivity 1.1 --smoothing 0.35 --dwell-seconds 1.6
```

| Setting | Default | Adjustment |
|---|---|---|
| --area | 0.70 | Fraction of the image used, from 0.2 to 1. Smaller requires less reach. |
| --sensitivity | 1 | Higher covers more screen per movement. Range from the area value to 3. |
| --head-x | 1.0 | Horizontal head sensitivity from 0.25 to 3. Higher needs less movement. |
| --head-y | 1.0 | Vertical head sensitivity from 0.25 to 3. |
| --dead-zone | 1.5 | Ignore small movements around neutral, from 0 to 8 estimated degrees. |
| --dwell-radius | 0.025 | Pointer and adaptive keyboard dwell tolerance from 0.005 to 0.08 in normalized screen coordinates. Larger tolerates more motion. |
| --smoothing | 0.35 | From 0.05 to 1. Lower filters more motion and adds lag. |
| --dwell-seconds | 1.2 | From 0.5 to 10 seconds. |
| --eye-close | 0.67 | Closed threshold as a fraction of your usual opening, from 0.45 to 0.8. Higher values accept less closure. |
| --blink-min | 0.38 | Minimum deliberate duration in seconds, from 0.25 to 0.9. Calibration may raise it. |
| --blink-max | 1.2 | Cancel at or above this many seconds. At least 0.2 above the minimum and at most 2. |
| --cooldown | 0.6 | Delay after blink or dwell selection in seconds, from 0.2 to 3. |
| --adaptive-extra | 0.4 | Maximum additional dwell time in seconds, from 0 to 2. Press A to enable. |
| --pause-closed | Off | Add this flag to pause on prolonged closure in blink mode. |
| --keyboard-width | 900 | Keyboard width in pixels, from 720 to 1600. Choose a size that fits your screen. |
| --key-gap | 0.008 | Fractional gap from 0 to 0.025. Smaller gaps give larger targets. |
| --sound | Off | Add this flag for a Windows feedback sound. |
| --no-flash | Flash enabled | Add this flag to disable the green confirmation border. |

For example, try a larger keyboard with a longer dwell interval. Press D to enable dwell.

```powershell
.\.venv\Scripts\python.exe main.py --keyboard-width 1050 --key-gap 0.006 --dwell-seconds 1.6 --sound
```

To use less head movement and allow more time to select, try the following settings. Use N or C after launch. The area and general sensitivity options apply to hands. Smoothing and dwell time apply to both sources.

```powershell
.\.venv\Scripts\python.exe main.py --head-x 1.2 --head-y 1.3 --dead-zone 1.5 --dwell-radius 0.03 --dwell-seconds 1.6
```

For a longer blink minimum and a smaller adaptive extension, use the following launch settings. Complete E again before using B.

```powershell
.\.venv\Scripts\python.exe main.py --blink-min 0.45 --blink-max 1.3 --cooldown 0.8 --adaptive-extra 0.25
```

## Known limitations

Glare, glasses, partial obstruction, low light and head angle can distort eyelid estimates. The app cannot reliably infer intent from timing alone. If the preview misses blinks or accepts ordinary ones, use fixed dwell instead. The full five-position head calibration is still pending a successful live run.

A single hand or a single face, the default camera and the primary screen only. The outer five screen pixels are reserved for safety. Poor lighting, overlapping fingers, a small or sideways palm, and slow frames can interrupt tracking. Ring and little finger pinches may be difficult for some users. Dwell may select an unintended target if you rest over it. Global P and Esc are polled while held and can also reach the focused app. Head angles are approximate. Occlusion, lighting, rapid turns or a second person can interrupt tracking. The app cannot identify people or guarantee detection of every face change. Gesture accuracy, comfort and end-to-end input latency remain unmeasured.

## Roadmap

The [phase tracker](PROJECT_STATUS.md) records test evidence and pending checks. AirMouse, AirType, AirHead and AirClick await manual verification. AirVoice is next, pending approval. Custom gestures are planned later. Accessibility, integration and performance testing precede the Liquid Glass interface and Windows release.

**Author** · [Faizan Ali](https://github.com/FaiizanAly) · MCA major project  
*An AI-Powered Assistive Computer Control System for People with Motor Disabilities*

<details>
<summary>🛠️ Developer Documentation</summary>

### Stack and project structure

Use the installation steps above with Python 3.12. The flat project layout keeps each responsibility easy to find.

| File | Purpose |
|---|---|
| main.py | OpenCV camera and preview, MediaPipe Hands or Face Mesh, command-line settings and resource cleanup |
| core.py | Settings, landmark measurements, pointer filtering, gesture timing and typing hold detection |
| control.py | Mode changes, primary-screen mapping, PyAutoGUI output and Windows safety polling |
| airclick.py | Eye Aspect Ratio, calibration, blink timing and adaptive dwell calculation |
| test_airclick.py | Synthetic eye data, selection, cancellation and protected output tests |
| airhead.py | Face checks, estimated angles, calibration, pointer mapping and head dwell |
| test_airhead.py | Simulated poses, calibration, mode changes, typing, safety and cleanup |
| airtype.py | Normalized key rectangles, hit testing, editing, modifiers, dwell and repeat rules |
| keyboard_view.py | OpenCV keyboard layout, live thumbnail and feedback |
| windows_input.py | Windows focus checks, overlay positioning and paired keyboard input |
| test_airtype.py | Layout, practice, transitions, focus guards and mocked Windows events |
| test_core.py | Synthetic hand input, mocked OS actions and camera loop tests |
| requirements.txt | Pinned MediaPipe, NumPy, OpenCV contrib and PyAutoGUI versions |
| AGENTS.md, ANTIGRAVITY.md | Coding, testing and future interface guidelines |
| PROJECT_STATUS.md | Version history, evidence, manual checks and next phase |

### How recognition works

The camera image is mirrored once before detection. Divide each thumb-to-tip pixel distance by the width between the index and little finger knuckles. Reject palms narrower than 20 pixels. Pinches start at 0.30 palm widths or less and release at 0.48 or more. The gap between thresholds prevents small vibrations from toggling a pinch. A short pinch clicks on release. Holding the index pinch starts a drag. Scrolling steps once per detected vertical change of at least 4% of frame height.

Subtract the image centre, multiply by sensitivity divided by area, add the centre back and clamp to 0–1. Ignore changes within 0.003 and move 35% of the remaining distance per frame by default. Dwell times a stay within 0.025 of the anchor in normalized coordinates. Timing uses a monotonic clock. A separate Windows key check can pause output during a blocked camera read.

### AirHead architecture

The camera is mirrored once. Switching sources closes the inactive detector and leaves the camera open. Face Mesh requests up to two faces and accepts exactly one. The estimator compares relative depth across the cheeks and from forehead to chin, correcting for frame aspect ratio. Taking the angle of each depth difference over its image span reduces sensitivity to ordinary translation. Position and size changes are checked between frames without identifying the user.

Calibration uses medians of 12 samples per pose. It retries unstable samples and rejects reversed or too-small ranges. Quick setup uses estimated spans of 12 degrees horizontally and 10 vertically on either side of neutral. Full setup uses separate limits in each direction. Absolute mapping places neutral at screen center, removes the dead zone, scales by the available range and clamps the result. This avoids accumulating motion while resting. The existing pointer filter and screen inset apply.

Cursor dwell starts only after movement away from the activation point and resets outside its radius. After a click, the user must move again. AirType uses its existing per-key dwell timer instead. Calibration and practice never send system input.

### AirClick architecture

AirClick reuses the mirrored Face Mesh result. For each eye, EAR equals the sum of two vertical eyelid distances divided by twice the distance between eye corners. All distances are measured in pixels. Small, malformed, dark or low-contrast regions are rejected. A missing measurement never counts as a closed eye.

Calibration uses separate open-eye medians. The reopening threshold is 0.14 of baseline above the closing threshold. Two natural and two deliberate samples must have a gap of at least 0.1 seconds. The calibrated minimum uses the midpoint between duration medians, bounded by the configured floor and the observed separation.

A blink needs an open period, a stable pointer, at least three closed frames and 0.09 seconds of confirmed reopening. A sampling gap over 0.18 seconds cancels blink tracking. Excessive movement or a changed candidate key invalidates the action. AirType passes an accepted blink to its existing selection path. The mouse action menu uses dwell while system output is disabled.

Adaptive dwell adds a fraction of the configured extra time based on the largest drift from the current anchor relative to the radius. The delay cannot decrease during that hold. A new hold starts at the configured base duration.

### AirType architecture

The same camera and pointer supply normalized coordinates to Keyboard.select. The keyboard owns dwell timing per key. Holding the index pinch freezes the key and selects at 0.45 seconds. Editing repeats begin after another 0.45 seconds and are spaced by at least 0.18 seconds. The renderer uses the same rectangles as hit testing. Future pointing sources can supply coordinates and tap or hold actions directly.

[SetWindowPos](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setwindowpos) pins the existing preview with SWP_NOACTIVATE. The user chooses the foreground app. The safety thread polls [GetGUIThreadInfo](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getguithreadinfo). The process, foreground window and focused control must still match immediately before [SendInput](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput). Each call pairs key down and up. Printable characters use Unicode and editing commands use virtual keys. Shift and Caps are local state. Windows input privilege limits apply.

### Testing and contributing

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest -v
```

Read the development guides first. Keep changes scoped to the approved phase, use synthetic input for tests and document unverified behavior. Follow the [manual checklist](PROJECT_STATUS.md#manual-checklist) separately. Update this guide and the tracker with each phase. Future input modules should reuse the safety controls. The planned Qt interface will consume tracking updates from a worker.

</details>

