#!/usr/bin/env python3
"""Independent look at a power-up run (bars.py PUP=...): counts edges in the waveforms, no FFT and no phase fit.
    python3 pup5chk.py RUN [RUN ...]     (RUN folders of sim/bars; a run without a supply ramp works too)
Per window: VDD_VCO, VCO frequency (2 x CORE_CLK, rising edges through the window's mid level), the output's frequency
(rising edges of v(out) through its mean), supply current of vdd and of the PA.  Then the prescaler: every full period
in the last 400 ns, in ring cycles (2 x CORE_CLK edges, interpolated)."""
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402


def rises(t, x, lev):
    i = np.where((x[:-1] < lev) & (x[1:] >= lev))[0]
    return t[i] + (lev - x[i]) / (x[i + 1] - x[i]) * (t[i + 1] - t[i])


def freq(t, x, a, b):
    m = (t >= a) & (t <= b)
    tt, xx = t[m], x[m]
    if len(xx) < 10 or np.ptp(xx) < 0.02:
        return np.nan, 0
    e = rises(tt, xx, 0.5 * (xx.max() + xx.min()))
    return ((len(e) - 1) / (e[-1] - e[0]) if len(e) > 2 else np.nan), len(e)


for run in sys.argv[1:]:
    w = read_raw(f"{run}/wave.raw")
    t = w["time"]
    V = lambda n: w[f"v({n})"]   # noqa: E731
    vv = V("vdd_vco") - V("greg")
    cc = V("core_clk") - V("gpre")
    out = V("out")
    pr = V("prescaled") - V("gpre")
    print(f"== {run}: {t[-1] * 1e9:.1f} ns, {len(t)} points; signals: {' '.join(sorted(w))}")
    if t[-1] > 1e-6:
        edges = list(np.arange(0, 1.4e-6, 0.2e-6)) + list(np.arange(1.4e-6, 2.0e-6, 0.05e-6)) + \
            list(np.arange(2.0e-6, t[-1] + 1e-12, 0.25e-6))
    else:
        edges = list(np.linspace(0, t[-1], 9))
    print("   window ns     VDD_VCO min..max (mean)     2xCORE_CLK GHz (edges)   OUT GHz (edges)   OUT pk-pk V   i(vdd) mA   i(PA) mA")
    for a, b in zip(edges[:-1], edges[1:]):
        m = (t >= a) & (t <= b)
        if m.sum() < 10:
            continue
        fc, nc = freq(t, cc, a, b)
        fo, no = freq(t, out, a, b)
        mean = lambda x: np.trapezoid(x[m], t[m]) / (t[m][-1] - t[m][0])   # noqa: E731
        print(f"  {a * 1e9:6.0f}-{b * 1e9:6.0f}  {vv[m].min():6.3f}..{vv[m].max():6.3f} ({mean(vv):6.3f})"
              f"   {2 * fc / 1e9:8.4f} ({nc:4d})   {fo / 1e9:8.4f} ({no:4d})   {np.ptp(out[m]):7.3f}"
              f"   {-1e3 * mean(w['i(vmain)']):7.2f}   {-1e3 * mean(w['i(vpa)']):7.2f}")
    m = t > 1.5 * 0 + (1.4e-6 if t[-1] > 1e-6 else 0)
    k = int(np.argmin(np.where(m, vv, 9)))
    print(f"lowest VDD_VCO after {1400 if t[-1] > 1e-6 else 0} ns: {vv[k]:.3f} V at {t[k] * 1e9:.1f} ns")
    a = max(0.0, t[-1] - 400e-9)
    q = t >= a
    ce = rises(t[q], cc[q], 0.5 * (cc[q].max() + cc[q].min()))
    pe = rises(t[q], pr[q], 0.5 * (pr[q].max() + pr[q].min())) if np.ptp(pr[q]) > 1 else np.array([])
    if len(pe) > 1 and len(ce) > 3:
        n = 2 * np.interp(pe, ce, np.arange(len(ce)))
        d = np.diff(n)
        print(f"prescaler, last {(t[-1] - a) * 1e9:.0f} ns: {len(d)} full periods, ring cycles per period "
              f"{d.min():.3f}..{d.max():.3f}, period {np.diff(pe).mean() * 1e9:.3f} ns")
    else:
        print(f"prescaler, last {(t[-1] - a) * 1e9:.0f} ns: fewer than 2 edges (swing {np.ptp(pr[q]):.2f} V)")
    eo = rises(t[q], out[q], out[q].mean())
    fc, _ = freq(t, cc, a, t[-1])
    fo, _ = freq(t, out, a, t[-1])
    print(f"last {(t[-1] - a) * 1e9:.0f} ns: 2 x CORE_CLK {2 * fc / 1e6:.3f} MHz, OUT {fo / 1e6:.3f} MHz, "
          f"difference {(fo - 2 * fc) / 1e6:+.3f} MHz; OUT period {np.diff(eo).min() * 1e12:.1f}..{np.diff(eo).max() * 1e12:.1f} ps")
