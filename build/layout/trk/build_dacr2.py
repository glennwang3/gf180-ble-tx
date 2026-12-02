#!/usr/bin/env python3
"""DACR2: DACR (layout/dac/build_dac.py, 5LM) with attenuator stage 1's RM = 3.2 + 3.2 um in parallel (was 2 + 2 um),
the value of the tracking-DAC study (sim/signoff/trackdac.py, trackgfsk.py STRIPS = [3.2, 3.2]).  Everything else,
including every landing, is the same as DACR.  Writes layout/trk/out/DACR2.{gds,spice,json} and compares with DACR."""
import json
import os
import sys
import klayout.db as db
HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.dirname(HERE)
sys.path.insert(0, L)
sys.path.insert(0, os.path.join(L, "dac"))
import lm  # noqa: E402
import build_dac as BD  # noqa: E402
from geom import Canvas  # noqa: E402

RM = 3.2
OUT = os.path.join(HERE, "out")


def build_dacr2(ly):
    """build_dac.build_dacr with the two RM rows 3.2 um long (copied; the function has the rows inline)"""
    c = ly.create_cell("DACR2")
    cv = Canvas(ly, c)
    U, U2 = 20.0, 19.0
    A = [(U, "DT", "XT"), (U2, "N0", "XT"),
         (U2, "N0", "X0"), (U, "D0", "X0"), (U, "N0", "N1"),
         (U2, "X1", "N1"), (U, "X1", "D1"), (U, "N2", "N1"),
         (U2, "N2", "X2"), (U, "D2", "X2"), (U, "N2", "N3"),
         (U2, "X3", "N3"), (U, "X3", "D3"), (U, "N4", "N3")]
    B = [(U2, "N4", "X4"), (U, "D4", "X4"), (U, "N4", "N5"),
         (U2, "X5", "N5"), (U, "X5", "D5"), (U, "N6", "N5"),
         (U2, "N6", "X6"), (U, "D6", "X6"), (U, "N6", "N7"),
         (U2, "X7", "N7"), (U, "X7", "D7"),
         (19.0, "RA", "N7"), (19.0, "RA", "M"),
         (RM, "VSS", "M"), (RM, "VSS", "M")]
    gaps = set()
    ext = ["DT"] + [f"D{i}" for i in range(8)]
    a = BD.RArray(cv, A, 8.4, 0.0, "RDA", gaps, wide=ext + ["VSS"])
    a.connect(keep=ext + ["N4"])
    xb0 = a.x0 + a.lmax + 1.4 + a.off["E"] + 3.0 + 2.4 + 12.0
    b = BD.RArray(cv, B, xb0, 0.0, "RDB", gaps, wide=ext + ["M", "VSS"])
    b.connect(keep=ext + ["N4", "M", "VSS"])
    r = next(r for r in range(len(A) - 1) if round(a.gap_y(r), 3) not in gaps)
    yg = a.gap_y(r)
    gaps.add(round(yg, 3))
    xa, xb = a.spine[("N4", "W")], b.spine[("N4", "W")]
    cv.hline("m4", xa, xb, yg, w=0.28)
    for xs in (xa, xb):
        cv.pad("m3", xs, yg); cv.pad("v3", xs, yg, 0.26); cv.pad("m4", xs, yg)
    a.extend("N4", "W", yg); b.extend("N4", "W", yg)
    a.tie_body(); b.tie_body()
    land = {}
    ytop = max(a.ytop, b.ytop) + 1.4
    side = {n: s for (n, s) in list(a.spine) + list(b.spine)}
    BD.land_all(a, [n for n in ext if (n, "W") in a.spine or (n, "E") in a.spine], side, ytop, cv, land, rows=1)
    la = {}
    BD.land_all(a, ["VSS"], side, ytop, cv, la, rows=1)
    land["VSS_A"] = la["VSS"]
    BD.land_all(b, [n for n in ext + ["M", "VSS"] if (n, "W") in b.spine or (n, "E") in b.spine], side, ytop, cv, land,
                rows=1)
    a.draw_spines(); b.draw_spines()
    return c, a.spice + b.spice, land


def main():
    ly = db.Layout(); ly.dbu = 0.001
    c, sp, land = build_dacr2(ly)
    c.flatten(True)
    for li in ly.layer_indexes():
        for s in list(c.shapes(li).each()):
            if s.is_text():
                c.shapes(li).erase(s)
    cv = Canvas(ly, c)
    for net, (x, y) in land.items():
        cv.label("m5t", "VSS" if net == "VSS_A" else net, x, y)
    ly.cleanup()
    for cc in list(ly.each_cell()):
        if cc.name != "DACR2":
            ly.delete_cell(cc.cell_index())
    ly.write(os.path.join(OUT, "DACR2.gds"))
    open(os.path.join(OUT, "DACR2.spice"), "w", newline="\n").write(
        "* DACR2 (layout/trk/build_dacr2.py): DACR with RM 3.2 + 3.2 um\n.subckt DACR2 DT D0 D1 D2 D3 D4 D5 D6 D7 M VSS\n"
        + "\n".join(sp) + "\n.ends DACR2\n")
    b = c.dbbox()
    old = json.load(open(os.path.join(lm.OUT, "dac", "dac_cells.json")))["DACR"]
    same = {k: tuple(v) for k, v in old["land"].items()} == {k: tuple(v) for k, v in land.items()}
    json.dump({"land": land, "bbox": [b.left, b.bottom, b.right, b.top]}, open(os.path.join(OUT, "DACR2.json"), "w"), indent=1)
    print(f"DACR2 bbox {b}; landings identical to DACR: {same}; DACR bbox {old['bbox']}")
    # geometric difference against DACR (5LM build): only the two RM rows may differ
    l0 = db.Layout(); l0.read(os.path.join(lm.OUT, "dac", "dacr.gds"))
    c0 = l0.cell("DACR")
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        if info.datatype == 10:
            continue
        j = l0.find_layer(info.layer, info.datatype)
        r0 = db.Region(c0.begin_shapes_rec(j)) if j is not None else db.Region()
        r1 = db.Region(c.begin_shapes_rec(li))
        x = (r0 ^ r1).merged()
        if x.count():
            bb = x.bbox()
            print(f"  layer {info.layer}/{info.datatype}: differs in {bb.left / 1e3:.2f},{bb.bottom / 1e3:.2f} .. {bb.right / 1e3:.2f},{bb.top / 1e3:.2f}")


if __name__ == "__main__":
    main()
