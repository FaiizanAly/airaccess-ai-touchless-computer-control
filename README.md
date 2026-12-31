# AirAccess AI

**Point, click and type on Windows with one hand and a webcam.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Version](https://img.shields.io/badge/version-v0.3-185ABD)
![Platform](https://img.shields.io/badge/platform-Windows-0078D4)
![Offline](https://img.shields.io/badge/processing-offline-087F5B)
![Status](https://img.shields.io/badge/status-awaiting%20hardware%20tests-B45309)

Using a physical mouse can be difficult for people with limited grip or fine motor control. AirAccess AI turns small movements in a webcam view into pointer movement. People who find pinching difficult can try holding still to click.

AirAccess AI is an experimental assistive input option for people who can comfortably move one hand in view of a camera. It has not been clinically validated. **Windows typing, mouse actions and gesture comfort still need live testing.** Keep a keyboard and a conventional pointing device within reach.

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

## ⌨️ AirType

### Practice first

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

### Type in a Windows app

Use an empty, disposable Notepad document for the first test. Keep the keyboard beside your document so you can see the result.

1. In AirAccess press **T** and choose pinch or dwell with **D**. Press **S** to enter **Select target**. No keys are sent yet.
2. Click the intended text field in Notepad. Leave that app focused. Keep an open hand in view and tap **F8** deliberately. If the laptop uses media keys, try **Fn + F8**.
3. Check **SYSTEM ON** and the target title. Keep your finger over the header until ready, especially with dwell. Point and select without clicking the AirAccess window. The app does not keep a copy of system text.
4. Hold **F9** or **P** to pause, or hold **Esc** to exit. Refocus AirAccess and press **T** for Practice or **M** with an open hand for AirMouse. To resume system typing, repeat **T → S → focus field → F8**.

**Focus safety.** A detected target change, lost hand, stalled tracking or rejected input stops system typing. The app does not switch focus back. Do not use passwords or sensitive fields. Avoid system prompts and elevated apps. Some programs ignore simulated input. The green border confirms the action was processed, not that the app inserted text. Browser fields or tabs can share one Windows control, and focus can change between the final check and delivery. Pause before moving between fields or tabs. Physical shortcuts including F8, F9, P and Esc may also reach the focused app. Use F9 to avoid typing a literal P.

## 🖐 First session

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
| --smoothing | 0.35 | From 0.05 to 1. Lower filters more motion and adds lag. |
| --dwell-seconds | 1.2 | From 0.5 to 10 seconds. |
| --keyboard-width | 900 | Keyboard width in pixels, from 720 to 1600. Choose a size that fits your screen. |
| --key-gap | 0.008 | Fractional gap from 0 to 0.025. Smaller gaps give larger targets. |
| --sound | Off | Add this flag for a Windows feedback sound. |
| --no-flash | Flash enabled | Add this flag to disable the green confirmation border. |

For example, try a larger keyboard with a longer dwell interval. Press D to enable dwell.

```powershell
.\.venv\Scripts\python.exe main.py --keyboard-width 1050 --key-gap 0.006 --dwell-seconds 1.6 --sound
```

## Known limitations

One hand, the default camera and the primary screen only. The outer five screen pixels are reserved for safety. Poor lighting, overlapping fingers, a small or sideways palm, and slow frames can interrupt tracking. Ring and little finger pinches may be difficult for some users. Dwell may select an unintended target if you rest over it. Global P and Esc are polled while held and can also reach the focused app. Full application performance and gesture accuracy remain unmeasured.

## Roadmap

The [phase tracker](PROJECT_STATUS.md) records test evidence and pending checks. AirMouse and AirType await manual verification. AirHead is next, pending approval. Later plans include AirClick, AirVoice and custom gestures. Accessibility, integration and performance testing precede the Liquid Glass interface and Windows release.

**Author** · [Faizan Ali](https://github.com/FaiizanAly) · MCA major project  
*An AI-Powered Assistive Computer Control System for People with Motor Disabilities*

<details>
<summary>🛠️ Developer Documentation</summary>

### Stack and project structure

Use the installation steps above with Python 3.12. The flat project layout keeps each responsibility easy to find.

| File | Purpose |
|---|---|
| main.py | OpenCV camera and preview, MediaPipe Hands, command-line settings and resource cleanup |
| core.py | Settings, landmark measurements, pointer filtering, gesture timing and typing hold detection |
| control.py | Mode changes, primary-screen mapping, PyAutoGUI output and Windows safety polling |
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

