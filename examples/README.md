# Example emotion presets

Copy any block from [`emotion-presets.json`](emotion-presets.json) into the `"emotions"` section of `config.json`, put a matching image into `stickers/`, and you have a new sticker. No code changes needed.

These are **starting points**: faces differ, so press `D` in the app and tune the numbers.

| Preset | Idea |
|---|---|
| `surprised` | mouth open + eyebrows up, no smile |
| `wink_left` / `wink_right` | one eye closed, the other open (one-sided blendshapes) |
| `angry` | brows down + nose sneer |
| `kiss` | lips pushed forward |
| `tongue` | tongue out (weak on many faces, low threshold) |

> The image is mirrored, so `wink_left` may fire for your right eye. Swap the names if it does.
