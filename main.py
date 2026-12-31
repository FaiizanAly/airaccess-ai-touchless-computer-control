"""AirAccess AI v0.4 development preview."""
import argparse
from copy import copy
from contextlib import ExitStack
import threading
import time

import cv2
import mediapipe as mp
import pyautogui as mouse

from control import Controller, TYPING
from airhead import HeadPointer, MARKS, face_sample
from keyboard_view import draw_keyboard
from windows_input import pin_preview
from core import Settings, measure_hand

WINDOW = 'AirAccess AI'


def options():
    parser = argparse.ArgumentParser(description='AirAccess preview')
    parser.add_argument('--area', type=float, default=Settings.area)
    parser.add_argument('--sensitivity', type=float, default=Settings.sensitivity)
    parser.add_argument('--smoothing', type=float, default=Settings.smoothing)
    parser.add_argument('--dwell-seconds', type=float, default=Settings.dwell_seconds)
    parser.add_argument('--keyboard-width', type=int, default=Settings.keyboard_width)
    parser.add_argument('--key-gap', type=float, default=Settings.key_gap)
    parser.add_argument('--sound', action='store_true')
    parser.add_argument('--no-flash', dest='flash', action='store_false')
    parser.add_argument('--head-x', type=float, default=Settings.head_x)
    parser.add_argument('--head-y', type=float, default=Settings.head_y)
    parser.add_argument('--dead-zone', type=float, default=Settings.dead_zone)
    parser.add_argument('--dwell-radius', type=float, default=Settings.dwell_radius)
    settings = Settings(**vars(parser.parse_args()))
    if not 0.2 <= settings.area <= 1 or not settings.area <= settings.sensitivity <= 3:
        parser.error('area must be 0.2 to 1 and sensitivity must be between area and 3')
    if not 0.05 <= settings.smoothing <= 1 or not 0.5 <= settings.dwell_seconds <= 10:
        parser.error('smoothing must be 0.05 to 1 and dwell time must be 0.5 to 10')
    if not 720 <= settings.keyboard_width <= 1600 or not 0 <= settings.key_gap <= .025:
        parser.error('keyboard width must be 720 to 1600 and key gap 0 to 0.025')
    if not .25 <= settings.head_x <= 3 or not .25 <= settings.head_y <= 3:
        parser.error('head sensitivity must be 0.25 to 3')
    if not 0 <= settings.dead_zone <= 8 or not .005 <= settings.dwell_radius <= .08:
        parser.error('dead zone must be 0 to 8 and dwell radius 0.005 to 0.08')
    return settings


def read_hand(frame, hands):
    result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    if not result.multi_hand_landmarks:
        return None, None
    landmarks = result.multi_hand_landmarks[0]
    height, width = frame.shape[:2]
    return measure_hand(landmarks.landmark, width, height), landmarks


def read_face(frame, mesh):
    result = mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    faces = result.multi_face_landmarks
    height, width = frame.shape[:2]
    pose, status = face_sample(faces, width, height)
    return pose, status, faces[0] if pose else None


