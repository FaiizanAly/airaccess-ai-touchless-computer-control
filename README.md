# AirAccess AI

**Control your Windows pointer with one hand and a webcam.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Version](https://img.shields.io/badge/version-v0.2-185ABD)
![Platform](https://img.shields.io/badge/platform-Windows-0078D4)
![Offline](https://img.shields.io/badge/processing-offline-087F5B)
![Status](https://img.shields.io/badge/status-awaiting%20hardware%20tests-B45309)

Using a physical mouse can be difficult for people with limited grip or fine motor control. AirAccess AI turns small movements in a webcam view into pointer movement. People who find pinching difficult can try holding still to click.

AirMouse is an experimental assistive input option for people who can comfortably move one hand in view of a camera. It has not been clinically validated. **Windows mouse actions and gesture comfort still need live testing.** Keep a keyboard and a conventional pointing device within reach.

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
| Practice typing | Press **T** and select letters by left pinch or dwell. **P** leaves practice. |

Open fully between gestures for at least 0.12 seconds. Touch only one fingertip at a time. Dwell replaces pinch actions. Switching with D while active turns mouse output off. Press M again only when ready for automatic clicks.

## Safety and adjustments

- Hiding your hand, missing a detection or going over 0.4 seconds without a tracking update pauses active control. Show an open hand and tap M again. Camera read failure ends the session.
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

## Known limitations

One hand, the default camera and the primary screen only. The outer five screen pixels are reserved for safety. Poor lighting, overlapping fingers, a small or sideways palm, and slow frames can interrupt tracking. Ring and little finger pinches may be difficult for some users. Dwell may select an unintended target if you rest over it. Global P and Esc are polled while held and can also reach the focused app. Full application performance and gesture accuracy remain unmeasured.

## Roadmap

The [phase tracker](PROJECT_STATUS.md) records test evidence and pending checks. After AirMouse verification, planned modules include AirType, AirHead, AirClick, AirVoice and custom gestures. Accessibility, integration and performance testing precede the Liquid Glass interface and Windows release.

**Author** · [Faizan Ali](https://github.com/FaiizanAly) · MCA major project  
*An AI-Powered Assistive Computer Control System for People with Motor Disabilities*

<details>
<summary>🛠️ Developer Documentation</summary>

### Stack and project structure

Use the installation steps above with Python 3.12. The flat project layout keeps each responsibility easy to find.

| File | Purpose |
|---|---|
| main.py | OpenCV camera and preview, MediaPipe Hands, command-line settings and resource cleanup |
| core.py | Settings, landmark measurements, pointer filtering, gesture timing and original practice keys |
| control.py | Mode changes, primary-screen mapping, PyAutoGUI output and Windows safety polling |
| test_core.py | Synthetic hand input, mocked OS actions and camera loop tests |
| requirements.txt | Pinned MediaPipe, NumPy, OpenCV contrib and PyAutoGUI versions |
| AGENTS.md, ANTIGRAVITY.md | Coding, testing and future interface guidelines |
| PROJECT_STATUS.md | Version history, evidence, manual checks and next phase |

### How recognition works

The camera image is mirrored once before detection. Divide each thumb-to-tip pixel distance by the width between the index and little finger knuckles. Reject palms narrower than 20 pixels. Pinches start at 0.30 palm widths or less and release at 0.48 or more. The gap between thresholds prevents small vibrations from toggling a pinch. A short pinch clicks on release. Holding the index pinch starts a drag. Scrolling steps once per detected vertical change of at least 4% of frame height.

Subtract the image centre, multiply by sensitivity divided by area, add the centre back and clamp to 0–1. Ignore changes within 0.003 and move 35% of the remaining distance per frame by default. Dwell times a stay within 0.025 of the anchor in normalized coordinates. Timing uses a monotonic clock. A separate Windows key check can pause output during a blocked camera read.

### Testing and contributing

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest -v
```

Read the development guides first. Keep changes scoped to the approved phase, use synthetic input for tests and document unverified behavior. Follow the [manual checklist](PROJECT_STATUS.md#manual-checklist) separately. Update this guide and the tracker with each phase. Future input modules should reuse the safety controls. The planned Qt interface will consume tracking updates from a worker.

</details>

