"""Check that adwin_py.py gives the same alarms as the C core (adwin.c) on identical streams."""
import numpy as np
from detectors import ADWIN
from adwin_py import ADWINPy
rng = np.random.default_rng(5)
mismatch = 0; total = 0; alarms = 0
for trial in range(300):
    p0 = rng.uniform(0.05, 0.4); p1 = rng.uniform(0.0, 0.6); T = 4000; cp = rng.integers(200, 3800)
    x = np.r_[rng.random(cp) < p0, rng.random(T - cp) < p1].astype(float)
    c = ADWIN(1); py = ADWINPy(1)
    for v in x:
        a = bool(c.update(np.array([0]), np.array([v]))[0]); b = py.update([0], [v])[0]
        total += 1; mismatch += (a != b); alarms += a
print(f"steps {total}, C alarms {alarms}, mismatches {mismatch}")
