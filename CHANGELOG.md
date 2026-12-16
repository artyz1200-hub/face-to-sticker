# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Contributing guide, issue and pull request templates.
- GitHub Actions check: validates `config.json`, checks that sticker files exist, lints with ruff.
- Example emotion presets in `examples/`.
- In-depth explanation in `docs/HOW_IT_WORKS.md`.

## [1.0.0] - 2026-12-16

### Added
- Mirrored webcam view with face mesh, bounding box and emotion label.
- Sticker panel for **smile**, **grin** and **sad**; "make a face" placeholder for neutral.
- Detection from MediaPipe FaceLandmarker blendshapes, relative to a 2-second neutral calibration.
- EMA smoothing and a ~300 ms hold before switching stickers.
- All thresholds, weights and the sticker mapping in `config.json`.
- Keys: `Q`/`Esc` quit, `C` recalibrate, `D` debug bars.
- Clear messages when the camera is missing, busy or blocked.
- Automatic download of `face_landmarker.task` on first run.
- VS Code F5 launch configuration.

[Unreleased]: https://github.com/artyz1200-hub/face-to-sticker/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/artyz1200-hub/face-to-sticker/releases/tag/v1.0.0
