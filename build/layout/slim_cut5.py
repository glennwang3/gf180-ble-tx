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

# ANT's straight Metal5 strap (x -36.6 .. -30.6) needs the Metal5 of four signals out of the way: they change from Metal5 to the Metal4
# that crosses under ANT about 2 um further west.  (name, probes on the two sides, layer: boxes to remove, layer: boxes to add)
VIA4 = lambda x, y: (round(x - 0.13, 3), round(y - 0.13, 3), round(x + 0.13, 3), round(y + 0.13, 3))   # noqa: E731
MOVE = [
    ("A", ("m5", -45.0, 78.47), ("m4", -30.0, 81.47),
     {"m5": [(-38.70, 78.00, -36.90, 78.95)], "v4": [(-37.60, 78.25, -37.20, 78.70)], "m4": [(-37.75, 78.10, -37.05, 81.17)]},
     {"m4": [(-39.50, 78.17, -38.90, 81.77), (-39.50, 81.17, -37.50, 81.77)], "v4": [VIA4(-39.20, 78.47)]}),
    *[(n, ("m5", -45.0, y), ("m4", -30.0, y),
       {"m5": [(-37.30, y - 0.45, -35.40, y + 0.45)], "v4": [(-36.10, y - 0.20, -35.70, y + 0.20)]},
       {"m4": [(-38.10, y - 0.30, -36.10, y + 0.30)], "v4": [VIA4(-37.80, y)]}) for n, y in (("B", 79.97), ("C", 96.47), ("D", 142.97))],
]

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
def ids(l2n):
    out = {}
    for n, p1, p2, _, _ in MOVE:
        q = [l2n.probe_net(l2n.layer_by_name(l), db.DPoint(x, y)) for l, x, y in (p1, p2)]
        assert None not in q, (n, "nothing at a probe point")
        assert q[0].cluster_id == q[1].cluster_id, (n, "the two sides are not connected")
        out[n] = q[0].cluster_id
    assert len(set(out.values())) == len(out), ("signals shorted", out)
    return out


ids(keep[1])
for n, _, _, rem, add_ in MOVE:
    for k, boxes in rem.items():
        sh = top.shapes(ly.layer(*LD[k]))
        cut = db.Region()
        for b in boxes:
            cut.insert(rbox(*b))
        touched = [t for t in sh.each() if (t.is_box() or t.is_polygon() or t.is_path()) and not (db.Region(t.polygon) & cut).is_empty()]
        assert touched, (n, k, "nothing to remove")
        old = db.Region()
        for t in touched:
            old.insert(t.polygon)
            sh.erase(t)
        sh.insert((old.merged() - cut).merged())
    for k, boxes in add_.items():
        for b in boxes:
            top.shapes(ly.layer(*LD[k])).insert(rbox(*b))
    print(f"signal {n}: Metal5 / Metal4 change moved west")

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
print("moved signals, both sides connected and not shorted together:", sorted(ids(keep[1])))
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
