"""Draw AirType using the same normalized rectangles as hit testing."""
import cv2
import numpy as np

from airtype import keys


def draw_keyboard(camera, board, mode, pointer, target, now, head=False):
    width = board.settings.keyboard_width
    height = round(width * 0.58)
    panel = np.full((height, width, 3), (32, 25, 21), dtype=np.uint8)
    scale = width / 900
    thumb = int(height * .18)
    panel[:thumb, width - thumb * 4 // 3:] = cv2.resize(camera, (thumb * 4 // 3, thumb))

    def write(text, x, y, size=.52, color=(245, 245, 245)):
        cv2.putText(panel, text, (int(x * width), int(y * height)), 0,
                    size * scale, color, 1, cv2.LINE_AA)

    accent = (70, 225, 255)
    if mode == 'Practice':
        before = board.text[max(0, board.cursor - 36):board.cursor]
        line = before + '|' + board.text[board.cursor:board.cursor + 15]
        line = line.replace('\n', ' / ').replace('\t', '  ')
    elif mode == 'Select target':
        line = 'Focus a text field, face forward, tap F8' if head else (
            'Focus a text field, show an open hand, then tap F8')
    else:
        line = 'SYSTEM ON  |  ' + target
    source = 'AirType Head' if head else 'AirType Hand'
    write(source + ' / ' + mode + '    ' + pointer.gesture, .02, .048, .61, accent)
    write(line[:52], .02, .108, .59)
    modifiers = ('Shift ON   ' if board.shift else '') + ('Caps ON   ' if board.caps else '')
    method = pointer.selection
    if head:
        method = 'Blink ' + pointer.eyes.status if pointer.blink else pointer.dwell_label
    write(modifiers + method + '    P/F9 Pause    Esc Quit', .02, .164)
    for key, left, top, right, bottom in keys(board.settings.key_gap):
        x, y = int(left * width), int(top * height)
        r, b = int(right * width), int(bottom * height)
        selected = key == board.selected
        active = (key == 'Shift' and board.shift) or (key == 'Caps' and board.caps)
        if key == 'Clear' and mode != 'Practice':
            continue
        fill = accent if selected else (140, 95, 30) if active else (78, 63, 52)
        cv2.rectangle(panel, (x, y), (r, b), fill, -1)
        label = board.label(key)
        size = min(.81 * scale, (r - x - 6) / cv2.getTextSize(label, 0, 1, 1)[0][0])
        w, h = cv2.getTextSize(label, 0, size, 1)[0]
        ink = (20, 20, 20) if selected else (255, 255, 255)
        cv2.putText(panel, label, ((x+r-w)//2, (y+b+h)//2), 0, size, ink, 1, cv2.LINE_AA)
        if selected and board.progress:
            cv2.rectangle(panel, (x, b-6), (x+int((r-x)*board.progress), b), (155, 65, 5), -1)
    if pointer.position:
        px, py = pointer.position
        cv2.circle(panel, (round(px * (width-1)), round(py * (height-1))), 6, (45, 65, 255), 2)
    if now < board.flash_until:
        cv2.rectangle(panel, (1, 1), (width-2, height-2), (90, 250, 100), 5)
    hint = 'S Choose target   D Dwell   M Mouse' if mode == 'Practice' else 'F9 Pause'
    if head:
        hint = 'H Hand  S Target  B Blink  D Dwell  A Adaptive' if mode == 'Practice' else 'F9 Pause'
    write(hint + '     T Practice     Esc Quit', .02, .988, .48)
    return panel

