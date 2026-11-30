#!/usr/bin/env python3
"""Every shape and label that differs between two PLL_C5 layouts (all layers), with the net (ANT, VSS, VDD or another
one) of everything removed and added.   python3 onlynets.py OLD NEW [BOX]   BOX = x0,y0,x1,y1 (um, PLL frame): a new,
previously empty area (the decoupling capacitor): everything in it is listed separately, and OLD must be empty there"""
import json
import sys
import klayout.db as db
sys.path.insert(0, "/foss/designs/pll_compact/layout")
import pwrmetal
L5 = "/foss/designs/pll_compact/layout/lm5"
old, new = sys.argv[1:3]
BOX = db.Region(db.Box(*[round(float(v) * 1000) for v in sys.argv[3].split(",")])) if len(sys.argv) > 3 else db.Region()
e = {n: (l, x, y) for n, l, x, y in json.load(open(L5 + "/pins_c5.json"))["p8_labels"]}
keep = pwrmetal.power_metal(new, "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"], "ANT": e["ANT"]})
ko = pwrmetal.power_metal(old, "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"], "ANT": e["ANT"]})
a, b = ko[0], keep[0]
LN = {(34, 0): "m1", (35, 0): "v1", (36, 0): "m2", (38, 0): "v2", (42, 0): "m3", (40, 0): "v3", (46, 0): "m4", (41, 0): "v4", (81, 0): "m5"}
layers = {(i.layer, i.datatype) for ly in (a, b) for i in ly.layer_infos()}
ok, moved, inbox, boxlab = True, False, {}, set()
for ld in sorted(layers):
    ta, tb = a.cell("PLL_C5"), b.cell("PLL_C5")
    if ld[1] == 10:
        def txt(ly, t):
            out = []
            for s in t.begin_shapes_rec(ly.layer(*ld)):
                if s.shape().is_text():
                    q = s.shape().text.transformed(s.itrans())
                    if (BOX & db.Region(db.Box(q.x - 1, q.y - 1, q.x + 1, q.y + 1))).is_empty():
                        out.append((q.string, q.x, q.y))
                    else:
                        boxlab.add((ld, q.string))
            return sorted(out)
        x, y = txt(a, ta), txt(b, tb)
        if x != y:
            ok = False
            print(f"  labels {ld}: DIFFERENT ({len(x)} -> {len(y)})")
        continue
    ra, rb = (db.Region(t.begin_shapes_rec(ly.layer(*ld))).merged() for ly, t in ((a, ta), (b, tb)))
    rem, add = ra - rb, rb - ra
    if not BOX.is_empty() and ld != (0, 0):
        if not (ra & BOX).is_empty():
            ok = False
            print(f"  {LN.get(ld, ld)}: the new area was NOT empty before")
        inbox[ld] = (add & BOX).area() / 1e6
        add -= BOX
    if rem.is_empty() and add.is_empty():
        continue
    on = {n: (add & keep[2][n].get(ld, db.Region())) for n in keep[2]}
    stray = add.dup()
    for r in on.values():
        stray -= r
    gone = {n: (rem & ko[2][n].get(ld, db.Region())) for n in ko[2]}
    rstray = rem.dup()
    for r in gone.values():
        rstray -= r
    good = rstray.is_empty() and stray.is_empty() and ld in LN
    ok &= good
    moved |= not rem.is_empty()
    print(f"  {LN.get(ld, ld)}: removed " + (", ".join(f"{n} {r.area() / 1e6:.1f}" for n, r in gone.items() if not r.is_empty()) or "0") +
          f" um2, on other nets {rstray.area() / 1e6:.3f}; added " +
          ", ".join(f"{n} {r.area() / 1e6:.1f}" for n, r in on.items()) + f" um2, on other nets {stray.area() / 1e6:.3f} -> {'ok' if good else 'DIFFERENT'}"
          + ("" if good else f"   e.g. {[str(p.bbox()) for p in list((rstray + stray).each())[:4]]}"))
if boxlab:
    print("  labels inside the new area:", sorted(boxlab))
if inbox:
    print("  new area (empty before): " + ", ".join(f"{LN.get(k, k)} {v:.0f} um2" for k, v in sorted(inbox.items()) if v > 0))
print(("ONLY ANT / VSS / VDD METAL AND VIAS CHANGED" + ("" if moved else ", NOTHING REMOVED") if ok else "OTHER CHANGES"), f"({len(layers)} layers compared, incl. labels)")
