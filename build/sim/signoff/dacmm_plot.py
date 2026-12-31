#!/usr/bin/env python3
"""Chart of the DAC mismatch Monte Carlo: DAC gain change per die at each corner against the gain window that keeps the
modulation index (data run A and BLE pattern B) inside 0.45 .. 0.55.     python3 dacmm_plot.py OUT.png
env AD (result directory, default dacmm/ar6), TITLE (chart heading), ORDER (corners from top to bottom), SUB (text under the heading, | = new line),
TSIZE (size of the heading; it is then centred)"""
import json
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

AD = os.environ.get("AD", "/foss/designs/pll_compact/sim/signoff/dacmm/ar6")
ev = json.load(open(f"{AD}/eval.json"))
LAB = {"ff-40": "FF / -40 C", "ss50": "SS / 50 C", "tt27": "TT / 27 C", "tt50": "TT / 50 C"}
ORDER = os.environ.get("ORDER", "ff-40 ss50 tt27 tt50").split()
INK, INK2, GRID, BLUE, RED, BAND = "#191919", "#666666", "#e6e6e6", "#257de0", "#dc3c3d", "#e3f0fd"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2})
fig, ax = plt.subplots(figsize=(10, 4.6), dpi=150)
rng = np.random.default_rng(1)
for i, c in enumerate(ORDER):
    y0 = len(ORDER) - 1 - i
    nom, mc = ev[c][0], ev[c][1:]
    g = np.array([q["gain_pct"] for q in mc])
    sA = np.polyfit(g, np.array([q["index_A"] for q in mc]) / nom["index_A"] - 1, 1)[0] * 100
    sB = np.polyfit(g, np.array([q["index_B"] for q in mc]) / nom["index_B"] - 1, 1)[0] * 100
    lo = max(100 * (0.45 / nom["index_A"] - 1) / sA, 100 * (0.45 / nom["index_B"] - 1) / sB)
    hi = min(100 * (0.55 / nom["index_A"] - 1) / sA, 100 * (0.55 / nom["index_B"] - 1) / sB)
    ax.add_patch(plt.Rectangle((lo, y0 - 0.32), hi - lo, 0.64, color=BAND, lw=0, zorder=1))
    for x in (lo, hi):
        ax.plot([x, x], [y0 - 0.32, y0 + 0.32], color=BLUE, lw=1.2, zorder=2)
    ax.text(hi, y0 - 0.43, "index 0.55", color=INK2, fontsize=8, va="center", ha="center")
    if lo > -14:
        ax.text(lo, y0 - 0.43, "index 0.45", color=INK2, fontsize=8, va="center", ha="center")
    ok = np.array([bool(q["pass"]) for q in mc])
    jit = rng.uniform(-0.2, 0.2, len(g))
    ax.scatter(g[ok], y0 + jit[ok], s=22, color=BLUE, edgecolor="white", linewidth=0.8, zorder=3)
    ax.scatter(g[~ok], y0 + jit[~ok], s=46, color=RED, marker="X", edgecolor="white", linewidth=0.6, zorder=4)
    jf = sorted(j for q, j in zip(mc, jit) if not bool(q["pass"]))      # failing dies, labelled top to bottom
    for q, j in zip(mc, jit):
        if not bool(q["pass"]):
            v = max(q["index_A"], q["index_B"]) if q["gain_pct"] > 0 else min(q["index_A"], q["index_B"])
            dy = 0 if len(jf) == 1 else 7 - 14 * (len(jf) - 1 - jf.index(j)) / (len(jf) - 1)
            ax.annotate("die %d: index %.4f" % (q["seed"], v), (q["gain_pct"], y0 + j), xytext=(9, dy),
                        textcoords="offset points", ha="left", va="center", fontsize=8, color=INK)
    ax.text(14.6, y0, f"{ok.sum()} / {len(ok)} pass\nindex " + format(nom["index_A"], ".3f") + " nominal", fontsize=8.5, va="center",
            color=INK)
ax.axvline(0, color=INK2, lw=0.8, ls=(0, (2, 2)), zorder=1)
ax.set_yticks(range(len(ORDER)))
ax.set_yticklabels([LAB[c] for c in ORDER[::-1]])
ax.set_xlim(-14.5, 14.2)
ax.set_ylim(-0.6, len(ORDER) - 0.4)
ax.set_xlabel("DAC gain change from resistor + transistor mismatch (%)   (index changes by the same %)")
ax.grid(axis="x", color=GRID, lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.tick_params(axis="y", length=0)
TS = os.environ.get("TSIZE")
fig.suptitle(os.environ.get("TITLE", "Tracking DAC mismatch: every die decodes all bits; only the gain spread can push the "
                            "index out of 0.45 - 0.55"), x=0.48 if TS else 0.01, ha="center" if TS else "left", fontsize=float(TS or 11), fontweight="bold")
ax.set_title(os.environ.get("SUB", "Each dot is one simulated die (same die = same mismatch seed at every corner). Shaded = gain range where the index "
             "stays in limits.|Poly resistor matching assumed 6 %.um (pessimistic; yield scales with it). 0 bit errors in 4000 "
             "random bits on every die.").replace("|", "\n"), loc="center" if TS else "left", fontsize=8.5, color=INK2)
fig.subplots_adjust(left=0.1, right=0.86, top=0.84, bottom=0.13)
fig.savefig(sys.argv[1])
print("saved", sys.argv[1])
