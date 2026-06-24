"""
Air Drawing System
==================
Draw in the air using your webcam and hand gestures.

Gestures:
  - Index finger only (☝️)       : Draw on canvas
  - Index + Middle fingers (✌️)  : Selection / hover mode (pick colors)
  - All five fingers (✋)         : Eraser mode

Press 'Q' to quit.
"""

import cv2
import numpy as np
import mediapipe as mp
from collections import deque

# ─── MediaPipe Hands Setup ────────────────────────────────────────────────────
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# ─── Color Palette Configuration ──────────────────────────────────────────────
# Each entry: (label, BGR colour)
PALETTE = [
    ("RED",    (0, 0, 255)),
    ("GREEN",  (0, 255, 0)),
    ("BLUE",   (255, 0, 0)),
    ("YELLOW", (0, 255, 255)),
    ("PURPLE", (255, 0, 130)),
    ("ORANGE", (0, 165, 255)),
    ("WHITE",  (255, 255, 255)),
    ("ERASER", (0, 0, 0)),
    ("CLEAR",  None),           # special action
]

SWATCH_HEIGHT = 65          # pixels
SWATCH_PADDING = 4
CONFIRM_FRAMES = 18         # frames hovering to confirm selection (~0.6 s at 30 fps)

# Drawing settings
DRAW_THICKNESS = 4
ERASER_THICKNESS = 40
SMOOTH_BUFFER_SIZE = 5      # number of points for smoothing


# ─── Helper: determine which fingers are up ───────────────────────────────────
def fingers_up(hand_landmarks):
    """Return a list of booleans for [thumb, index, middle, ring, pinky]."""
    tips = [4, 8, 12, 16, 20]
    pips = [3, 6, 10, 14, 18]
    lm = hand_landmarks.landmark
    status = []

    # Thumb – compare x (works for right-side-facing hand in mirrored view)
    if lm[tips[0]].x < lm[pips[0]].x:
        status.append(True)
    else:
        status.append(False)

    # Other four fingers – tip above pip means "up"
    for i in range(1, 5):
        status.append(lm[tips[i]].y < lm[pips[i]].y)

    return status


# ─── Helper: draw the palette bar ─────────────────────────────────────────────
def draw_palette(frame, swatch_w, active_idx, hover_idx, hover_progress):
    """Render the colour palette strip at the top of the frame."""
    for i, (label, colour) in enumerate(PALETTE):
        x1 = i * swatch_w + SWATCH_PADDING
        x2 = (i + 1) * swatch_w - SWATCH_PADDING
        y1 = SWATCH_PADDING
        y2 = SWATCH_HEIGHT - SWATCH_PADDING

        # Background fill
        fill = colour if colour is not None else (80, 80, 80)
        cv2.rectangle(frame, (x1, y1), (x2, y2), fill, cv2.FILLED)

        # Active indicator – bright border
        if i == active_idx:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 3)

        # Hover progress ring / bar
        if i == hover_idx and hover_progress > 0:
            prog_w = int((x2 - x1) * hover_progress)
            cv2.rectangle(frame, (x1, y2 - 6), (x1 + prog_w, y2), (255, 255, 255), cv2.FILLED)

        # Label text
        text_color = (0, 0, 0) if label in ("YELLOW", "WHITE", "GREEN") else (255, 255, 255)
        font_scale = 0.4
        text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 1)[0]
        tx = x1 + (x2 - x1 - text_size[0]) // 2
        ty = y1 + (y2 - y1 + text_size[1]) // 2
        cv2.putText(frame, label, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX,
                    font_scale, text_color, 1, cv2.LINE_AA)


