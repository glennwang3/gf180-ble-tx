#!/usr/bin/env python3
"""Where does the tracking-DAC layout differ from the pushed 791335c PLL_C5 (flat, every drawn layer)?
Prints the clusters of differing area (merged, grown by 3 um) with the layers involved, and flags any cluster outside
the expected zones (new cells, the data-wire channel, the new routes)."""
import sys
import klayout.db as db

A = "/foss/designs/pll_compact/layout/lm5/backup_main_791335c/PLL_C5.gds"
B = sys.argv[1] if len(sys.argv) > 1 else "/foss/designs/pll_compact/layout/trk/out/PLL_C5.gds"
EXPECT = {  # name: (x0, y0, x1, y1), PLL coordinates
    "TRKDAC + data-wire channel + DACR2 top": (-302.0, 100.0, -78.0, 151.0),
    "DACR2 RM rows": (-236.0, 95.0, -231.0, 101.0),
    "TRKSEN + VSEN / VSS links": (34.0, 4.0, 68.0, 70.0),
    "INF route": (-90.0, 66.0, 41.0, 120.0),
    "TRKDAC supplies": (-83.0, 85.0, -74.0, 143.0),
}
la = db.Layout(); la.read(A); ta = la.cell("PLL_C5"); ta.flatten(True)
lb = db.Layout(); lb.read(B); tb = lb.cell("PLL_C5"); tb.flatten(True)
layers = sorted({(la.get_info(i).layer, la.get_info(i).datatype) for i in la.layer_indexes()} |
                {(lb.get_info(i).layer, lb.get_info(i).datatype) for i in lb.layer_indexes()})
allx = db.Region()
per = {}
for l, d in layers:
    ia, ib = la.find_layer(l, d), lb.find_layer(l, d)
    ra = db.Region(ta.shapes(ia)) if ia is not None else db.Region()
    rb = db.Region(tb.shapes(ib)) if ib is not None else db.Region()
    if d == 10:                                   # labels are texts, not polygons
        continue
    x = (ra ^ rb).merged()
    if x.count():
        per[(l, d)] = x
        allx += x
zones = db.Region()
for e in EXPECT.values():
    zones.insert(db.Box(*[round(v * 1000) for v in e]))
rest = (allx - zones).merged()
for (l, d), r in sorted(per.items()):
    print(f"  layer {l}/{d}: {r.count()} differing polygons, area {r.area() / 1e6:.1f} um2")
for n, e in EXPECT.items():
    z = db.Region(db.Box(*[round(v * 1000) for v in e]))
    print(f"  zone {n}: {(allx & z).area() / 1e6:.1f} um2 differ")
for p_ in rest.each():
    b = p_.bbox()
    print(f"UNEXPECTED {b.left / 1e3:.2f} {b.bottom / 1e3:.2f} .. {b.right / 1e3:.2f} {b.top / 1e3:.2f}")
print("ALL DIFFERENCES IN THE EXPECTED ZONES" if rest.is_empty() else f"{rest.count()} UNEXPECTED DIFFERENCE POLYGON(S)")
