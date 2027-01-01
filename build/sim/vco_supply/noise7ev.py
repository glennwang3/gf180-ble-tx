"""noise7.py's runs again: slots of 125 ns in one clean window (0.8 .. 3.8 us after the packet piece starts), against their mean.     python3 noise7ev.py"""
import glob, json, os
import numpy as np
S = "/foss/designs/pll_compact/sim"; os.chdir(S + "/psrr"); TS, TL = 2.2e-6, 5e-6; out = {}
for c in ("ff-40", "tt27", "tt50", "ss50"):
    for v in ("old", "new"):
        f = f"n7b_{v}_{c}.txt"
        if not os.path.exists(f): continue
        a = np.loadtxt(f)
        if a[-1, 0] < TS + TL - 5e-9: continue
        tt, vv = a[:, 0], a[:, 1] - a[:, 3]; vt = np.loadtxt(f"{S}/lock/vcovddH_{c}.txt"); g = TS + 0.8e-6 + 0.25e-9 * np.arange(24 * 500); n = len(g)
        fr = np.interp(np.interp(g, tt, vv), vt[:, 0], vt[:, 1]) * (1e9 if vt[0, 1] < 1e3 else 1); fr *= 2 if fr.mean() < 2e9 else 1; fr -= fr.mean(); sl = fr.reshape(-1, 500).mean(1); k = len(sl) // 8 * 8; bit = sl[:k].reshape(-1, 8).mean(1)
        ph = 2 * np.pi * np.cumsum(fr) * 0.25e-9; w = np.hanning(n); X = np.abs(np.fft.fft(np.exp(1j * ph) * w)) / w.sum(); q = np.fft.fftfreq(n, 0.25e-9); lev = lambda fo, b=0.3e6: 20 * np.log10(max(X[np.abs(q - fo) < b].max(), X[np.abs(q + fo) < b].max()) / X[np.abs(q) < b].max())
        out[f"{v}_{c}"] = dict(slot=float(sl.std() / 1e3), slotmax=float(np.abs(sl).max() / 1e3), bit=float(bit.std() / 1e3), bitmax=float(np.abs(bit).max() / 1e3), lines={m: float(lev(m * 1e6)) for m in (1, 2, 4, 8, 16, 32)}); o = out[f"{v}_{c}"]
        print(f"{c:6s} {v}: slots rms {o['slot']:4.0f} kHz, max {o['slotmax']:5.0f}; whole bits rms {o['bit']:5.1f}, max {o['bitmax']:5.1f} kHz; lines " + ", ".join(f"{m} MHz {y:+.0f}" for m, y in o["lines"].items()))
json.dump(out, open("noise7.json", "w"), indent=1)
