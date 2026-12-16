# Contributing

Thanks for wanting to help! This is a small learning project, so every contribution is welcome, from a new sticker to a typo fix.

## Setup

```powershell
git clone https://github.com/artyz1200-hub/face-to-sticker.git
cd face-to-sticker
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Or open the folder in VS Code and press **F5**.

## Adding a new emotion / sticker

You don't need to touch the Python code.

1. Put the image in `stickers/` (png/webp/jpg, transparency supported, square works best). Use an image you made or one whose license allows reuse.
2. Add a block to `"emotions"` in `config.json`. Ready-made starting points are in [`examples/`](examples/).
3. Run the app, press `D`, make the face and tune the numbers until the bars turn green.
4. Check that the **existing** emotions still work. A new rule must not steal smile, grin or sad.
5. Open a pull request and include your final numbers and a short note on how you tested.

## Changing thresholds

Faces differ, so threshold changes need a short explanation: what didn't work before, what you changed and why. Please test with the debug view on.

## Code changes

- Keep it simple. The goal is code a beginner can read in one sitting.
- Run `ruff check --select E9,F .` before pushing (CI runs it too).
- One topic per pull request.

## Commit messages

We use short [Conventional Commits](https://www.conventionalcommits.org/) prefixes:

| Prefix | For |
|---|---|
| `feat:` | new feature or emotion |
| `fix:` | bug fix |
| `tune:` | threshold or weight changes |
| `docs:` | README, docs, comments |
| `chore:` / `ci:` | tooling, GitHub config |

## Branches

`main` is always runnable. Work on a branch such as `feature/surprised-sticker`, `fix/camera-error` or `docs/readme`, then open a pull request.