def draw_head(frame, landmarks, mode, head, board, target, fps, now):
    height, width = frame.shape[:2]
    if landmarks:
        for index in MARKS:
            point = landmarks.landmark[index]
            cv2.circle(frame, (round(point.x*width), round(point.y*height)), 3, (100, 255, 90), -1)
    if mode in TYPING:
        return draw_keyboard(frame, board, mode, head, target, now, head=True)

    settings = head.settings
    state = 'MOUSE ON' if mode == 'Mouse' else mode + ' / OFF'
    dwell = f'Dwell {settings.dwell_seconds:g}s' if head.dwell else 'Dwell off'
    status = 'Calibrated' if head.profile else 'Not calibrated'
    if head.calibration:
        step = len(head.calibration.poses) + 1
        status = 'Quick' if head.calibration.neutral_only else f'Step {step}/5'
    face = 'One face' if head.previous else 'No valid face'
    lines = [f'AirHead | {state} | {dwell} | {fps:.0f} FPS',
             f'{status} | {face} | {head.gesture}',
             f'X {settings.head_x:g}   Y {settings.head_y:g}   Dead zone {settings.dead_zone:g} deg   {head.direction}']
    cv2.rectangle(frame, (0, 0), (width, 82), (34, 29, 25), -1)
    for i, line in enumerate(lines):
        cv2.putText(frame, line, (10, 22 + i*25), 0, .54, (80, 230, 255), 1, cv2.LINE_AA)
    cv2.rectangle(frame, (0, height-34), (width, height), (34, 29, 25), -1)
    cv2.putText(frame, 'H Hand  N Quick  C Full  M Mouse  D Dwell  T Type  P/F9 Pause  Esc Quit',
                (8, height-11), 0, .48, (255, 255, 255), 1, cv2.LINE_AA)
    if head.profile:
        cv2.drawMarker(frame, (width//2, height//2 + 23), (245, 245, 245), cv2.MARKER_CROSS)
    if head.position:
        x, y = head.position
        center = (round(15+x*(width-30)), round(96+y*(height-146)))
        cv2.circle(frame, center, 7, (255, 220, 45), -1)
        cv2.ellipse(frame, center, (12, 12), -90, 0, 360*head.progress, (50, 255, 100), 3)
    return frame


def draw(frame, landmarks, mode, pointer, board, target, fps, now):
    height, width = frame.shape[:2]
    if isinstance(pointer, HeadPointer):
        return draw_head(frame, landmarks, mode, pointer, board, target, fps, now)
    if landmarks:
        mp.solutions.drawing_utils.draw_landmarks(
            frame, landmarks, mp.solutions.hands.HAND_CONNECTIONS)
    area = pointer.settings.area / pointer.settings.sensitivity
    dx, dy = round(width * (1 - area) / 2), round(height * (1 - area) / 2)
    cv2.rectangle(frame, (dx, dy), (width - dx, height - dy), (160, 180, 180))
    if mode in TYPING:
        return draw_keyboard(frame, board, mode, pointer, target, now)
    active = mode == 'Mouse'
    status = 'MOUSE ON' if active else mode + ' | Mouse off'
    dwell = f'Dwell {pointer.settings.dwell_seconds:g}s' if pointer.dwell else 'Dwell off'
    color = (80, 220, 255) if active else (255, 255, 255)
    cv2.rectangle(frame, (0, 0), (width, 63), (34, 29, 25), -1)
    cv2.putText(frame, f'{status} | {pointer.gesture} | {dwell} | {fps:.0f} FPS',
                (10, 24), 0, .53, color, 1, cv2.LINE_AA)
    cv2.putText(frame, 'M Mouse   H Head   T Practice   D Dwell   P Pause   Esc Quit',
                (10, 49), 0, .49, (230, 220, 210), 1, cv2.LINE_AA)
    clicked = 'click' in pointer.gesture
    if pointer.position:
        x, y = pointer.position
        color = (0, 255, 120) if clicked else (255, 225, 40)
        cv2.circle(frame, (int(x * width), int(y * height)), 15 if clicked else 9, color, -1)
    return frame


def run(settings):
    mouse.PAUSE = 0
    controller = Controller(mouse, settings)
    done = threading.Event()
    watcher = threading.Thread(target=controller.watch, args=(done,), daemon=True)
    camera = cv2.VideoCapture(0)
    try:
        if not camera.isOpened():
            raise SystemExit('Webcam unavailable. Check Windows Camera access and '
                             'desktop app permissions, then close other camera apps.')
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        with ExitStack() as detectors:
            tracking_head = None
            watcher.start()
            previous = time.monotonic()
            fps = 0
            pinned = False
            while not controller.stopped:
                if tracking_head != controller.using_head:
                    detectors.close()
                    tracking_head = controller.using_head
                    if tracking_head:
                        detector = detectors.enter_context(mp.solutions.face_mesh.FaceMesh(
                            max_num_faces=2, min_detection_confidence=.6, min_tracking_confidence=.6))
                    else:
                        detector = detectors.enter_context(mp.solutions.hands.Hands(
                            max_num_hands=1, model_complexity=0))
                ok, frame = camera.read()
                if not ok or frame is None:
                    raise SystemExit('Camera disconnected. All input stopped.')
                frame = cv2.flip(frame, 1)
                if tracking_head:
                    pose, status, landmarks = read_face(frame, detector)
                else:
                    hand, landmarks = read_hand(frame, detector)
                now = time.monotonic()
                if now > previous:
                    fps = 0.9 * fps + 0.1 / (now - previous)
                previous = now
                if frame.shape[:2] != (480, 640):
                    frame = cv2.resize(frame, (640, 480))
                with controller.lock:
                    if controller.stopped:
                        break
                    if tracking_head:
                        controller.update_head(pose, now, status)
                    else:
                        controller.update(hand, now)
                    mode = controller.mode
                    pointer = copy(controller.pointer)
                    board = copy(controller.keyboard)
                    target = controller.target_title
                frame = draw(frame, landmarks, mode, pointer, board, target, fps, now)
                should_pin = mode in ('Select target', 'System')
                if pinned != should_pin:
                    if pin_preview(WINDOW, should_pin):
                        pinned = should_pin
                    elif should_pin:
                        with controller.lock:
                            controller.pause('Overlay unavailable')
                        continue
                cv2.imshow(WINDOW, frame)
                key = cv2.waitKey(1) & 255
                if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                    break
                with controller.lock:
                    controller.key(key)
    except mouse.FailSafeException:
        print('Corner fail-safe triggered. All input stopped.')
    except (cv2.error, RuntimeError) as error:
        raise SystemExit(f'Tracking stopped. {error}') from error
    finally:
        done.set()
        with controller.lock:
            controller.pause()
        if watcher.is_alive():
            watcher.join()
        camera.release()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    run(options())
