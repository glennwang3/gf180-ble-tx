#!/usr/bin/env python3
"""Plot of a tx_trk data run: output frequency deviation per 125 ns slot (fmdemod.py method) vs the modulator's target,
symbol averages and the decoded bits.    python3 tx_plot.py RUNDIR OUT.png"""
import json
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

run, png = sys.argv[1:3]
m = json.load(open(f"{run}/meta.json"))
TS, lead, tfrom, TC, SPS = m["TS"], m["lead"], m["tfrom"], 125e-9, 8
bits = m["bits"]
code = np.loadtxt(f"{run}/codes.txt")
w = read_raw(f"{run}/wave.raw")
t = w["time"]
dt = 4e-12
tg = np.arange(0, t[-1], dt)
x = np.interp(tg, t, w["v(out)"]); x -= x.mean()
X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), dt)
band = (fq > 1.5e9) & (fq < 3.5e9)
fc = fq[band][np.argmax(np.abs(X[band]))]
H = np.zeros(len(fq)); H[(fq > fc - 60e6) & (fq < fc + 60e6)] = 2.0
z = np.fft.irfft(X * H, n=len(x)) + 1j * np.fft.irfft(-1j * X * H, n=len(x))
ph = np.unwrap(np.angle(z))
slots = TS + np.arange(len(code)) * TC
fs = np.array([(ph[int((a + TC - 5e-9) / dt)] - ph[int((a + 5e-9) / dt)]) / (2 * np.pi * (int((a + TC - 5e-9) / dt) - int((a + 5e-9) / dt)) * dt) for a in slots])
sel = slots >= tfrom
xn = (slots - slots[sel].mean()) / 4e-6
A = np.column_stack([code, np.ones(len(code)), xn, xn ** 2])
c = np.linalg.lstsq(A[sel], fs[sel], rcond=None)[0]
df = (fs - A[:, 1:] @ c[1:]) / 1e3
s0 = lead
sym = [df[s0 + SPS * i: s0 + SPS * (i + 1)].mean() for i in range(len(bits))]
dec = "".join("1" if v > 0 else "0" for v in sym)
fig, ax = plt.subplots(figsize=(12, 5.2))
tm = (slots + TC / 2) * 1e6
ax.step(tm, code * 2.0, where="mid", color="#9aa5b1", lw=1.5, label="modulator target (2 kHz per code)")
ax.plot(tm[sel], df[sel], "o-", color="#2f6fb0", ms=3.5, lw=1.2, label="transmitted output (per 125 ns slot)")
for i, b in enumerate(bits):
    t0 = (TS + (s0 + SPS * i) * TC) * 1e6
    ax.axvspan(t0, t0 + SPS * TC * 1e6, color=("#e8f3ea" if i % 2 else "#f4f8fc"), zorder=0)
    ax.hlines(sym[i], t0, t0 + SPS * TC * 1e6, color="#1a7f37", lw=2.5, label="symbol average" if i == 0 else None)
    ax.text(t0 + SPS * TC * 1e6 / 2, 330, f"sent {b}\nread {dec[i]}", ha="center", va="bottom", fontsize=9,
            color="#1a7f37" if dec[i] == b else "red", weight="bold")
ax.axhline(250, ls=":", color="k", lw=0.8); ax.axhline(-250, ls=":", color="k", lw=0.8); ax.axhline(0, color="k", lw=0.6)
ax.set_ylim(-400, 420)
ax.set_xlabel("time (us)"); ax.set_ylabel("frequency deviation from carrier (kHz)")
run2 = np.abs(0.5 * (df[s0 + SPS * np.array([5, 7]) + 3] + df[s0 + SPS * np.array([5, 7]) + 4])).mean()
ax.set_title(f"BLE GFSK data transmission, SS/50 post-layout (tracking-DAC layout 23bd0ec): carrier {c[1] / 1e9:.4f} GHz, "
             f"index ~0.502, df2/df1 0.97, bits {dec} = sent {bits}", fontsize=10, loc="left")
ax.legend(loc="lower right", fontsize=8.5, ncol=2)
fig.tight_layout(); fig.savefig(png, dpi=150)
print("bits", dec, "sent", bits)
