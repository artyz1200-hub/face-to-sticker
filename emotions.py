"""Blendshapes -> emotion. All numbers come from config.json."""
import time


def value(name, shapes):
    """Blendshape value; 'mouthSmile' = average of mouthSmileLeft/Right."""
    if name in shapes:
        return shapes[name]
    left, right = shapes.get(name + "Left"), shapes.get(name + "Right")
    if left is None or right is None:
        raise KeyError(f"Unknown blendshape in config.json: {name}")
    return (left + right) / 2


def evaluate(rule, d):
    """Return (score, fires, checks). checks = [(kind, name, value, limit, ok)] for debug bars."""
    score = sum(w * value(n, d) for n, w in rule.get("weights", {}).items())
    checks = [("min", n, value(n, d), lim, value(n, d) >= lim) for n, lim in rule.get("min", {}).items()]
    checks += [("max", n, value(n, d), lim, value(n, d) <= lim) for n, lim in rule.get("max", {}).items()]
    any_checks = [("any", n, value(n, d), lim, value(n, d) >= lim) for n, lim in rule.get("min_any", {}).items()]
    fires = score >= rule["threshold"] and all(c[4] for c in checks)
    if any_checks:
        fires = fires and any(c[4] for c in any_checks)
    return score, fires, checks + any_checks


class EmotionDetector:
    def __init__(self, cfg):
        self.cfg = cfg
        self.rules = cfg["emotions"]
        self.reset()

    def reset(self):
        """Start (re)calibration."""
        self.baseline = None
        self.calib_samples = []
        self.calib_start = None
        self.smooth = None
        self.current = "neutral"
        self.candidate, self.candidate_since = "neutral", 0.0
        self.results = {}

    @property
    def calibrating(self):
        return self.baseline is None

    def calib_progress(self):
        if self.calib_start is None:
            return 0.0
        return min(1.0, (time.time() - self.calib_start) / self.cfg["calibration_seconds"])

    def update(self, shapes):
        """shapes: dict blendshape -> score for this frame (or None if no face)."""
        now = time.time()
        if shapes is None:
            return self.current

        if self.calibrating:
            if self.calib_start is None:
                self.calib_start = now
            self.calib_samples.append(shapes)
            if self.calib_progress() >= 1.0:
                n = len(self.calib_samples)
                self.baseline = {k: sum(s[k] for s in self.calib_samples) / n for k in shapes}
            return self.current

        # EMA smoothing, then measure relative to neutral face (never below 0)
        a = self.cfg["ema_alpha"]
        if self.smooth is None:
            self.smooth = dict(shapes)
        else:
            self.smooth = {k: a * v + (1 - a) * self.smooth[k] for k, v in shapes.items()}
        delta = {k: max(0.0, v - self.baseline[k]) for k, v in self.smooth.items()}

        self.results = {name: evaluate(rule, delta) for name, rule in self.rules.items()}
        firing = [(s / self.rules[n]["threshold"], n) for n, (s, f, _) in self.results.items() if f]
        best = max(firing)[1] if firing else "neutral"

        # switch only when the new emotion has held for hold_ms
        if best != self.candidate:
            self.candidate, self.candidate_since = best, now
        if best != self.current and (now - self.candidate_since) * 1000 >= self.cfg["hold_ms"]:
            self.current = best
        return self.current
