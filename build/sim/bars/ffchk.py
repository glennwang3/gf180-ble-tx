# short runs in detail, 3 ns windows: is the VCO running (VDD_VCO, CORE_CLK swing / frequency), output frequency, supply ripple
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw
for run in sys.argv[1:]:
    r = read_raw(run + "/wave.raw"); w = r[0] if isinstance(r, tuple) else r
    t = np.real(w["time"]); V = lambda n: np.real(w[n])
    print(f"== {run} (ends {t[-1] * 1e9:.1f} ns)")
    print("   ns        VDD_VCO   CORE_CLK min..max (edges -> 2x f GHz)    output: f GHz, mV peak     chain supply mVpp   I_PA mA")
    for a in np.arange(0, t[-1] * 1e9 - 2.9, 3.0):
        tg = np.arange(a * 1e-9, (a + 3) * 1e-9, 5e-12); G = lambda n: np.interp(tg, t, V(n))
        cc = G("v(core_clk)") - G("v(gpre)"); m = 0.5 * (cc.max() + cc.min())
        e = np.nonzero((cc[1:] > m) & (cc[:-1] <= m))[0]
        fc = 2 * (len(e) - 1) / (tg[e[-1]] - tg[e[0]]) / 1e9 if len(e) > 1 else float("nan")
        x = G("v(out)"); x = x - x.mean(); z = np.nonzero((x[1:] > 0) & (x[:-1] <= 0))[0]
        fo = (len(z) - 1) / (tg[z[-1]] - tg[z[0]]) / 1e9 if len(z) > 1 else float("nan")
        print(f"   {a:4.0f}-{a + 3:2.0f}   {(G('v(vdd_vco)') - G('v(greg)')).mean():6.3f}   {cc.min():5.2f} .. {cc.max():5.2f}  ({len(e)} -> {fc:5.2f})            "
              f"{fo:5.2f}, {0.5 * np.ptp(x) * 1e3:4.0f}          {np.ptp(G('v(vchain)') - G('v(gpa)')) * 1e3:6.0f}          {-G('i(vpa)').mean() * 1e3:5.1f}")
