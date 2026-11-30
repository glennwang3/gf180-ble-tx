# every shape added to / removed from the routed layout: nothing removed, and everything added is on the VDD net
import sys, json
import klayout.db as db
sys.path.insert(0, "/foss/designs/pll_compact/layout")
import pwrmetal
L5 = "/foss/designs/pll_compact/layout/lm5"
old, new = sys.argv[1:3]
e = {n: (l, x, y) for n, l, x, y in json.load(open(L5 + "/pins_c5.json"))["p8_labels"]}
keep = pwrmetal.power_metal(new, "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"]})
a = db.Layout(); a.read(old); b = keep[0]
LN = {(34, 0): "m1", (35, 0): "v1", (36, 0): "m2", (38, 0): "v2", (42, 0): "m3", (40, 0): "v3", (46, 0): "m4", (41, 0): "v4", (81, 0): "m5"}
layers = {(i.layer, i.datatype) for ly in (a, b) for i in ly.layer_infos() if i.datatype != 10}
ok = True
for ld in sorted(layers):
    ra = db.Region(a.cell("PLL_C5").begin_shapes_rec(a.layer(*ld))).merged()
    rb = db.Region(b.cell("PLL_C5").begin_shapes_rec(b.layer(*ld))).merged()
    rem, add = ra - rb, rb - ra
    if rem.is_empty() and add.is_empty():
        continue
    stray = add - keep[2]["VDD"].get(ld, db.Region())
    good = rem.is_empty() and stray.is_empty() and ld in LN
    ok &= good
    print(f"  {LN.get(ld, ld)}: removed {rem.area() / 1e6:.3f} um2, added {add.area() / 1e6:.1f} um2 ({add.count()} shapes), "
          f"of which NOT on vdd {stray.area() / 1e6:.3f} um2 -> {'ok' if good else 'PROBLEM'}")
print("ONLY VDD METAL ADDED" if ok else "UNEXPECTED CHANGE", f"({len(layers)} layers compared)")
