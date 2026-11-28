#!/usr/bin/env python3
"""5LM conversion inventory: per placed block (PLL_C3 placement), flattened areas of the BEOL layers above Metal3,
FuseTop (MIM top plate) and which metal sits under each FuseTop shape (MIM-A = M2/M3, MIM-B 5LM = M4, 6LM = M5).
    python3 inventory.py [gds cell ...]   (no args: the build_top PLACE blocks)"""
import os
import sys
import klayout.db as db

sys.path.insert(0, "/foss/designs/pll_compact/layout")
os.environ.setdefault("FLOOR", "c2"); os.environ.setdefault("PFD_VARIANT", "ts"); os.environ.setdefault("LF_VARIANT", "c10")
L = {"M3": (42, 0), "V3": (40, 0), "M4": (46, 0), "V4": (41, 0), "M5": (81, 0), "V5": (82, 0), "MT": (53, 0),
     "FT": (75, 0), "M2": (36, 0), "M1": (34, 0)}


def stats(gds, cname):
    ly = db.Layout(); ly.read(gds)
    c = next(c for c in ly.each_cell() if c.name == cname)
    reg = {}
    for k, (l, d) in L.items():
        li = ly.find_layer(l, d)
        r = db.Region(c.begin_shapes_rec(li)) if li is not None else db.Region()
        r.merge()
        reg[k] = r
    a = {k: reg[k].area() / 1e6 for k in reg}
    nv = {k: reg[k].count() for k in ("V4", "V5")}
    ft = reg["FT"]
    under = {m: (ft & reg[m]).area() / 1e6 for m in ("M2", "M3", "M4", "M5")}
    # MIM top-plate contact: which via lands on FuseTop
    vin = {v: (reg[v] & ft).area() / 1e6 for v in ("V3", "V4", "V5")}
    bb = c.dbbox()
    return a, nv, under, vin, bb


if __name__ == "__main__":
    if len(sys.argv) > 1:
        items = [(sys.argv[i], sys.argv[i + 1]) for i in range(1, len(sys.argv), 2)]
        items = [(os.path.basename(g), (g, c)) for g, c in items]
    else:
        import build_top as BT
        items = [(k, (v[0], v[1])) for k, v in BT.PLACE.items()]
    print(f"{'block':10s} {'cell':28s} {'M4':>8s} {'M5':>8s} {'MT':>8s} {'nV4':>6s} {'nV5':>6s} {'FuseTop':>8s}  under(M2/M3/M4/M5)    topvia(V3/V4/V5)")
    for k, (g, c) in items:
        a, nv, under, vin, bb = stats(g, c)
        print(f"{k:10s} {c:28s} {a['M4']:8.0f} {a['M5']:8.0f} {a['MT']:8.0f} {nv['V4']:6d} {nv['V5']:6d} {a['FT']:8.0f}  "
              f"{under['M2']:.0f}/{under['M3']:.0f}/{under['M4']:.0f}/{under['M5']:.0f}    {vin['V3']:.1f}/{vin['V4']:.1f}/{vin['V5']:.1f}"
              f"   bbox {bb.width():.1f}x{bb.height():.1f}")
