"""Bit errors of an ideal GFSK signal (BT 0.5, index 0.5, 1 Mb/s) with frequency noise of a given density, seen by a receiver with a channel filter, an FM discriminator and a bit average.
No thermal noise of the receiver (strong signal).     ber(f, Sf) : f (Hz), Sf (Hz^2/Hz, one-sided) -> bit error rate, packet error rate (128 bits), rms error at the decision, worst corner"""
import numpy as np
from scipy import signal
OS = 32; dt = 1e-6 / OS
def gauss():
    t = np.arange(-2 * OS, 2 * OS + 1) * dt; B = 0.5e6; s = np.sqrt(np.log(2)) / (2 * np.pi * B); h = np.exp(-t ** 2 / (2 * s ** 2)); return h / h.sum()
def noise(f, Sf, N, rng, hp=12e3):
    q = np.fft.rfftfreq(N, dt); S = np.interp(np.log(np.maximum(q, 1.0)), np.log(f), Sf); S = S * (q / hp) ** 2 / (1 + (q / hp) ** 2); X = (rng.standard_normal(len(q)) + 1j * rng.standard_normal(len(q))) * np.sqrt(S / dt * N / 4); X[0] = 0; return np.fft.irfft(X, N)
def run(f, Sf, h=0.5, nb=1 << 17, seed=1, bw=0.65e6, pk=128, track=None):
    rng = np.random.default_rng(seed); b = rng.integers(0, 2, nb) * 2 - 1; fr = np.convolve(np.repeat(b, OS).astype(float), gauss(), "same") * h / 2 * 1e6; n = noise(f, Sf, len(fr), rng) if Sf is not None else 0
    z = np.exp(2j * np.pi * np.cumsum(fr + n) * dt); sos = signal.butter(4, bw, fs=1 / dt, output="sos"); z = signal.sosfiltfilt(sos, z); d = np.angle(z[1:] * np.conj(z[:-1])) / (2 * np.pi * dt); d = np.append(d, d[-1]); m = d.reshape(nb, OS)[:, OS // 4:3 * OS // 4].mean(1)
    # offset: each packet's own average of (received - nominal) over its first 40 bits (preamble + access address, known to the receiver)
    zr = np.exp(2j * np.pi * np.cumsum(fr) * dt); zr = signal.sosfiltfilt(sos, zr); r = np.angle(zr[1:] * np.conj(zr[:-1])) / (2 * np.pi * dt); r = np.append(r, r[-1]).reshape(nb, OS)[:, OS // 4:3 * OS // 4].mean(1); k = nb // pk; M, Rf, B = (x[:k * pk].reshape(k, pk) for x in (m, r, b)); off = (M - Rf)[:, :40].mean(1, keepdims=True); e = ((M - off) > 0) != (B > 0); err = (M - off - Rf)
    return dict(ber=float(e.mean()), per=float(e.any(1).mean()), rms=float(err.std()), margin=float(np.abs(Rf).min()))
if __name__ == "__main__":
    import sys; sys.path.insert(0, "/foss/designs/pll_compact/calfix7"); import regn3 as R
    print("no noise:", run(None, None))
    for c in R.LIB:
        f, n, i = R.noise(R.REG, "E03_VCO_REG_L", c); K = R.K_(c)
        for sc in (1, 0.5, 0.35, 0.25): r = run(f, (sc * K * n) ** 2); print(f"{c}: regulator noise x {sc:<4}: bit errors {r['ber'] * 100:.3f} %, packets with errors {r['per'] * 100:.1f} % of 128-bit packets; error at the decision {r['rms'] / 1e3:.0f} kHz rms (smallest signal {r['margin'] / 1e3:.0f})", flush=True)
