#!/usr/bin/env python3
"""Do two PLL_C5 layouts differ anywhere except on vdd, vss and ANT?   signalxor.py OLD.gds OLD_pins.json NEW.gds NEW_pins.json
Metal / vias: everything that is not on the three nets (flat connectivity, pwrmetal.py) must be identical; every other drawing
layer (devices, implants, poly, contacts, capacitor plates, markers) must be identical as a whole."""
import json
import sys
import klayout.db as db
import pwrmetal

LD = {"m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0), "v4": (41, 0), "m5": (81, 0)}


def load(gds, pins):
    j = json.load(open(pins))
    e = {n: (l, x, y) for n, l, x, y in j["p8_labels"]}
    k = pwrmetal.power_metal(gds, "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"], "ANT": e["ANT"]})
    ly = db.Layout(); ly.read(gds)
    return ly, ly.cell("PLL_C5"), k[2], k


(la, ta, na, ka), (lb, tb, nb, kb) = load(*sys.argv[1:3]), load(*sys.argv[3:5])
bad = 0
for k, ld in LD.items():
    r = []
    for ly, t, n in ((la, ta, na), (lb, tb, nb)):
        a = db.Region(t.begin_shapes_rec(ly.layer(*ld))).merged()
        p = db.Region()
        for q in n.values():
            p += q[ld]
        r.append(a - p.merged())
    x = r[0] ^ r[1]
    bad += x.area() > 0
    print(f"{k}: other nets {r[0].area() / 1e6:.1f} / {r[1].area() / 1e6:.1f} um2, different {x.area() / 1e6:.3f} um2"
          + ("".join(f"\n     ({b.left / 1e3:.2f}, {b.bottom / 1e3:.2f}) - ({b.right / 1e3:.2f}, {b.top / 1e3:.2f})"
                     for b in sorted((q.bbox() for q in x.merged().each()), key=lambda b: b.bottom)[:12]) if x.area() else ""))
layers = {(i.layer, i.datatype) for ly in (la, lb) for i in ly.layer_infos()} - set(LD.values())
diff = []
for ld in sorted(layers):
    x = db.Region(ta.begin_shapes_rec(la.layer(*ld))) ^ db.Region(tb.begin_shapes_rec(lb.layer(*ld)))
    if x.area():
        diff.append((ld, round(x.area() / 1e6, 3)))
print(f"other layers compared: {len(layers)}, different: {diff or 'none'}")
print("SIGNALXOR:", "identical except vdd / vss / ANT" if not bad and not diff else "DIFFERENT")
