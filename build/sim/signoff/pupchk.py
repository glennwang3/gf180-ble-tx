#!/usr/bin/env python3
"""Power-up run (bars.py PUP=TR,T1,T2): what the chip sends and when the output follows the VCO, per 25 ns window.
    python3 pupchk.py RUN ...      (RUN folders of sim/bars)
Per window: supply at the chain (local), VDD_VCO (local), VCO running (CORE_CLK swing > 1 V) and 2 x CORE_CLK, output's
strongest line between 0.15 and 4 GHz.  "FOLLOWS": the strongest line is within 35 MHz of 2 x CORE_CLK, both over the
last 10 ns of the window (which resolves lines about 0.1 GHz apart)."""
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

W = 25e-9


def fit(x, dt, lo, hi):
    X, f = np.fft.fft(x - x.mean()), np.fft.fftfreq(len(x), dt)
    X[(f < lo) | (f > hi)] = 0
    z = np.fft.ifft(X)
    m = slice(len(z) // 6, -len(z) // 6)
    return np.polyfit(np.arange(len(z))[m] * dt, np.unwrap(np.angle(z[m])), 1)[0] / 2 / np.pi


for run in sys.argv[1:]:
    w = read_raw(f"{run}/wave.raw")
    t = w["time"]
    V = lambda n: w[f"v({n})"]   # noqa: E731
    print(f"== {run}: {t[-1] * 1e9:.0f} ns")
    print("   ns        supply_V     VDD_VCO  2xCORE_CLK  strongest output line     verdict")
    last = None
    for a in np.arange(0, t[-1] - W * 0.99, W):
        dt = 5e-12
        tg = np.arange(a, a + W, dt)
        G = lambda n: np.interp(tg, t, V(n))   # noqa: E731
        sup, vv = G("vchain") - G("gpa"), G("vdd_vco") - G("greg")
        cc, out = G("core_clk") - G("gpre"), G("out")
        q = tg > a + W - 10e-9
        on = np.ptp(cc[q]) > 1.0
        fc = 2 * fit(cc[q], dt, 0.3e9, 1.9e9) if on else np.nan
        h = np.hanning(q.sum())
        S = np.abs(np.fft.rfft((out[q] - out[q].mean()) * h, 1 << 17)) * 2 / h.sum()
        f = np.fft.rfftfreq(1 << 17, dt)
        S[(f < 0.15e9) | (f > 4e9)] = 0
        i = int(S.argmax())
        if S[i] < 5e-3:
            v = "output quiet (< 5 mV)"
        elif not on:
            v = "VCO off, output active"
        elif abs(f[i] - fc) < 35e6:
            v = "FOLLOWS"
        else:
            v = "does NOT follow"
        print(f"  {a * 1e9:4.0f}-{(a + W) * 1e9:4.0f}  {sup.min():.2f}..{sup.max():.2f}  {vv[q].mean():7.3f}  "
              f"{fc / 1e9:9.4f}   {f[i] / 1e9:6.3f} GHz {S[i] * 1e3:6.1f} mV     {v}")
        last = v
    print(f"{run}: last window: {last}")
