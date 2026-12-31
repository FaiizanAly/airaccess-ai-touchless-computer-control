import ctypes
import pyautogui as mouse
import time
from math import hypot

import cv2
import mediapipe as mp

from core import Pointer, keys, type_at


def read_hand(frame, hands):
    result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    if not result.multi_hand_landmarks:
        return None
    points = result.multi_hand_landmarks[0].landmark
    height, width = frame.shape[:2]

    def distance(a, b):
        return hypot((a.x - b.x) * width, (a.y - b.y) * height)

    # Compare the finger gap to palm width to handle changes in camera distance.
    palm = distance(points[5], points[17])
    if palm < 20:
        return None
    index = points[8]
    return index.x, index.y, distance(index, points[4]) / palm


def draw(frame, mode, pointer, text, clicked):
    height, width = frame.shape[:2]
    status = 'Dwell' if pointer.dwell_seconds else 'Pinch'
    if pointer.position is None:
        status += ' | No hand'
    cv2.rectangle(frame, (0, 0), (width, 63), (34, 29, 25), -1)
    cv2.putText(frame, mode + ' | ' + status, (14, 25), 0, .6, (255, 255, 255), 1)
    cv2.putText(frame, 'T Type   D Dwell   M Mouse   P Preview   Esc Quit',
                (14, 50), 0, .48, (230, 220, 210), 1)
    if mode == 'AirType':
        cv2.rectangle(frame, (0, 65), (width, 112), (245, 245, 245), -1)
        cv2.putText(frame, text.replace('\n', ' / ')[-36:] + '|',
                    (15, 96), 0, .65, (40, 30, 20), 2)
        for key, left, top, right, bottom in keys():
            x, y = int(left * width), int(top * height)
            cv2.rectangle(frame, (x, y), (int(right * width), int(bottom * height)),
                          (55, 44, 36), -1)
            cv2.putText(frame, key, (x + 9, y + 35), 0, .65, (255, 255, 255), 1)
    if pointer.position:
        x, y = pointer.position
        color = (0, 255, 120) if clicked else (255, 225, 40)
        cv2.circle(frame, (int(x * width), int(y * height)), 15 if clicked else 9, color, -1)


def run():
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    mode = 'Preview'
    pointer = Pointer()
    text = ''
    window = 'AirAccess AI'
    try:
        if not camera.isOpened():
            raise SystemExit('Webcam unavailable. Check Windows camera permissions.')
        with mp.solutions.hands.Hands(max_num_hands=1, model_complexity=0) as hands:
            while True:
                ok, frame = camera.read()
                if not ok:
                    raise SystemExit('Camera disconnected. Mouse control stopped.')
                frame = cv2.resize(cv2.flip(frame, 1), (640, 480))
                hand = read_hand(frame, hands)
                clicked = False
                if hand is None:
                    pointer.reset()
                    if mode == 'Mouse':
                        mode = 'Preview'
                else:
                    point, clicked = pointer.update(*hand, time.monotonic())
                    if mode == 'AirType' and clicked:
                        text = type_at(text, point)
                    if mode == 'Mouse':
                        if ctypes.windll.user32.GetAsyncKeyState(27) & 0x8000:
                            break
                        if ctypes.windll.user32.GetAsyncKeyState(80) & 0x8000:
                            mode = 'Preview'
                            pointer.reset()
                            continue
                        x, y = point
                        mouse.moveTo(5 + round(x * (width - 11)), 5 + round(y * (height - 11)))
                        if clicked:
                            mouse.click()

                draw(frame, mode, pointer, text, clicked)
                cv2.imshow(window, frame)
                key = cv2.waitKey(1) & 255
                if key == 27 or cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
                    break
                if key in (ord('p'), ord('t'), ord('d'), ord('m')):
                    pointer.reset()
                    if key == ord('d'):
                        pointer = Pointer(dwell_seconds=None if pointer.dwell_seconds else 1.2)
                        if mode == 'Mouse':
                            mode = 'Preview'
                    elif key == ord('m') and hand is not None:
                        mouse.PAUSE = 0.01
                        width, height = mouse.size()
                        mode = 'Mouse'
                    else:
                        mode = 'AirType' if key == ord('t') else 'Preview'
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    run()
