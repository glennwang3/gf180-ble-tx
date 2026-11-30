# VCO-off runs over time: largest swing of any VCO output node, chain input, PA gate (D1), output, supply;  python3 offchk.py RUN...
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw
for run in sys.argv[1:]:
    r = read_raw(run + "/wave.raw"); w = r[0] if isinstance(r, tuple) else r
    t = np.real(w["time"]); V = lambda n: np.real(w[n])
    print(f"== {run} (ends {t[-1] * 1e9:.0f} ns): swings in mVpp per 3 ns window")
    print("   ns       VCO outputs (largest)   differential (largest)   rf_drv1     d1      out (f GHz)      chain supply   I_PA mA")
    for a in np.arange(0, t[-1] * 1e9 - 2.9, 3.0):
        tg = np.arange(a * 1e-9, (a + 3) * 1e-9, 5e-12); G = lambda n: np.interp(tg, t, V(n))
        o = max(np.ptp(G(f"v(o{i}{s})")) for i in range(1, 5) for s in "pn") * 1e3
        d = max(np.ptp(G(f"v(o{i}p)") - G(f"v(o{i}n)")) for i in range(1, 5)) * 1e3
        x = G("v(out)"); x = x - x.mean(); z = np.nonzero((x[1:] > 0) & (x[:-1] <= 0))[0]
        fo = (len(z) - 1) / (tg[z[-1]] - tg[z[0]]) / 1e9 if len(z) > 1 else float("nan")
        print(f"   {a:3.0f}-{a + 3:2.0f}   {o:14.2f} {d:22.2f} {np.ptp(G('v(rf_drv1)')) * 1e3:17.2f} {np.ptp(G('v(d1)')) * 1e3:9.1f} "
              f"{np.ptp(x) * 1e3:9.2f} ({fo:4.2f}) {np.ptp(G('v(vchain)') - G('v(gpa)')) * 1e3:13.1f} {-G('i(vpa)').mean() * 1e3:9.1f}")
