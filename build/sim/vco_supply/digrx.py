"""What a receiver sees: the packet of the December pad-to-pad run (its DAC codes x MHz/code of the data runs) with and without the supply disturbance (dignoise.py transfer x SCALE),
through a channel filter and an FM discriminator.  BLE modulation figures as in the test specification (df1avg for 11110000 needs its own pattern and is not given).     python3 digrx.py [SCALE ...]"""
import json, sys
import numpy as np
from scipy import signal
A_ = sys.argv[1:]; exec(open("/foss/designs/pll_compact/calfix6/digeval.py").read().split("PK = (t0")[0].replace("sys.argv[1] if len(sys.argv) > 1 else", "'board' if 1 else").replace("float(sys.argv[2]) if len(sys.argv) > 2 else", ""))
KC = {"ff-40": 2.129e3, "tt27": 2.130e3, "tt50": 2.119e3, "ss50": 2.034e3}; dt = 2e-9; x0 = t0 - 2e-6; T = 134e-6; g = x0 + dt * np.arange(int(T / dt))
code = sum((np.interp(g, W[:, 0], W[:, FC[b]]) > 1.65) * (1 << b) for b in range(8)).astype(int); code = np.where(code > 127, code - 256, code); nz = np.nonzero(code)[0]; st = g[nz[0]]; st_ = st + 0.75e-6; nb = 128
t, ii = cur(x0, x0 + T, dt); N = len(t); F = np.fft.rfft(ii - ii.mean()); q = np.fft.rfftfreq(N, dt); m2 = json.load(open(d + "/check.json")) if True else {}
def demod(fr, bw):
    ph = 2 * np.pi * np.cumsum(fr) * dt; z = np.exp(1j * ph); sos = signal.butter(4, bw, fs=1 / dt, output="sos"); z = signal.sosfiltfilt(sos, z); return np.gradient(np.unwrap(np.angle(z)), dt) / 2 / np.pi
def bits(fd, off):
    s = [fd[int((off + k * 1e-6) / dt):int((off + (k + 1) * 1e-6) / dt)] for k in range(nb)]; return np.array([x[len(x) // 4: 3 * len(x) // 4].mean() for x in s]), np.array([np.abs(x).max() for x in s])
for c in ("ff-40", "tt27", "tt50", "ss50"):
    a = np.loadtxt(f"{O}/dn_{c}_board.txt"); H = (a[:, 1] + 1j * a[:, 2]) - (a[:, 4] + 1j * a[:, 5]); fa = a[:, 0]; v = np.loadtxt(f"{S}/lock/vcovddH_{c}.txt"); v0 = json.load(open(f"/foss/designs/pll_compact/calfix6/paper/cold/cold_{c}.json"))["VDD_VCO"]; u = 1e9 if v[0, 1] < 1e3 else 1; K = (np.interp(v0 + 0.03, v[:, 0], v[:, 1]) - np.interp(v0 - 0.03, v[:, 0], v[:, 1])) / 0.06 * u; K *= 2 if np.interp(v0, v[:, 0], v[:, 1]) * u < 2e9 else 1
    df0 = -np.fft.irfft(F * (np.interp(q, fa, H.real, right=0) + 1j * np.interp(q, fa, H.imag, right=0)) * (1j * q / (1j * q + 12e3)) * K, N) * -1; want = KC[c] * code
    ref = demod(want, 0.65e6); best = max(((np.abs(bits(ref, st - x0 + o)[0]).min(), o) for o in np.arange(-0.5e-6, 1.6e-6, 0.125e-6))); off = st - x0 + best[1]; b0, _ = bits(ref, off); tx = b0 > 0
    for sc in ([float(x) for x in A_] or [0.0, 1.0]):
        fd = demod(want + sc * df0, 0.65e6); b, pk = bits(fd, off); err = b - b0; alt = np.array([k for k in range(1, nb - 1) if tx[k - 1] != tx[k] and tx[k + 1] != tx[k]]); e = fd[int(off / dt):int((off + nb * 1e-6) / dt)] - ref[int(off / dt):int((off + nb * 1e-6) / dt)]
        print(f"{c} disturbance x {sc:<5g}: wrong bits {int(((b > 0) != tx).sum())} of {nb}; smallest eye {np.where(tx, b, -b).min() / 1e3:+.0f} kHz (without: {np.abs(b0).min() / 1e3:.0f}); error after the channel filter rms {e.std() / 1e3:.0f} kHz; single-bit peaks (df2max): {np.mean(pk[alt] > 185e3) * 100:.0f} % above 185 kHz, mean {pk[alt].mean() / 1e3:.0f} kHz", flush=True)
