#!/usr/bin/env python3
"""Every difference between main ad94b28 and the submitted chip must lie in one of the intended areas (E03 um): the Calibre fixes and the
ties of the substrate-tap strips (2026-12-30), and the changes for the right capacitances (2026-12-31)."""
import sys
import klayout.db as db
a, b = db.Layout(), db.Layout(); a.read(sys.argv[1]); b.read(sys.argv[2])
ta, tb = a.cell("E03"), b.cell("E03"); assert ta.dbbox() == tb.dbbox()
u = lambda v: int(round(v * 1000))
AREAS = {"loop filter C2 row gap": (384, 306, 571, 313.5), "loop filter C1X row": (384, 393, 571, 424), "decap row gap": (605, 149.5, 793, 157),
         "regulator plates + tabs": (631, 231, 710, 362), "TRKDAC Miller cap tab": (515.5, 487.5, 520.5, 492), "TRKDAC Metal1 slot": (515, 490, 517.5, 517.5),
         "VCO CORE_CLK cap tab": (667, 389, 673.5, 392), "VCO doubler cap": (670, 372, 678.2, 380), "chain cap a": (645, 392.5, 654, 397), "chain cap b": (645, 423, 656.5, 432.5),
         "PA and its rings": (640.5, 430, 667, 471.8), "bias tap": (644, 450, 648, 452),
         "tap tie, TRKDAC": (574.4, 496.9, 575.0, 498.7), "tap tie, VCO left": (658.5, 392.9, 660.3, 393.5), "tap tie, VCO right": (669.5, 383.1, 670.8, 383.7),
         "tap ties, PLL_BIAS": (612.2, 510.1, 612.6, 510.6), "tap tie, PLL_BIAS lower right": (634.0, 486.7, 634.4, 487.2),
         "tap tie, PLL_BIAS upper right": (633.9, 499.9, 634.5, 502.6), "tap tie, DACR4": (447.7, 467.2, 458.4, 468.6),
         "tap tie, VTN4": (703.9, 372.9, 716.2, 374.4), "tap ties, RF chain": (637.2, 373.5, 637.8, 416.9), "tap tie, RF chain top": (637.2, 416.4, 641.3, 416.9),
         "RF driver": (663.5, 377.3, 669.5, 382.2), "RF chain stages 1 and 2, resistors, fill marker": (624.6, 373.4, 658.3, 465.0),
         "fill marker, VCO": (659.6, 364.5, 693.9, 398.1), "VTUNE resistors": (707.8, 377.0, 716.1, 391.8)}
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
