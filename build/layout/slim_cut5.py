#!/usr/bin/env python3
"""Removes the router's vdd wires that the SLIM supply (route5.supply_slim5) makes unnecessary, before power_fix5.py:
  * the Metal4 wire that crossed ANT at y 76 (it fed the divider and glue_b, now fed from the east) with its ends
  * the old entry from the north: riser at x -60 and the wire at y 149 / x -75 down to the bias block's tap
Only VDD shapes of the top cell are cut (the net comes from the flat connectivity, pwrmetal.py).  Afterwards every VDD
landing of the router must still be on the VDD net and no VDD metal may cross ANT.      python3 slim_cut5.py IN.gds OUT.gds"""
import json
import os
import sys
import klayout.db as db
import pwrmetal
from power_fix5 import LD, rbox

HERE = os.path.dirname(os.path.abspath(__file__))
CUT = [("m4 v4", -37.7, 75.1, -22.8, 77.3), ("m5", -45.2, 69.0, -35.6, 77.3), ("m5", -24.95, 73.6, -13.96, 77.3),
       ("m5", -76.5, 109.72, -54.9, 199.0)]

src, dst = sys.argv[1:3]
j = json.load(open(os.path.join(HERE, "lm5", "pins_c5.json")))
e = {n: (l, x, y) for n, l, x, y in j["p8_labels"]}
keep = pwrmetal.power_metal(src, "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"], "ANT": e["ANT"]})
ly = db.Layout(); ly.read(src)
top = ly.cell("PLL_C5")
for layers, *b in CUT:
    for k in layers.split():
        sh = top.shapes(ly.layer(*LD[k]))
        cut = db.Region(rbox(*b)) & keep[2]["VDD"][LD[k]].merged()
        touched = [s for s in sh.each_touching(rbox(*b)) if (s.is_box() or s.is_polygon() or s.is_path()) and not (db.Region(s.polygon) & cut).is_empty()]
        old = db.Region()
        for s in touched:
            old.insert(s.polygon)
            sh.erase(s)
        sh.insert((old - cut).merged())
        print(f"cut {k} ({b[0]}, {b[1]}) - ({b[2]}, {b[3]}): {(old.merged() & cut).area() / 1e6:.2f} um2 of VDD removed from {len(touched)} shapes")
# the old entry's landing (blk "pin"): its label goes too
OLD = [t for t in j["land"] if t[0] == "VDD" and t[1] == "pin"]
assert len(OLD) == 1, OLD
ox, oy = OLD[0][2:4]
nlab = 0
for li in ly.layer_indexes():
    for t in [t for t in top.shapes(li).each() if t.is_text() and t.text.string == "VDD"]:
        if abs(t.text.x / 1e3 - ox) < 0.01 and abs(t.text.y / 1e3 - oy) < 0.01:
            top.shapes(li).erase(t)
            nlab += 1
print(f"VDD entry at ({ox}, {oy}) removed, with {nlab} label(s)")
ly.write(dst)
keep = pwrmetal.power_metal(dst, "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"], "ANT": e["ANT"]})
v = {k: keep[2]["VDD"][LD[k]].merged() for k in ("m1", "m2", "m3", "m4", "m5")}
lost = []
for net, blk, x, y in j["land"]:
    if net == "VDD" and blk != "pin":
        pt = db.Region(db.Box(round(x * 1000) - 20, round(y * 1000) - 20, round(x * 1000) + 20, round(y * 1000) + 20))
        if (v["m5"] & pt).is_empty() and (v["m4"] & pt).is_empty():
            lost.append((blk, x, y))
print("VDD landings no longer connected:", lost or "none")
assert not lost
ant = db.Region()
for k in ("m2", "m3", "m4", "m5"):
    ant += keep[2]["ANT"][LD[k]]
ant.merge()
x = [k for k in v if not (v[k] & ant).is_empty()]
print("VDD metal over or under ANT after the cut:", x or "none")
assert not x
j["land"] = [t for t in j["land"] if not (t[0] == "VDD" and t[1] == "pin")]
json.dump(j, open(os.path.join(HERE, "lm5", "pins_c5.json"), "w"), indent=1)
