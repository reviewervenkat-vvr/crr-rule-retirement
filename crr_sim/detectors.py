"""
Per-rule ADWIN and HDDM-A detectors on each rule's error stream (1 = wrong decision).

ADWIN : Bifet & Gavalda (2007), ADWIN2 with river's defaults (delta = 0.002, clock 32,
        5 buckets per row, minimum sub-window 5, grace period 10). C core in adwin.c.
HDDM-A: Frias-Blanco et al. (2015), A-test, one-sided (error increase), river's defaults
        (drift confidence 0.001). Vectorised in numpy.
Both raise an alarm only for an increase in the error rate; neither uses the floor.
"""
import ctypes, os, subprocess
import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_so = os.path.join(_here, "_adwin.so")
_lib = None
try:
    if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(os.path.join(_here, "adwin.c")):
        subprocess.check_call(["gcc", "-O2", "-shared", "-fPIC", "-o", _so, os.path.join(_here, "adwin.c"), "-lm"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _lib = ctypes.CDLL(_so)
    _lib.adwin_state_size.restype = ctypes.c_int
    _SZ = _lib.adwin_state_size()
    _lib.adwin_update.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p,
                                  ctypes.c_double, ctypes.c_void_p]
except Exception:          # no C compiler (e.g. Windows): use the identical pure-Python port
    _lib = None

ADWIN_DELTA = 0.002
HDDM_DRIFT = 0.001


class ADWIN:
    """n independent ADWIN windows; stream id = r * m + j."""
    def __init__(self, n, delta=ADWIN_DELTA):
        self.py = None
        if _lib is None:
            from adwin_py import ADWINPy
            self.py = ADWINPy(n, delta); return
        self.buf = np.zeros(n * _SZ, dtype=np.uint8)
        self.delta = delta

    def update(self, ids, err):
        if self.py is not None:
            return np.array(self.py.update(ids, err), dtype=bool)
        ids = np.ascontiguousarray(ids, dtype=np.int32)
        x = np.ascontiguousarray(err, dtype=np.float64)
        out = np.zeros(ids.size, dtype=np.int32)
        _lib.adwin_update(self.buf.ctypes.data, ids.size, ids.ctypes.data, x.ctypes.data,
                          self.delta, out.ctypes.data)
        return out.astype(bool)


ADWIN_BACKEND = "C" if _lib is not None else "Python port"


class HDDMA:
    """HDDM with the A-test (Hoeffding bound on averages), one-sided."""
    def __init__(self, shape, drift=HDDM_DRIFT):
        self.n = np.zeros(shape); self.c = np.zeros(shape)
        self.nmin = np.zeros(shape); self.cmin = np.zeros(shape)
        self.ln = np.log(1.0 / drift)      # window-update bounds
        self.ln2 = np.log(2.0 / drift)     # mean-increase test, as in River / Frias-Blanco et al.

    def update(self, r, j, err):
        n = self.n[r, j] + 1; c = self.c[r, j] + err
        nmin = self.nmin[r, j]; cmin = self.cmin[r, j]
        eps = lambda k: np.sqrt(self.ln / (2.0 * k))
        with np.errstate(divide="ignore", invalid="ignore"):
            upd = (nmin == 0) | (c / n + eps(n) <= cmin / np.where(nmin > 0, nmin, 1) + eps(np.where(nmin > 0, nmin, 1)))
        nmin = np.where(upd, n, nmin); cmin = np.where(upd, c, cmin)
        with np.errstate(divide="ignore", invalid="ignore"):
            mm = (n - nmin) / (nmin * n)
            cota = np.sqrt(mm / 2.0 * self.ln2)
            alarm = (n > nmin) & (c / n - cmin / nmin >= cota)
        self.n[r, j], self.c[r, j], self.nmin[r, j], self.cmin[r, j] = n, c, nmin, cmin
        return alarm
