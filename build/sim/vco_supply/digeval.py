"""Frequency error and spurs caused by the digital part's supply current (dignoise.py's transfer, current of a whole packet from the December pad-to-pad run, VCO sensitivity of the lock runs).
   python3 digeval.py [ideal|board] [SCALE: factor on the transfer, e.g. 0.1 to see a fix]"""
import json, os, sys
import numpy as np
S = "/foss/designs/pll_compact/sim"; O = S + "/psrr"; tag = sys.argv[1] if len(sys.argv) > 1 else "board"; SC = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
d = S + "/signoff/p2p/tt27r4"; fn = d + "/p2p.raw"; h = open(fn, "rb").read(20000); i = h.index(b"Binary:\n") + 8; s = h[:i].decode("latin1").splitlines(); nv = int([x for x in s if x.startswith("No. Variables:")][0].split(":")[1]); k = s.index("Variables:"); names = [x.split()[1].lower() for x in s[k + 1:k + 1 + nv]]
n = (os.path.getsize(fn) - i) // (8 * nv); W = np.memmap(fn, "<f8", "r", i, (n, nv)); m = json.load(open(d + "/meta.json")); t0 = m["t_start_byte_end"]
FC = [names.index(f"v(fc{b})") for b in range(8)]
def cur(a, b, dt=0.5e-9):
    j = np.searchsorted(W[:, 0], [a - 5e-9, b + 5e-9]); t = np.array(W[j[0]:j[1], 0]); c = -np.array(W[j[0]:j[1], names.index("i(vmain)")]); q = np.concatenate([[0], np.cumsum(0.5 * (c[1:] + c[:-1]) * np.diff(t))]); g = a + dt * np.arange(int(round((b - a) / dt)) + 1); return g[:-1], np.diff(np.interp(g, t, q)) / dt
PK = (t0 + 4e-6, t0 + 4e-6 + 120e-6); ID = (t0 - 22e-6, t0 - 12e-6); res = {}
for c in ("ff-40", "tt27", "tt50", "ss50"):
    f = f"{O}/dn_{c}_{tag}.txt"
    if not os.path.exists(f): continue
    a = np.loadtxt(f); H = ((a[:, 1] + 1j * a[:, 2]) - (a[:, 4] + 1j * a[:, 5])) * SC; fa = a[:, 0]; v = np.loadtxt(f"{S}/lock/vcovddH_{c}.txt"); v0 = json.load(open(f"/foss/designs/pll_compact/calfix6/paper/cold/cold_{c}.json"))["VDD_VCO"]; K = float(np.interp(v0 + 0.03, v[:, 0], v[:, 1]) - np.interp(v0 - 0.03, v[:, 0], v[:, 1])) / 0.06 * (1e9 if v[0, 1] < 1e3 else 1)
    K *= 2 if np.interp(v0, v[:, 0], v[:, 1]) * (1e9 if v[0, 1] < 1e3 else 1) < 2e9 else 1; out = {}
    for nm, (x, y) in (("idle", ID), ("packet", PK)):
        t, ii = cur(x, y); N = len(t); F = np.fft.rfft(ii); q = np.fft.rfftfreq(N, t[1] - t[0]); Hq = np.interp(q, fa, H.real, right=0) + 1j * np.interp(q, fa, H.imag, right=0); hp = 1j * q / (1j * q + 12e3); df = np.fft.irfft(F * Hq * hp * K, N); ph = 2 * np.pi * np.cumsum(df) * (t[1] - t[0]); ph -= ph.mean()
        w = np.hanning(N); X = np.abs(np.fft.fft(np.exp(1j * ph) * w)) / w.sum(); qf = np.fft.fftfreq(N, t[1] - t[0]); lev = lambda fo, b=0.15e6: 20 * np.log10(max(X[np.abs(qf - fo) < b].max(), X[np.abs(qf + fo) < b].max()) / X[np.abs(qf) < b].max())
        sl = df[:N // 250 * 250].reshape(-1, 250).mean(1); bit = sl[:len(sl) // 8 * 8].reshape(-1, 8).mean(1)
        out[nm] = dict(lines={fo: round(lev(fo * 1e6), 1) for fo in (1, 2, 3, 4, 8, 16, 24, 32, 48, 64)}, slot_rms_kHz=round(float(sl.std()) / 1e3, 1), slot_max_kHz=round(float(np.abs(sl).max()) / 1e3, 1), bit_rms_kHz=round(float(bit.std()) / 1e3, 1), bit_max_kHz=round(float(np.abs(bit).max()) / 1e3, 1), df_MHz=[round(float(df.min()) / 1e6, 1), round(float(df.max()) / 1e6, 1)], carrier_dB=round(20 * np.log10(abs(np.exp(1j * ph).mean())), 2))
        print(f"{c} {nm:6s} K {K / 1e9:.2f} GHz/V: VCO frequency {df.min() / 1e6:+.1f} .. {df.max() / 1e6:+.1f} MHz around the carrier; lines (dBc) " + ", ".join(f"{a} MHz {b:+.0f}" for a, b in out[nm]["lines"].items()) + f"; 125 ns slots: rms {out[nm]['slot_rms_kHz']} kHz, max {out[nm]['slot_max_kHz']}; whole bits: rms {out[nm]['bit_rms_kHz']}, max {out[nm]['bit_max_kHz']} kHz; carrier {out[nm]['carrier_dB']} dB", flush=True)
    res[c] = out
json.dump(res, open(f"{O}/digeval_{tag}_{SC:g}.json", "w"), indent=1)
