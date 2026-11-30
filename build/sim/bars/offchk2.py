# VCO-off runs, every node against the CHIP's ground (not the board's):  python3 offchk2.py RUN...
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw
for run in sys.argv[1:]:
    r = read_raw(run + "/wave.raw"); w = r[0] if isinstance(r, tuple) else r
    t = np.real(w["time"]); V = lambda n: np.real(w[n]); te = t[-1]
    tg = np.arange(0.5 * te, te, 5e-12); G = lambda n: np.interp(tg, t, V(n))
    h = np.hanning(len(tg)); f = np.fft.rfftfreq(1 << 17, 5e-12) / 1e9
    def show(name, x):
        S = np.abs(np.fft.rfft((x - x.mean()) * h, 1 << 17)) * 2 / h.sum(); o = []
        for _ in range(3):
            i = int(S.argmax()); o.append(f"{f[i]:.2f} GHz {S[i] * 1e3:.1f} mV"); S[(f > f[i] - 0.12) & (f < f[i] + 0.12)] = 0
        print(f"  {name:34s} swing {np.ptp(x) * 1e3:7.1f} mVpp, mean {x.mean():5.2f} V   ({'; '.join(o)})")
    print(f"== {run}, {0.5 * te * 1e9:.0f} .. {te * 1e9:.0f} ns, against the chip ground")
    worst = max((np.ptp(G(f"v(o{i}{s})") - G("v(greg)")), f"o{i}{s}") for i in range(1, 5) for s in "pn")
    print(f"  VCO outputs: largest swing {worst[0] * 1e3:.1f} mVpp ({worst[1]}) -> " + ("VCO IS OFF" if worst[0] < 0.03 else "VCO IS NOT QUIET"))
    show("chain input rf_drv1", G("v(rf_drv1)") - G("v(gpa)"))
    show("doubler_k", G("v(doubler_k)") - G("v(gpa)"))
    show("PA gate d1", G("v(d1)") - G("v(gpa)"))
    show("antenna output (board)", G("v(out)"))
    show("chain supply vchain - gpa", G("v(vchain)") - G("v(gpa)"))
    show("regulator ground - PA ground", G("v(greg)") - G("v(gpa)"))
