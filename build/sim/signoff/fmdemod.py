#!/usr/bin/env python3
"""FM demodulation of a tx_corner run (or any RF transient with v(out)): band-pass around the carrier (+-60 MHz) in
the frequency domain, analytic signal, unwrapped phase -> frequency per 125 ns code slot (phase difference across
the slot, no zero-crossing counting, so harmonics / glitches cannot add or drop cycles).  The carrier and its slow
drift (polynomial order 2) are fitted together with the deviation per code over the slots from T_FROM (VCO start-up
excluded).  BLE metrics on symbol averages (1 us, as a receiver integrates) and at symbol centres.
    python3 fmdemod.py RUNDIR [BITS] [T_FROM_us]
"""
import json
import os
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

run = sys.argv[1]
bits = sys.argv[2] if len(sys.argv) > 2 else "01010011"
tfrom = float(sys.argv[3]) * 1e-6 if len(sys.argv) > 3 else 1.0e-6
TS, TC, SPS, STEP = 0.4e-6, 125e-9, 8, 2e3
lead = 6
if os.path.exists(f"{run}/meta.json"):                          # tx_so.py: shorter start-up and lead-in
    _m = json.load(open(f"{run}/meta.json"))
    TS, lead = _m["TS"], _m["lead"]
    if len(sys.argv) <= 3:
        tfrom = _m["tfrom"]
code = np.loadtxt(f"{run}/codes.txt")
w = read_raw(f"{run}/wave.raw")
t = w["time"]
dt = 4e-12
tg = np.arange(0, t[-1], dt)
x = np.interp(tg, t, w["v(out)"])
x = x - x.mean()
X = np.fft.rfft(x)
fq = np.fft.rfftfreq(len(x), dt)
band = (fq > 1.5e9) & (fq < 3.5e9)
fc = fq[band][np.argmax(np.abs(X[band]))]
H = np.zeros(len(fq))
H[(fq > fc - 60e6) & (fq < fc + 60e6)] = 2.0                      # analytic: positive frequencies only, doubled
z = np.fft.irfft(X * H, n=len(x)) + 1j * np.fft.irfft(-1j * X * H, n=len(x))
ph = np.unwrap(np.angle(z))
slots = TS + np.arange(len(code)) * TC


def fslot(a):
    i0, i1 = int((a + 5e-9) / dt), int((a + TC - 5e-9) / dt)
    return (ph[i1] - ph[i0]) / (2 * np.pi * (i1 - i0) * dt)


fs = np.array([fslot(a) for a in slots])
sel = (slots >= tfrom) & np.isfinite(fs)
xn = (slots - slots[sel].mean()) / 4e-6
A = np.column_stack([code, np.ones(len(code)), xn, xn ** 2])
c = np.linalg.lstsq(A[sel], fs[sel], rcond=None)[0]
kc, f0 = c[0], c[1]
carrier = A[:, 1:] @ c[1:]
df = fs - carrier                                                    # deviation, carrier + drift removed
res = df - kc * code
nb = len(bits)
s0 = lead                                                            # first slot of bit 0
symavg = np.array([df[s0 + SPS * i: s0 + SPS * (i + 1)].mean() for i in range(nb)])
bc = s0 + SPS * np.arange(nb) + SPS // 2
symc = 0.5 * (df[bc - 1] + df[bc])
dec = "".join("1" if v > 0 else "0" for v in symavg)
alt = np.abs(symc[:4]).mean()
run2 = np.abs(symc[[5, 7]]).mean()
drift_hz_per_us = c[2] / 4.0
print(f"{run}: carrier {f0 / 1e9:.5f} GHz (spectral peak {fc / 1e9:.4f}), drift {drift_hz_per_us / 1e3:+.0f} kHz/us at mid-packet")
print(f"  deviation per code {kc / 1e3:.3f} kHz (design 2.000, {(kc / STEP - 1) * 100:+.1f} %), residual {np.std(res[sel]) / 1e3:.0f} kHz rms per slot")
print(f"  symbol averages (kHz): {' '.join(f'{v / 1e3:+.0f}' for v in symavg)}")
print(f"  symbol centres  (kHz): {' '.join(f'{v / 1e3:+.0f}' for v in symc)}")
print(f"  0101 |df| {alt / 1e3:.0f} kHz; 2nd bit of the 00 / 11 runs {run2 / 1e3:.0f} kHz -> modulation index ~{2 * run2 / 1e6:.3f} "
      f"(BLE 0.45-0.55), df2/df1 ~{alt / run2:.2f} (BLE >= 0.8)")
print(f"  bits decoded (symbol averages): {dec} (sent {bits}) -> {'OK' if dec == bits else 'ERROR'}")
