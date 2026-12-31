# AirAccess AI • First Windows prototype

Use 64-bit Python 3.11 on Windows. Extract the ZIP, open the AirAccess folder in a terminal and run these commands. Internet is needed for installation.

    py -3.11 -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe main.py

For gesture tests without a camera or dependencies, run `py -3.11 -m unittest -v`.

## First session

1. In Preview, show one open hand. Move your index finger across the middle 70% of the frame. The dot should follow. Pinch thumb and index finger briefly, then fully open them before clicking again.
2. Press T with the preview focused. Type HELLO on the practice keyboard. It shows the last 36 characters. Text stays inside the app and disappears on exit.
3. Press D to switch between pinch and dwell. Holding still for 1.2 seconds triggers one selection. Move away to rearm. Switch back to pinch before trying mouse mode if you prefer explicit clicks.
4. Open a blank Paint document first. Focus the preview, show your hand and press M to enable actual primary-screen cursor movement and left clicks. Dwell will also click outside the app if enabled. Hold P to pause or Esc to quit. Hiding the hand returns mouse control to Preview when detection drops. Refocus the preview to re-enable M. PyAutoGUI corner fail-safe stays enabled.

Frames are processed locally. The program does not save camera footage. If the camera fails, close other webcam apps and check Windows permissions. Use one hand in even light. This is an early prototype. Test with a physical keyboard within reach.

## How to explain it

MediaPipe estimates hand landmarks. main.py compares thumb-to-index distance with palm width, which helps when the hand moves closer. core.py smooths the position, waits for a deliberate pinch and blocks repeat clicks until release. Dwell uses time within a small radius. These rules do not train a new model.

## Next Codex tasks

Measure missed clicks and false clicks on the target laptop. Tune the thresholds, add profile calibration and accessible pause controls. Then implement system-wide typing, head movement, optional blink input, offline speech and custom gesture training. Test each separately before integrating the final interface.
