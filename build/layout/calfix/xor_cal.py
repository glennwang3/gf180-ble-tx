#!/usr/bin/env python3
"""Every difference between the pushed chip (main ad94b28) and the Calibre-fix chip must lie in one of the intended areas (E03 um)."""
import sys
import klayout.db as db
a, b = db.Layout(), db.Layout(); a.read(sys.argv[1]); b.read(sys.argv[2])
ta, tb = a.cell("E03"), b.cell("E03"); assert ta.dbbox() == tb.dbbox()
u = lambda v: int(round(v * 1000))
AREAS = {"loop filter C2 row gap": (384, 306, 571, 313.5), "loop filter C1X row": (384, 393, 571, 424), "decap row gap": (605, 149.5, 793, 157),
         "regulator plates + tabs": (631, 231, 710, 362), "TRKDAC Miller cap tab": (515.5, 487.5, 520.5, 492), "TRKDAC Metal1 slot": (515, 490, 517.5, 517.5),
         "VCO CORE_CLK cap tab": (667, 389, 673.5, 392), "VCO doubler cap": (670, 372, 678.2, 380), "chain cap a": (645, 392.5, 654, 397), "chain cap b": (645, 423, 656.5, 432.5),
         "PA and its rings": (640.5, 430, 667, 471.8), "bias tap": (644, 450, 648, 452)}
reg = {k: db.Region(db.Box(*[u(x) for x in v])) for k, v in AREAS.items()}
allr = db.Region(); [allr.__iadd__(r) for r in reg.values()]; allr.merge()
hits, bad = {}, 0
lays = {(i.layer, i.datatype) for i in a.layer_infos()} | {(i.layer, i.datatype) for i in b.layer_infos()}
for l, d in sorted(lays):
    ra = db.Region(ta.begin_shapes_rec(a.layer(l, d))); rb = db.Region(tb.begin_shapes_rec(b.layer(l, d)))
    x = (ra ^ rb).merged()
    if x.is_empty(): continue
    out = x - allr
    for k, r in reg.items():
        if not (x & r).is_empty(): hits.setdefault(k, []).append(f"{l}/{d}")
    if not out.is_empty():
        bad += out.count(); print("OUTSIDE", (l, d), out.count(), [str(p.bbox().to_dtype(0.001)) for p in out.each()][:8])
for k, v in hits.items(): print(f"{k}: layers {' '.join(v)}")
print("differences outside the intended areas:", bad)
