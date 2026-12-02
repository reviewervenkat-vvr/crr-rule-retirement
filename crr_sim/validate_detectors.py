"""
Check the custom ADWIN and HDDM-A detectors (detectors.py) against River's reference implementations.

Runs identical Bernoulli error streams through both and compares the first alarm time.
Our ADWIN alarms only on an INCREASE of the error rate, so River's ADWIN alarms are counted
only when the window mean rose (River's ADWIN reacts to changes in either direction).
River's HDDM_A is one-sided (increase) by default, which matches ours.

Usage (needs `pip install river numpy`):
    python validate_detectors.py            -> prints a table and writes validate_detectors.json
"""
import json, sys
import numpy as np
from detectors import ADWIN, HDDMA, ADWIN_BACKEND

try:
    from river import drift
except ImportError:
    sys.exit("River is not installed: pip install river")

def river_adwin_first(x):
    d = drift.ADWIN()  # River defaults: delta=0.002, clock=32, max_buckets=5, min_window_length=5, grace_period=10
    prev_mean = None
    for t, v in enumerate(x):
        before = getattr(d, "estimation", 0.0)
        d.update(float(v))
        if d.drift_detected and getattr(d, "estimation", 1.0) > before - 1e-12:
            return t
    return -1

def river_hddm_first(x):
    cls = getattr(drift.binary, "HDDM_A", None) or getattr(drift.binary, "HDDMA")
    d = cls()  # River defaults: drift_confidence=0.001, one-sided
    for t, v in enumerate(x):
        d.update(bool(v))
        if d.drift_detected:
            return t
    return -1

def ours_first(x, kind):
    det = ADWIN(1) if kind == "adwin" else HDDMA((1, 1))
    for t, v in enumerate(x):
        if kind == "adwin":
            a = det.update(np.array([0]), np.array([float(v)]))[0]
        else:
            a = det.update(np.array([0]), np.array([0]), np.array([float(v)]))[0]
        if a:
            return t
    return -1

def main(R=200, T=6000, seed=7):
    print("Our ADWIN backend:", ADWIN_BACKEND)
    rng = np.random.default_rng(seed)
    cases = [("null p=0.15", 0.15, 0.15), ("null p=0.20", 0.20, 0.20),
             ("0.15->0.30 at 3000", 0.15, 0.30), ("0.15->0.20 at 3000", 0.15, 0.20)]
    out = {}
    print(f"{'case':22s} {'detector':8s} {'alarm ours':>10s} {'alarm River':>11s} {'median t ours':>13s} {'median t River':>14s} {'same t':>7s}")
    for name, p0, p1 in cases:
        res = {"adwin": [], "hddm": []}
        for r in range(R):
            x = np.r_[rng.random(3000) < p0, rng.random(T - 3000) < p1].astype(int)
            for kind in res:
                a = ours_first(x, kind)
                b = river_adwin_first(x) if kind == "adwin" else river_hddm_first(x)
                res[kind].append((a, b))
        out[name] = {}
        for kind, v in res.items():
            v = np.array(v)
            ao, ar = (v[:, 0] >= 0), (v[:, 1] >= 0)
            mo = float(np.median(v[ao, 0])) if ao.any() else float("nan")
            mr = float(np.median(v[ar, 1])) if ar.any() else float("nan")
            same = float(np.mean(v[:, 0] == v[:, 1]))
            out[name][kind] = dict(alarm_ours=float(ao.mean()), alarm_river=float(ar.mean()),
                                   median_ours=mo, median_river=mr, identical_first_alarm=same)
            print(f"{name:22s} {kind:8s} {ao.mean():10.3f} {ar.mean():11.3f} {mo:13.0f} {mr:14.0f} {same:7.2f}")
    out["adwin_backend"] = ADWIN_BACKEND
    json.dump(out, open("validate_detectors.json", "w"), indent=1)
    print("Saved validate_detectors.json")

if __name__ == "__main__":
    main()
