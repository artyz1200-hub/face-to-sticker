# 🙂 Face → Sticker

[![check](https://github.com/artyz1200-hub/face-to-sticker/actions/workflows/check.yml/badge.svg)](https://github.com/artyz1200-hub/face-to-sticker/actions/workflows/check.yml)
![Python 3.11](https://img.shields.io/badge/python-3.11-blue?logo=python&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-FaceLandmarker-0097A7?logo=google&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5-5C3EE8?logo=opencv&logoColor=white)
![CPU only](https://img.shields.io/badge/GPU-not%20needed-success)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

**Make a face at your webcam, get a matching sticker.**
A small, hackable Python project for learning about real-time face tracking. It uses MediaPipe's FaceLandmarker and its 52 *blendshapes*, with no training and no GPU.

![demo](docs/demo.gif)

<sub>Sample images are rendered with an illustrated face. In the real app the left side is your mirrored webcam.</sub>

| You do… | You get… |
|---|---|
| 🙂 smile (mouth closed) | <img src="stickers/1.webp" width="64"> `smile` |
| 😁 big grin (teeth showing) | <img src="stickers/3.webp" width="64"> `grin` |
| 🙁 sad (corners down, inner brows up) | <img src="stickers/2.webp" width="64"> `sad` |
| 😐 nothing | "make a face" |

…and it's **easy to extend to any sticker you like**: surprised, wink, angry, kiss… You only edit `config.json`, not the code. See [Add your own sticker](#-add-your-own-sticker).

---

## 🚀 Quick start (Windows, CPU only)

Requires **Python 3.11** (supported by mediapipe) and a webcam.

```powershell
git clone https://github.com/artyz1200-hub/face-to-sticker.git
cd face-to-sticker
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

On first run the face model (`face_landmarker.task`, ~4 MB) is downloaded automatically.

**VS Code:** open the folder and press **F5**. `.vscode/` is already set up to use `.venv`.

> macOS/Linux should work too. Use `python3.11 -m venv .venv` and `.venv/bin/python`.

### Controls

| Key | Action |
|---|---|
| `Q` / `Esc` | quit |
| `C` | recalibrate your neutral face |
| `D` | toggle debug bars (live values and thresholds) |

---

## 🧠 How it works

```mermaid
flowchart LR
    A[Webcam frame] --> B[MediaPipe FaceLandmarker]
    B --> C[478 landmarks<br/>face mesh + box]
    B --> D[52 blendshapes<br/>0..1 each]
    D --> E[minus your neutral face<br/>2 s calibration]
    E --> F[EMA smoothing]
    F --> G[rules from config.json]
    G --> H[hold ~300 ms]
    H --> I[🖼️ sticker]
```

1. **Blendshapes.** For every frame MediaPipe outputs 52 numbers like `mouthSmileLeft`, `jawOpen` and `browInnerUp`, each between 0 and 1. They describe *how much* each facial muscle movement is happening. ([full list](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker#blendshapes))
2. **Calibration.** Everyone's resting face is different. For the first 2 seconds the app records your neutral face, and from then on it only looks at the *difference* from it.
3. **Smoothing.** An exponential moving average (`ema_alpha`) removes jitter.
4. **Rules.** Each emotion is a tiny weighted formula plus some conditions (below).
5. **Stability.** A new emotion must win for `hold_ms` (about 300 ms) before the sticker changes, so it doesn't flicker.

📖 Want the details? Read **[docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md)**.

### The rules (from `config.json`)

```json
"grin": {
  "sticker": "stickers/3.webp",
  "weights":   { "mouthSmile": 1.0, "mouthUpperUp": 0.8, "jawOpen": 0.5 },
  "threshold": 0.55,
  "min":       { "mouthSmile": 0.30 },
  "min_any":   { "mouthUpperUp": 0.15, "jawOpen": 0.12 }
}
```

An emotion **fires** when all of these hold:
- `score = Σ weight × value` is ≥ `threshold`
- every `min` value is reached
- no `max` value is exceeded
- at least one `min_any` value is reached (if `min_any` is set)

If several emotions fire, the one with the highest `score / threshold` wins.
A name without Left/Right, like `mouthSmile`, means the **average** of `mouthSmileLeft` and `mouthSmileRight`.

That's how **smile vs. grin** is told apart. Smile has a `max` on teeth (`mouthUpperUp`) and mouth opening (`jawOpen`), and grin needs at least one of them.

### Debug view (`D`)

![debug view](docs/debug.png)

Each emotion shows its score against its threshold, followed by each condition: 🟩 green = met, 🟧 orange = not met, and the white tick marks the limit. This is the main tool for tuning to your own face.

---

## ➕ Add your own sticker

1. Drop an image into `stickers/`. Any format Pillow can read works (webp/png/jpg), and transparency is supported.
2. Add a block to `"emotions"` in `config.json`:

```json
"surprised": {
  "sticker": "stickers/surprised.png",
  "weights":   { "jawOpen": 1.0, "browOuterUp": 0.7, "eyeWide": 0.5 },
  "threshold": 0.45,
  "max":       { "mouthSmile": 0.15 }
}
```

3. Run it, press `D`, make the face, and adjust the numbers until the bars turn green.

🎁 Ready-made presets (surprised, wink, angry, kiss, tongue) are in **[examples/](examples/)**.

Ideas to try (blendshape hints):

| Emotion | Try these blendshapes |
|---|---|
| 😮 surprised | `jawOpen`, `browOuterUp`, `eyeWide`, `mouthFunnel` |
| 😉 wink | `eyeBlinkLeft` with a `max` on `eyeBlinkRight` (use the one-sided names!) |
| 😠 angry | `browDown`, `noseSneer`, `mouthPress` |
| 😘 kiss | `mouthPucker`, `mouthFunnel` |
| 😛 tongue out | `tongueOut` (it's weak on many faces, so a low threshold) |
| 🤨 skeptical | `browOuterUpLeft` with a `max` on `browOuterUpRight` |

> The image is mirrored, so `Left`/`Right` may look swapped. The debug bars will tell you.

---

## 🛠️ Tuning tips

- **Sticker never appears:** look at which bar stays orange and lower that number a little.
- **Sticker appears too easily:** raise `threshold`.
- **Too jumpy:** lower `ema_alpha` (smoother) or raise `hold_ms`.
- **Too laggy:** do the opposite.
- **Lighting changed or you moved:** press `C` to recalibrate.

## 🧯 Troubleshooting

| Problem | Fix |
|---|---|
| *Camera not found* | Check `camera_index` in `config.json` (try 1, 2…). Also check Windows Settings → Privacy & security → Camera → *Let desktop apps access your camera*. |
| *Camera gives no picture* | Another app is using it (Zoom, Teams, browser). Close it. |
| `pip install mediapipe` fails | Use Python 3.11 (`py -3.11`). Very new Python versions may not have mediapipe wheels yet. |

## 📁 Project structure

```
main.py          webcam loop, drawing, keys, camera errors
emotions.py      calibration, smoothing, rule engine (~80 lines)
config.json      thresholds, weights, sticker mapping
requirements.txt
stickers/        sticker images
docs/            README images
```

## 🎓 Learning exercises

- Show the **top 5 changing blendshapes** live in the debug view.
- Save each detected emotion with a timestamp and plot your "emotion timeline".
- Support **two faces** (`num_faces=2`) with a sticker for each.
- Make the sticker **follow your head** by overlaying it on the face box instead of the side panel.
- Replace hand-written rules with a tiny classifier (e.g. scikit-learn) trained on your own recorded blendshapes.

## 🤝 Contributing

New stickers, better thresholds and ideas are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) and the [changelog](CHANGELOG.md).

## 📜 License

Code: [MIT](LICENSE).
Face model: [MediaPipe](https://github.com/google-ai-edge/mediapipe) (Apache 2.0), downloaded at runtime.
Sticker images: belong to their respective authors. Replace them with your own if you're unsure about their license.
