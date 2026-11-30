# cycle-slip check of a lock.py FDBK run: reference vs PFD-feedback rising edges after T0 us, and the largest
# reference-to-feedback edge offset in the last 30 us
import sys
import numpy as np
run, t0 = sys.argv[1], float(sys.argv[2]) * 1e-6
r = np.loadtxt(f"/foss/designs/pll_compact/sim/lock/{run}/ref.txt"); p = np.loadtxt(f"/foss/designs/pll_compact/sim/lock/{run}/pad.txt")
def e(t, x):
    i = np.nonzero((x[:-1] < 1.65) & (x[1:] >= 1.65))[0]
    return t[i] + (1.65 - x[i]) / (x[i + 1] - x[i]) * (t[i + 1] - t[i])
er, ef = e(r[:, 0], r[:, 1]), e(p[:, 0], p[:, 7])
a, b = er[er > t0], ef[ef > t0]
tl = r[-1, 0] - 30e-6
off = [(f - rr) * 1e9 for rr in er[er > tl] for f in ef[(ef > rr - 0.5e-6) & (ef < rr + 0.5e-6)][:1]]
print(f"{run}: after {t0 * 1e6:.0f} us: {len(a)} reference / {len(b)} feedback edges -> "
      f"{'no lost cycles' if len(a) == len(b) else 'CYCLE SLIP'};  feedback - reference edge, last 30 us: "
      f"{min(off):+.1f} .. {max(off):+.1f} ns")
