# How it works

A walk through what happens to every webcam frame, from pixels to sticker.

## 1. Face landmarks

MediaPipe's **FaceLandmarker** finds the face and places **478 3D points** on it (eyes, lips, brows, face outline, irises). The app draws them as the mesh you see, and the green box is simply the min/max of those points.

It runs in `VIDEO` mode: MediaPipe tracks the face between frames instead of searching from scratch every time, which is faster and steadier.

## 2. Blendshapes: the face as 52 numbers

With `output_face_blendshapes=True` the model also outputs **52 blendshape scores**, each from 0 to 1. They come from the ARKit face-animation standard used to animate 3D avatars:

| Group | Examples |
|---|---|
| Mouth | `mouthSmileLeft`, `mouthFrownRight`, `mouthUpperUpLeft`, `mouthPucker`, `mouthShrugLower`, `jawOpen` |
| Brows | `browInnerUp`, `browDownLeft`, `browOuterUpRight` |
| Eyes | `eyeBlinkLeft`, `eyeWideRight`, `eyeSquintLeft` |
| Other | `cheekPuff`, `noseSneerLeft`, `tongueOut` |

So instead of "understanding emotions", the app just reads muscle movements, which is fast, needs no training and is easy to explain.

## 3. Calibration: measuring from *your* neutral face

Some people's mouths rest slightly upturned and some brows sit high. A fixed threshold would fire on them all the time.

For the first 2 seconds (`calibration_seconds`) the app averages your blendshapes into a **baseline**. Afterwards every value becomes:

```
delta = max(0, current - baseline)
```

Now `0` means "like your neutral face", whoever you are. Press `C` any time to recalibrate.

## 4. Smoothing (EMA)

Raw scores jitter from frame to frame. An **exponential moving average** blends each new value with the history:

```
smooth = alpha * new + (1 - alpha) * smooth
```

`ema_alpha = 0.35` means each new frame contributes 35%. Lower is smoother but slower, higher is snappier but jumpier.

## 5. Rules

Each emotion in `config.json` is a small linear model plus guard conditions:

```
score = Σ weight_i × delta_i
fires = score ≥ threshold
        AND all  min      reached
        AND none of max   exceeded
        AND any  min_any  reached (if given)
```

Why combine several blendshapes? Some are weak on real faces. `mouthFrown` often stays low even when you look clearly sad, so **sad** also adds `mouthShrugLower`, `browInnerUp` and `mouthPress`. Together they are reliable.

Why `max` conditions? To separate similar faces. **smile** has `max` on `mouthUpperUp`/`jawOpen` (teeth hidden) and **grin** needs one of them (teeth showing), so the two never fire together.

If several emotions fire, the winner is the one with the highest `score / threshold`, i.e. the one that is most clearly over its own line.

## 6. Hold time

The winning emotion must stay the winner for `hold_ms` (300 ms) before the sticker changes. Short accidental twitches never reach the screen. This trick is called *debouncing*.

## Where to go next

- Swap the rules for a small classifier (logistic regression, decision tree) trained on blendshapes you record yourself.
- Use the 478 landmarks directly, e.g. mouth width divided by face width.
- Look at `output_facial_transformation_matrixes` to get head rotation (nod and shake detection!).
