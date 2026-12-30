"""Finished RF runs: is the output locked to the VCO (phase against CORE_CLK), its power, the half-frequency line, and the strongest other line
outside the carrier's own peak (+-2.5 / window).   python3 lockchk.py RUN..."""
import json, sys
import numpy as np
P = "/foss/designs/pll_compact/sim"; sys.path[:0] = [P]
from rawread import read_raw
for r in sys.argv[1:]:
    w = read_raw(f"{P}/bars/{r}/wave.raw"); t = w["time"]; dt = 4e-12; g = np.arange(0.4 * t[-1], t[-1] - 1e-9, dt); G = lambda n: np.interp(g, t, w[f"v({n})"]); R = json.load(open(f"{P}/bars/{r}/result.json"))["rows"][0]
    x = G("core_clk") - G("gpre"); x = x - 0.5 * (x.max() + x.min()); z = np.nonzero((x[:-1] < 0) & (x[1:] >= 0))[0]; zc = g[z] - x[z] * dt / (x[z + 1] - x[z]); f = np.polyfit(np.arange(len(zc)), zc, 1)[0] ** -1
    ph = np.interp(g, zc, 2 * np.pi * np.arange(len(zc))); m = (g > zc[1]) & (g < zc[-2]); o = G("out") - G("out").mean(); n = int(4e-9 / dt); h = np.hanning(n) * 2 / np.hanning(n).sum()
    A = lambda k: np.convolve(o * np.exp(-1j * k * ph), h, "same")[m][n:-n]; a2, a1 = A(2), A(1); p = np.degrees(np.unwrap(np.angle(a2))); db = lambda a: 10 * np.log10(np.abs(a).mean() ** 2 / 2 / 100 / 1e-3)
    N = 8 * len(o); X = np.abs(np.fft.rfft(o * np.hanning(len(o)), N)); q = np.fft.rfftfreq(N, dt); T = g[-1] - g[0]; c = X[np.abs(q - 2 * f) < 3 / T].max(); ok = (q > 0.3e9) & (q < 4e9) & (np.abs(q - 2 * f) > 2.5 / T) & (np.abs(q - f) > 2.5 / T) & (np.abs(q - 3 * f) > 2.5 / T); k = np.argmax(np.where(ok, X, 0))
    print(f"{r:10s} carrier {2 * f / 1e9:.4f} GHz {db(a2):+.2f} dBm, phase against the VCO: drift {p[-1] - p[0]:+.1f} deg, range {np.ptp(p):.1f} deg, amplitude {np.abs(a2).min() / np.abs(a2).max():.2f}; half {db(a1) - db(a2):+.1f} dBc; other {q[k] / 1e9:.3f} GHz {20 * np.log10(X[k] / c):+.1f} dBc; /{R['presc']:.2f}, VDD_VCO {R['VDD_VCO']:.3f} V, PA {R['I_PA_mA']:.1f} mA")
