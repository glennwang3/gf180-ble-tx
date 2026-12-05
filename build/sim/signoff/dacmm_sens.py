#!/usr/bin/env python3
"""Which resistors set the gain spread of the DAC mismatch samples: least-squares fit of the gain change (%) on the
resistor errors of each sample (dacmm.py stores them in netlist order), share of the variance = (coef x sigma)^2.
    python3 dacmm_sens.py CORNER [AR_DIR]"""
import glob
import json
import os
import re
import sys
import numpy as np

S = "/foss/designs/pll_compact/sim/signoff"
c = sys.argv[1]
AD = sys.argv[2] if len(sys.argv) > 2 else f"{S}/dacmm/ar6"
base = open(os.environ.get("TRKPEX_DIR", f"{S}/trkpex") + f"/{c}/dac_part_s.spice").read()
RES = re.compile(r"^(X\S+) (\S+) (\S+) \S+ ppolyf_u_1k r_width=(\S+) r_length=(\S+)", re.M)
res = [(m.group(1), m.group(2), m.group(3), float(m.group(4)[:-1]), float(m.group(5)[:-1])) for m in RES.finditer(base)]
ev = {q["seed"]: q for q in json.load(open(f"{AD}/eval.json"))[c]}
X, y, h = [], [], []
for f in glob.glob(f"{AD}/{c}/s*.npz"):
    sd = os.path.basename(f)[1:-4]
    if not sd.isdigit() or int(sd) == 0 or int(sd) not in ev:
        continue
    X.append(np.load(f)["dres"])
    y.append(ev[int(sd)]["gain_pct"])
    h.append(ev[int(sd)]["index_A"])
X, y = np.array(X), np.array(y)
assert X.shape[1] == len(res), (X.shape, len(res))
print(f"{c}: {len(y)} samples, {len(res)} resistors, gain sd {y.std(ddof=1):.3f} %")


def group(n1, n2, l):
    s = f"{n1} {n2}"
    if "DAC_M" in s and abs(l - 3.2) < 0.01:
        return "RM (DAC_M to VSS, 2 x 1 x 3.2 um)"
    if "VTUNE" in s or abs(l - 11.23) < 0.01 or abs(l - 6.65) < 0.01:
        return "VTN (DAC_M -> VTUNE network)"
    if l in (19.0, 20.0):
        return "R-2R ladder + RA (1 x 19 / 20 um)"
    return "other (buffer bias, Miller zero, input filter)"


A = np.column_stack([X, np.ones(len(y))])
coef = np.linalg.lstsq(A, y, rcond=None)[0]
fit = A @ coef
print(f"fit explains {100 * (1 - np.var(y - fit) / np.var(y)):.1f} % of the variance (the rest: MOS mismatch, non-linearity)")
sig = X.std(axis=0, ddof=1)
share = (coef[:-1] * sig) ** 2
tot = share.sum()
g = {}
for (name, n1, n2, w, l), s in zip(res, share):
    g.setdefault(group(n1, n2, l), 0.0)
    g[group(n1, n2, l)] += s
for k, v in sorted(g.items(), key=lambda kv: -kv[1]):
    print(f"  {k:48s} {100 * v / tot:5.1f} % of the resistor part (sd {np.sqrt(v):.2f} %)")
print("largest single resistors:")
for i in np.argsort(-share)[:6]:
    name, n1, n2, w, l = res[i]
    print(f"  {name:6s} {n1:22s} {n2:22s} {w:g} x {l:g} um   {coef[i] / 100:+7.3f} % gain per % error   {100 * share[i] / tot:5.1f} %")
