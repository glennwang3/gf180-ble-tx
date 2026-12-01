#!/usr/bin/env python3
"""Metal area and via count of the vdd, vss and ANT nets (whole net, top-level wiring only = outside the macros), and the overlap of
every other layer of VDD / VSS with ANT (plate-capacitance area).     python3 pwrstat.py PLL_C5.gds"""
import json
import os
import sys
import klayout.db as db
import pwrmetal

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
LD = {"m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0), "v4": (41, 0), "m5": (81, 0)}
j = json.load(open(os.path.join(HERE, "lm5", "pins_c5.json")))
e = {n: (l, x, y) for n, l, x, y in j["p8_labels"]}
keep = pwrmetal.power_metal(src, "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"], "ANT": e["ANT"]})
nets = {n: {k: keep[2][n][v].merged() for k, v in LD.items()} for n in keep[2]}
ly = db.Layout(); ly.read(src); top = ly.cell("PLL_C5")
tl = {k: db.Region(top.shapes(ly.layer(*v))).merged() for k, v in LD.items()}
print(f"{src}")
for n in ("VDD", "VSS", "ANT"):
    for what, f in (("whole net", lambda k: nets[n][k]), ("top-level wiring", lambda k: nets[n][k] & tl[k])):
        print(f"  {n} {what:17s}: " + ", ".join((f"{k} {f(k).merged().area() / 1e6:.0f}" if k[0] == "m" else f"{k} {f(k).merged().count()}v") for k in LD))
if len(sys.argv) > 2:
    sys.exit()
print("overlap with ANT (um2), by facing layers:")
M = ["m1", "m2", "m3", "m4", "m5"]
for n in ("VDD", "VSS"):
    for k in M:
        for a in M:
            o = (nets[n][k] & nets["ANT"][a]).merged()
            if k == a or o.area() < 0.5e6:
                continue
            lo, hi = sorted((M.index(k), M.index(a)))
            between = db.Region()
            for m in M[lo + 1:hi]:                       # metal of any net in between hides this pair
                between += nets["VDD"][m] + nets["VSS"][m] + nets["ANT"][m]
            f = o - between
            if f.area() > 0.5e6:
                bb = f.bbox()
                print(f"  {n} {k} / ANT {a}: {f.area() / 1e6:7.1f} um2 facing directly; box ({bb.left / 1e3:.1f}, {bb.bottom / 1e3:.1f}) - ({bb.right / 1e3:.1f}, {bb.top / 1e3:.1f})")
