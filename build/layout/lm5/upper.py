#!/usr/bin/env python3
"""list M4 / M5 / MT / V4 / V5 / FuseTop polygons of a cell with the extracted-label net that touches them
    python3 upper.py <gds> <cell>"""
import sys
import klayout.db as db

ly = db.Layout(); ly.read(sys.argv[1])
c = ly.cell(sys.argv[2])
L = {"M3": (42, 0), "V3": (40, 0), "M4": (46, 0), "V4": (41, 0), "M5": (81, 0), "V5": (82, 0), "MT": (53, 0), "FT": (75, 0)}
LBL = {"M3": (42, 10), "M4": (46, 10), "M5": (81, 10), "MT": (53, 10)}
for k in ("M5", "MT", "V5", "V4", "FT"):
    li = ly.find_layer(*L[k])
    if li is None:
        continue
    r = db.Region(c.begin_shapes_rec(li)).merged()
    print(f"--- {k}: {r.count()} polygons, {r.area() / 1e6:.2f} um2")
    if k in ("V4", "V5"):
        # group vias into clusters
        cl = r.sized(400).merged()
        for p in cl.each():
            b = p.bbox()
            n = (r & db.Region(p)).count()
            print(f"   cluster {n:3d} vias  {b.left/1e3+0.4:8.2f} {b.bottom/1e3+0.4:8.2f} .. {b.right/1e3-0.4:8.2f} {b.top/1e3-0.4:8.2f}")
        continue
    for p in sorted(r.each(), key=lambda p: (p.bbox().left, p.bbox().bottom)):
        b = p.bbox()
        txt = []
        if k in LBL:
            lt = ly.find_layer(*LBL[k])
            if lt is not None:
                for s in c.begin_shapes_rec(lt):
                    if s.shape().is_text():
                        t = s.shape().text.transformed(s.trans())
                        if p.inside(db.Point(t.x, t.y)) or db.Region(p).sized(5).interacting(db.Region(db.Box(t.x - 1, t.y - 1, t.x + 1, t.y + 1))).count():
                            txt.append(t.string)
        print(f"   {b.left/1e3:8.2f} {b.bottom/1e3:8.2f} .. {b.right/1e3:8.2f} {b.top/1e3:8.2f}  area {p.area()/1e6:7.2f}  pts {p.num_points()}  {txt}")
