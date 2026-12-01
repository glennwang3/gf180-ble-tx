# one line per short bond-wire run: last 60 % of the run, against the chip's own ground;  python3 quickres.py RUN...
import sys, os, re
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw
for run in sys.argv[1:]:
    log = open(run + "/log.txt", errors="ignore").read()
    stop = float(re.search(r"^tran [0-9.]+p ([0-9.]+)n", open(run + "/t.sp").read(), re.M).group(1)) * 1e-9
    if not os.path.exists(run + "/wave.raw") or "too small" in log:
        print(f"{run}: FAILED (simulation did not finish)"); continue
    r = read_raw(run + "/wave.raw"); w = r[0] if isinstance(r, tuple) else r
    t = np.real(w["time"])
    if t[-1] < stop * 0.999:
        print(f"{run}: FAILED (stopped at {t[-1] * 1e9:.1f} of {stop * 1e9:.0f} ns)"); continue
    V = lambda n: np.real(w[n])
    te = t[-1]; tg = np.arange(0.4 * te, te, 5e-12); G = lambda n: np.interp(tg, t, V(n))
    sup = G("v(vchain)") - G("v(gpa)")
    cc = G("v(core_clk)") - G("v(gpre)"); th = 0.5 * (cc.min() + cc.max()); hy = 0.12 * np.ptp(cc)
    e, st = [], cc[0] > th
    for k in np.nonzero((cc > th + hy) | (cc < th - hy))[0]:
        hi = cc[k] > th + hy
        if hi and not st: e.append(tg[k])
        st = hi
    x = G("v(out)"); x = x - x.mean(); z = np.nonzero((x[1:] > 0) & (x[:-1] <= 0))[0]
    # last 5 ns only: the VCO sweeps up during start-up, so compare both frequencies over the same short window
    n = tg[-1] - 6e-9; e6 = [q for q in e if q > n]; z6 = [tg[q] for q in z if tg[q] > n]
    fw = 2 * (len(e6) - 1) / (e6[-1] - e6[0]) / 1e9 if len(e6) > 2 else float("nan")
    fo = (len(z6) - 1) / (z6[-1] - z6[0]) / 1e9 if len(z6) > 2 else float("nan")
    run_vco = np.ptp(cc[tg > n]) > 1.0 and len(e6) > 2
    amp = [0.5 * np.ptp(x[(tg >= a) & (tg < a + 2e-9)]) * 1e3 for a in np.arange(tg[0], tg[-1] - 2e-9, 2e-9)]
    rip = [np.ptp(sup[(tg >= a) & (tg < a + 2e-9)]) * 1e3 for a in np.arange(tg[0], tg[-1] - 2e-9, 2e-9)]
    if run_vco:
        verdict = "output FOLLOWS the VCO" if abs(fo - fw) < 0.04 else "OSCILLATES (output does not follow the VCO)"
    else:
        verdict = "VCO NOT RUNNING; " + ("QUIET (output below 5 mV)" if amp[-1] < 5 else
                                         ("output DYING OUT" if amp[-1] < 0.6 * amp[0] else "output does NOT die out"))
    print(f"{run}: VDD_VCO {(G('v(vdd_vco)') - G('v(greg)'))[-400:].mean():.2f} V, chain supply {sup.min():.2f} .. {sup.max():.2f} V; per 2 ns: "
          f"ripple {' '.join('%.0f' % a for a in rip)} mVpp, output {' '.join('%.0f' % a for a in amp)} mV; PA ground "
          f"{np.ptp(G('v(gpa)')) * 1e3:.0f} mVpp; 2xCORE_CLK {fw:.3f}, output {fo:.3f} GHz -> {verdict}")
