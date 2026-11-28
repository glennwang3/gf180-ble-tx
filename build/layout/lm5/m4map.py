#!/usr/bin/env python3
"""where are M4 / M3 / FuseTop in a cell: horizontal M4 tracks (y, x-span), FuseTop boxes, and the M4 area under fuse.
    python3 m4map.py <gds> <cell>"""
import sys
import klayout.db as db

ly = db.Layout(); ly.read(sys.argv[1])
c = ly.cell(sys.argv[2])
R = lambda l, d=0: db.Region(c.begin_shapes_rec(ly.layer(l, d))).merged()
m4, m3, ft, m5, mt = R(46), R(42), R(75), R(81), R(53)
print("cell bbox", c.dbbox())
print("FuseTop:")
for p in ft.each():
    b = p.bbox()
    print(f"  {b.left/1e3:8.2f} {b.bottom/1e3:8.2f} .. {b.right/1e3:8.2f} {b.top/1e3:8.2f}  ({b.width()/1e3:.2f} x {b.height()/1e3:.2f})")
print("M4 polygons (bbox) sorted by y:")
for p in sorted(m4.each(), key=lambda p: (p.bbox().bottom, p.bbox().left)):
    b = p.bbox()
    print(f"  {b.left/1e3:8.2f} {b.bottom/1e3:8.2f} .. {b.right/1e3:8.2f} {b.top/1e3:8.2f}  area {p.area()/1e6:7.2f}")
v = ft.sized(1060)
print(f"M4 under fuse+1.06: {(m4 & v).area()/1e6:.1f} um2 of M4 {m4.area()/1e6:.1f}; M3 under fuse {(m3 & ft).area()/1e6:.1f} of {m3.area()/1e6:.1f}")
