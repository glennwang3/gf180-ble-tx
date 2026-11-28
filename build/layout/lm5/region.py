#!/usr/bin/env python3
"""shapes of given layers inside a box, with their net (metal-only connectivity, labels = net names)
    python3 region.py <gds> <cell> x0 y0 x1 y1 layer[,layer...]"""
import sys
import klayout.db as db

gds, cell = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(float, sys.argv[3:7])
lays = sys.argv[7].split(",")
ly = db.Layout(); ly.read(gds)
c = ly.cell(cell)
c.flatten(True)
LD = {"m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0),
      "v4": (41, 0), "m5": (81, 0), "v5": (82, 0), "mt": (53, 0), "ft": (75, 0)}
LB = {"m1": (34, 10), "m2": (36, 10), "m3": (42, 10), "m4": (46, 10), "m5": (81, 10), "mt": (53, 10)}
l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, c, []))
R = {k: l2n.make_layer(ly.layer(*v), k) for k, v in LD.items()}
T = {k: l2n.make_text_layer(ly.layer(*v), k + "_lbl") for k, v in LB.items()}
chain = ["m1", "v1", "m2", "v2", "m3", "v3", "m4", "v4", "m5"]       # no v5: MIM top / bottom stay apart
for k in chain + ["mt"]:
    l2n.connect(R[k])
for a, b in zip(chain, chain[1:]):
    l2n.connect(R[a], R[b])
for k in LB:
    l2n.connect(R[k], T[k])
l2n.extract_netlist()
box = db.Region(db.Box(round(x0 * 1000), round(y0 * 1000), round(x1 * 1000), round(y1 * 1000)))
for k in lays:
    r = db.Region(c.begin_shapes_rec(ly.layer(*LD[k]))).merged()
    for p in r.interacting(box).each():
        b = p.bbox()
        q = p.bbox().center()
        # probe a point that is inside the polygon
        pt = None
        for e in p.each_point_hull():
            pt = e; break
        net = l2n.probe_net(R[k], db.Point(pt.x + 1, pt.y + 1)) or l2n.probe_net(R[k], q)
        nm = net.expanded_name() if net else "?"
        print(f"{k} {b.left/1e3:7.2f},{b.bottom/1e3:7.2f}..{b.right/1e3:7.2f},{b.top/1e3:7.2f}  pts {p.num_points():2d}  {nm}")
