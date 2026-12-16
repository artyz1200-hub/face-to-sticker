"""Emotion -> sticker webcam app.  Q/Esc quit, C recalibrate, D debug bars."""
import json
import os
import sys
import time
import urllib.request

import cv2
import numpy as np
from PIL import Image
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

from emotions import EmotionDetector

HERE = os.path.dirname(os.path.abspath(__file__))
WINDOW = "Emotion Stickers  (Q quit | C recalibrate | D debug)"
CAM_W, CAM_H, PANEL_W = 640, 480, 480
FONT = cv2.FONT_HERSHEY_SIMPLEX
CONN = vision.FaceLandmarksConnections


def load_config():
    with open(os.path.join(HERE, "config.json"), encoding="utf-8") as f:
        return json.load(f)


def ensure_model(cfg):
    path = os.path.join(HERE, cfg["model_path"])
    if not os.path.exists(path):
        print("Downloading face landmark model (one time, ~4 MB)...")
        try:
            urllib.request.urlretrieve(cfg["model_url"], path + ".part")
        except Exception as e:
            sys.exit(f"Could not download the model: {e}\nCheck your internet connection and try again.")
        os.replace(path + ".part", path)
    return path


def load_sticker(path, size):
    """Load a sticker and return it composited on the panel background (BGR)."""
    img = Image.open(os.path.join(HERE, path)).convert("RGBA")
    scale = size / max(img.size)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    bg = Image.new("RGBA", img.size, (40, 40, 40, 255))
    bg.alpha_composite(img)
    return cv2.cvtColor(np.array(bg.convert("RGB")), cv2.COLOR_RGB2BGR)


def show_error(msg):
    """Print the message and show it in a window until a key is pressed."""
    print("\nERROR: " + msg + "\n")
    img = np.full((220, 760, 3), 30, np.uint8)
    for i, line in enumerate(msg.split("\n")):
        cv2.putText(img, line, (20, 40 + i * 30), FONT, 0.6, (80, 80, 255) if i == 0 else (230, 230, 230), 1, cv2.LINE_AA)
    cv2.putText(img, "Press any key to close.", (20, 200), FONT, 0.5, (160, 160, 160), 1, cv2.LINE_AA)
    cv2.imshow("Emotion Stickers - error", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    sys.exit(1)


def open_camera(index):
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(index)  # fall back to the default backend
    if not cap.isOpened():
        show_error(f"Camera not found (index {index}).\n"
                   "- Is a webcam connected? Try another camera_index in config.json.\n"
                   "- Windows Settings > Privacy & security > Camera:\n"
                   "  turn on 'Let desktop apps access your camera'.")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)
    for _ in range(30):  # some cameras need a few frames to wake up
        ok, frame = cap.read()
        if ok and frame is not None and frame.any():
            return cap
        time.sleep(0.05)
    cap.release()
    show_error("Camera opened but gives no picture.\n"
               "- It is probably busy: close Zoom/Teams/Camera app/browser tabs using it.\n"
               "- Or access is blocked: Windows Settings > Privacy & security > Camera\n"
               "  > 'Let desktop apps access your camera' must be On.")


def draw_face(img, landmarks, label):
    h, w = img.shape[:2]
    pts = np.array([(p.x * w, p.y * h) for p in landmarks], np.int32)

    def lines(conns, color, thick=1):
        segs = [pts[[c.start, c.end]] for c in conns]
        cv2.polylines(img, segs, False, color, thick, cv2.LINE_AA)

    lines(CONN.FACE_LANDMARKS_TESSELATION, (90, 90, 90))
    lines(CONN.FACE_LANDMARKS_CONTOURS, (255, 200, 0))
    lines(CONN.FACE_LANDMARKS_LIPS, (0, 220, 255), 2)
    x1, y1 = pts.min(0)
    x2, y2 = pts.max(0)
    cv2.rectangle(img, (x1 - 10, y1 - 10), (x2 + 10, y2 + 10), (0, 255, 0), 2)
    (tw, th), _ = cv2.getTextSize(label, FONT, 0.8, 2)
    ty = max(y1 - 14, th + 6)
    cv2.rectangle(img, (x1 - 10, ty - th - 8), (x1 - 10 + tw + 12, ty + 6), (0, 255, 0), -1)
    cv2.putText(img, label, (x1 - 4, ty), FONT, 0.8, (0, 0, 0), 2, cv2.LINE_AA)


