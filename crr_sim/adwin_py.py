"""Pure-Python port of adwin.c (same algorithm, same constants), for machines without a C compiler.
Checked against the C version on identical streams (check_adwin_port.py)."""
import math

ROWS, MB, MINW, CLOCK, GRACE = 26, 5, 5.0, 32, 10


class Win:
    def __init__(self):
        self.rows = [[] for _ in range(ROWS)]   # bucket sums per row, oldest first
        self.width = 0.0; self.total = 0.0; self.tick = 0; self.nrows = 0

    def _insert(self, x):
        self.rows[0].append(x)
        self.width += 1.0; self.total += x
        if self.nrows < 1:
            self.nrows = 1
        k = 0
        while k < ROWS - 1 and len(self.rows[k]) > MB:
            s = self.rows[k][0] + self.rows[k][1]
            del self.rows[k][0:2]
            self.rows[k + 1].append(s)
            if self.nrows < k + 2:
                self.nrows = k + 2
            k += 1

    def _drop_oldest(self):
        for k in range(self.nrows - 1, -1, -1):
            if self.rows[k]:
                s = self.rows[k].pop(0)
                self.width -= 2.0 ** k; self.total -= s
                if not self.rows[k] and k == self.nrows - 1:
                    self.nrows -= 1
                return

    def update(self, x, delta):
        self._insert(x)
        self.tick += 1
        alarm = False
        if self.tick % CLOCK != 0 or self.width <= GRACE:
            return False
        reduce = True
        while reduce:
            reduce = False
            n0 = u0 = 0.0; n1 = self.width; u1 = self.total
            var = (self.total - self.total * self.total / self.width) / self.width
            dprime = math.log(2.0 * math.log(self.width) / delta)
            for k in range(self.nrows - 1, -1, -1):
                if reduce:
                    break
                sz = 2.0 ** k
                for b in range(len(self.rows[k])):
                    n0 += sz; n1 -= sz; u0 += self.rows[k][b]; u1 -= self.rows[k][b]
                    if n1 < MINW:
                        break
                    if n0 < MINW:
                        continue
                    diff = u0 / n0 - u1 / n1
                    mrec = 1.0 / (n0 - MINW + 1.0) + 1.0 / (n1 - MINW + 1.0)
                    eps = math.sqrt(2.0 * mrec * var * dprime) + 2.0 / 3.0 * dprime * mrec
                    if abs(diff) >= eps:
                        reduce = True
                        if diff < 0:
                            alarm = True
                        self._drop_oldest()
                        break
            if self.width <= GRACE:
                break
        return alarm


class ADWINPy:
    """Same interface as detectors.ADWIN."""
    def __init__(self, n, delta=0.002):
        self.w = [Win() for _ in range(n)]; self.delta = delta

    def update(self, ids, err):
        return [self.w[int(i)].update(float(x), self.delta) for i, x in zip(ids, err)]