# ─── Main Loop ────────────────────────────────────────────────────────────────
def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Cannot open webcam.")
        return

    # Read one frame to get dimensions
    ret, frame = cap.read()
    if not ret:
        print("ERROR: Cannot read from webcam.")
        return

    h, w, _ = frame.shape
    swatch_w = w // len(PALETTE)

    cv2.namedWindow("Air Drawing", cv2.WINDOW_NORMAL)
    cv2.setWindowProperty("Air Drawing", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    # Persistent drawing canvas (black = transparent when blended)
    canvas = np.zeros((h, w, 3), dtype=np.uint8)

    # State
    active_color_idx = 0        # index into PALETTE
    draw_color = PALETTE[0][1]  # current BGR colour
    hover_idx = -1
    hover_counter = 0
    prev_point = None
    smooth_buffer = deque(maxlen=SMOOTH_BUFFER_SIZE)
    eraser_mode = False

    with mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.6,
    ) as hands:

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Flip for mirror effect
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            if results.multi_hand_landmarks:
                for hand_lm in results.multi_hand_landmarks:
                    # Draw hand landmarks (faint)
                    mp_drawing.draw_landmarks(
                        frame, hand_lm, mp_hands.HAND_CONNECTIONS,
                        mp_drawing.DrawingSpec(color=(200, 200, 200), thickness=1, circle_radius=2),
                        mp_drawing.DrawingSpec(color=(150, 150, 150), thickness=1),
                    )

                    fstatus = fingers_up(hand_lm)
                    n_up = sum(fstatus)
                    index_tip = hand_lm.landmark[8]
                    ix, iy = int(index_tip.x * w), int(index_tip.y * h)

                    # ── Gesture: All 5 fingers → Eraser ───────────────────
                    if n_up >= 5:
                        eraser_mode = True
                        prev_point = None
                        smooth_buffer.clear()
                        # Erase around index finger position
                        cv2.circle(canvas, (ix, iy), ERASER_THICKNESS, (0, 0, 0), cv2.FILLED)
                        # Visual feedback
                        cv2.circle(frame, (ix, iy), ERASER_THICKNESS, (255, 255, 255), 2)
                        cv2.putText(frame, "ERASER", (ix - 30, iy - ERASER_THICKNESS - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

                    # ── Gesture: Index + Middle → Selection / Hover ───────
                    elif fstatus[1] and fstatus[2] and not fstatus[3] and not fstatus[4]:
                        eraser_mode = False
                        prev_point = None
                        smooth_buffer.clear()

                        # Check if fingertip is in the palette area
                        if iy < SWATCH_HEIGHT:
                            hovered = ix // swatch_w
                            hovered = min(hovered, len(PALETTE) - 1)
                            if hovered == hover_idx:
                                hover_counter += 1
                            else:
                                hover_idx = hovered
                                hover_counter = 1

                            # Confirm selection
                            if hover_counter >= CONFIRM_FRAMES:
                                label, colour = PALETTE[hovered]
                                if label == "CLEAR":
                                    canvas[:] = 0
                                elif label == "ERASER":
                                    eraser_mode = True
                                    active_color_idx = hovered
                                    draw_color = (0, 0, 0)
                                else:
                                    active_color_idx = hovered
                                    draw_color = colour
                                    eraser_mode = False
                                hover_counter = 0
                        else:
                            hover_idx = -1
                            hover_counter = 0

                        # Visual cursor
                        cv2.circle(frame, (ix, iy), 10, (255, 255, 0), 2)
                        cv2.putText(frame, "SELECT", (ix - 25, iy - 15),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)

                    # ── Gesture: Only Index → Draw ────────────────────────
                    elif fstatus[1] and not fstatus[2] and not fstatus[3] and not fstatus[4]:
                        eraser_mode = False
                        hover_idx = -1
                        hover_counter = 0

                        # Smooth via buffer
                        smooth_buffer.append((ix, iy))
                        if len(smooth_buffer) >= 2:
                            sx = int(np.mean([p[0] for p in smooth_buffer]))
                            sy = int(np.mean([p[1] for p in smooth_buffer]))
                        else:
                            sx, sy = ix, iy

                        # Skip drawing in palette area
                        if sy > SWATCH_HEIGHT:
                            if prev_point is not None:
                                thickness = ERASER_THICKNESS if draw_color == (0, 0, 0) else DRAW_THICKNESS
                                cv2.line(canvas, prev_point, (sx, sy), draw_color, thickness)
                            prev_point = (sx, sy)
                        else:
                            prev_point = None

                        # Visual cursor
                        cv2.circle(frame, (ix, iy), 8, draw_color if draw_color != (0, 0, 0) else (255, 255, 255), cv2.FILLED)
                        cv2.circle(frame, (ix, iy), 10, (255, 255, 255), 2)

                    else:
                        # No recognized gesture → reset drawing state
                        prev_point = None
                        smooth_buffer.clear()
                        hover_idx = -1
                        hover_counter = 0
            else:
                # No hand detected
                prev_point = None
                smooth_buffer.clear()
                hover_idx = -1
                hover_counter = 0

            # ── Blend canvas onto frame ───────────────────────────────────
            # Make the canvas semi-transparent where there is drawing
            mask = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
            _, mask = cv2.threshold(mask, 1, 255, cv2.THRESH_BINARY)
            # Where canvas has content, overlay it
            frame_bg = cv2.bitwise_and(frame, frame, mask=cv2.bitwise_not(mask))
            canvas_fg = cv2.bitwise_and(canvas, canvas, mask=mask)
            frame = cv2.add(frame_bg, canvas_fg)

            # ── Draw palette on top ───────────────────────────────────────
            # Darken the palette strip area slightly for contrast
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (w, SWATCH_HEIGHT), (30, 30, 30), cv2.FILLED)
            frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)

            hover_prog = hover_counter / CONFIRM_FRAMES if hover_idx >= 0 else 0
            draw_palette(frame, swatch_w, active_color_idx, hover_idx, hover_prog)

            # ── Status text ───────────────────────────────────────────────
            mode_text = "ERASER" if eraser_mode else PALETTE[active_color_idx][0]
            cv2.putText(frame, f"Mode: {mode_text}", (10, h - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(frame, "X to Quit", (w - 130, h - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 1, cv2.LINE_AA)

            cv2.imshow("Air Drawing", frame)
            cv2.namedWindow("Air Drawing", cv2.WINDOW_NORMAL)
            cv2.resizeWindow("Air Drawing", 1920, 1080)



            if cv2.waitKey(1) & 0xFF == ord('x'):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