def draw_debug(img, det):
    """Bars: per emotion score vs threshold, then each condition vs its limit."""
    rows = []
    for name, (score, fires, checks) in det.results.items():
        rows.append((f"{name.upper()} score", score, det.rules[name]["threshold"], fires, True))
        rows += [(f"  {kind} {n}", v, lim, ok, False) for kind, n, v, lim, ok in checks]
    if not rows:
        return
    h = 18 * len(rows) + 12
    y0 = img.shape[0] - h
    overlay = img.copy()
    cv2.rectangle(overlay, (0, y0), (img.shape[1], img.shape[0]), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.65, img, 0.35, 0, img)
    bx, bw, full = 330, 230, 1.0  # bar x, bar width, value at full bar
    for i, (text, v, lim, ok, header) in enumerate(rows):
        y = y0 + 20 + i * 18
        color = (0, 230, 0) if ok else (0, 110, 255)
        cv2.putText(img, f"{text}", (8, y), FONT, 0.45, (255, 255, 255) if header else (200, 200, 200), 1, cv2.LINE_AA)
        cv2.putText(img, f"{v:.2f}/{lim:.2f}", (bx - 85, y), FONT, 0.42, color, 1, cv2.LINE_AA)
        cv2.rectangle(img, (bx, y - 10), (bx + bw, y), (70, 70, 70), -1)
        cv2.rectangle(img, (bx, y - 10), (bx + int(bw * min(v / full, 1)), y), color, -1)
        tx = bx + int(bw * min(lim / full, 1))
        cv2.line(img, (tx, y - 13), (tx, y + 3), (255, 255, 255), 2)


def centered_text(panel, text, y, scale, color, thick=2):
    (tw, _), _ = cv2.getTextSize(text, FONT, scale, thick)
    cv2.putText(panel, text, ((panel.shape[1] - tw) // 2, y), FONT, scale, color, thick, cv2.LINE_AA)


def main():
    cfg = load_config()
    model = ensure_model(cfg)
    stickers = {n: load_sticker(e["sticker"], 380) for n, e in cfg["emotions"].items()}
    cap = open_camera(cfg["camera_index"])

    landmarker = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=model),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1,
        output_face_blendshapes=True,
    ))
    det = EmotionDetector(cfg)
    debug = False
    t0 = time.monotonic()
    last_ts = -1
    cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
    cv2.resizeWindow(WINDOW, CAM_W + PANEL_W, CAM_H)

    while True:
        ok, frame = cap.read()
        if not ok:
            show_error("Lost the camera picture.\nWas it unplugged or taken by another app?")
        frame = cv2.resize(cv2.flip(frame, 1), (CAM_W, CAM_H))

        ts = max(int((time.monotonic() - t0) * 1000), last_ts + 1)
        last_ts = ts
        rgb = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        res = landmarker.detect_for_video(rgb, ts)

        face = bool(res.face_landmarks)
        shapes = {c.category_name: c.score for c in res.face_blendshapes[0]} if face else None
        emotion = det.update(shapes)

        panel = np.full((CAM_H, PANEL_W, 3), 40, np.uint8)
        if det.calibrating:
            label = "calibrating..."
            centered_text(panel, "Calibrating", 200, 1.1, (255, 255, 255))
            centered_text(panel, "keep a neutral face" if face else "look at the camera", 245, 0.7, (200, 200, 200))
            p = det.calib_progress()
            cv2.rectangle(panel, (90, 280), (PANEL_W - 90, 300), (90, 90, 90), -1)
            cv2.rectangle(panel, (90, 280), (90 + int((PANEL_W - 180) * p), 300), (0, 220, 0), -1)
        elif not face:
            label = ""
            centered_text(panel, "no face found", CAM_H // 2, 1.0, (150, 150, 150))
        elif emotion in stickers:
            label = emotion
            s = stickers[emotion]
            y, x = (CAM_H - s.shape[0]) // 2 - 15, (PANEL_W - s.shape[1]) // 2
            panel[y:y + s.shape[0], x:x + s.shape[1]] = s
            centered_text(panel, emotion, CAM_H - 25, 1.0, (255, 255, 255))
        else:
            label = "neutral"
            centered_text(panel, cfg["neutral_text"], CAM_H // 2, 1.2, (200, 200, 200))

        if face:
            draw_face(frame, res.face_landmarks[0], label)
        if debug and not det.calibrating:
            draw_debug(frame, det)
        cv2.putText(frame, "Q quit  C recalibrate  D debug", (8, 20), FONT, 0.5, (255, 255, 255), 1, cv2.LINE_AA)

        cv2.imshow(WINDOW, np.hstack([frame, panel]))
        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), ord("Q"), 27):
            break
        if key in (ord("c"), ord("C")):
            det.reset()
        if key in (ord("d"), ord("D")):
            debug = not debug
        if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
            break  # window closed with the X button

    cap.release()
    landmarker.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
