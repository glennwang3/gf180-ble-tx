"""Output frequency of a transient per code slot, from the rising crossings of the mean level.

slot_freq(t, v, slots, tc): the slope of cycle number against time over [slot + guard, slot + tc - guard], a least-squares
fit through every crossing in the slot; NaN for a slot the record does not cover.

It replaces the +-60 MHz FFT band-pass that fmdemod.py, p2p_rf.py and tx_plot.py used until 2026-12-26.  Those runs end
with the last slot, the FFT filter wraps around there, and the last slot was wrong by up to 130 kHz; the drift fit then
moved the modulation index by up to 0.011.  Crossings have no filter and no wrap-around.  What the FFT protected against, an
added or a lost cycle, is checked here: a period more than 25 % off the median stops the analysis.
"""
import numpy as np


def slot_freq(t, v, slots, tc, guard=5e-9):
    t, v = np.asarray(t), np.asarray(v)
    lo, hi = max(slots[0], t[0]), min(slots[-1] + tc, t[-1])
    s = (t >= lo) & (t <= hi)
    u = v - np.sum(0.5 * (v[s][1:] + v[s][:-1]) * np.diff(t[s])) / (t[s][-1] - t[s][0])     # time average, not sample average
    i = np.nonzero((u[:-1] < 0) & (u[1:] >= 0))[0]
    x = t[i] - u[i] * (t[i + 1] - t[i]) / (u[i + 1] - u[i])
    p = np.diff(x[(x >= lo) & (x <= hi)])
    if np.any(np.abs(p / np.median(p) - 1) > 0.25):
        raise SystemExit(f"slot_freq: periods {p.min() * 1e12:.0f} .. {p.max() * 1e12:.0f} ps, median {np.median(p) * 1e12:.0f} ps: "
                         "a cycle was added or lost, the frequency is not valid")
    f = np.full(len(slots), np.nan)
    for k, a in enumerate(slots):
        if a + tc - guard <= t[-1]:
            q = x[(x >= a + guard) & (x <= a + tc - guard)]
            f[k] = np.polyfit(q - a, np.arange(len(q)), 1)[0]
    return f
