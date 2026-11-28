#!/usr/bin/env python3
"""flood-fill the route5 grid from a landing node of a net: reachable extent per layer, and a PNG of the free map
    python3 gridprobe.py NET x y [radius_um]"""
import os
import sys
from collections import deque
sys.path.insert(0, "/foss/designs/pll_compact/layout")
import numpy as np
import klayout.db as db
import route5 as R5
from route_top import Draw, Grid, RL, RH, LAY, U

net, px, py = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
rad = float(sys.argv[4]) if len(sys.argv) > 4 else 40.0
ly, top, cells = R5.BT.assemble()
d = Draw(ly, top)
R5.hand_routes5(d)
R5.pins8_routes5(d)
land = R5.escapes5(ly, top, d, quiet=True)
bb = top.dbbox()
g = Grid(bb.left - 10.0, bb.bottom - 10.0, bb.right + 10.0, bb.top + 10.0)
for l in (RL, RH):
    for p in db.Region(top.begin_shapes_rec(ly.layer(*LAY[l]))).each():
        parts = [p.bbox()] if p.is_box() else [t.bbox() for t in p.decompose_trapezoids(1)]
        for b in parts:
            g.add(l, (b.left / U, b.bottom / U, b.right / U, b.top / U))
fuse = db.Region(top.begin_shapes_rec(ly.layer(75, 0))).merged()
for p in fuse.each():
    b = p.bbox()
    bx = (b.left / U, b.bottom / U, b.right / U, b.top / U)
    g.add(RL, (bx[0] - 2.3, bx[1] - 2.3, bx[2] + 2.3, bx[3] + 2.3))
for l, box, nn in d.shapes:
    if nn == net and l in (RL, RH):
        g.own_add(l, box, nn)
fr = [g.free(net, RL, 0), g.free(net, RH, 0)]
i0, j0 = g.ij(px, py)
print("start node", (i0, j0), g.xy(i0, j0), "free M4", fr[0][i0, j0], "free M5", fr[1][i0, j0])
seen = set()
q = deque()
for k in (0, 1):
    seen.add((i0, j0, k)); q.append((i0, j0, k))
r = int(rad / g.P)
while q:
    i, j, k = q.popleft()
    for m in ((i + 1, j, k), (i - 1, j, k), (i, j + 1, k), (i, j - 1, k), (i, j, 1 - k)):
        mi, mj, mk = m
        if abs(mi - i0) > r or abs(mj - j0) > r or m in seen:
            continue
        if not fr[mk][mi, mj]:
            continue
        if mk != k and not (fr[0][i, j] and fr[1][i, j] and not g.via_blk[i, j]):
            continue
        seen.add(m); q.append(m)
for k in (0, 1):
    pts = [(i, j) for i, j, kk in seen if kk == k]
    if pts:
        xs = [g.xy(i, j)[0] for i, j in pts]; ys = [g.xy(i, j)[1] for i, j in pts]
        print(f"layer {k}: {len(pts)} nodes  x {min(xs):.1f}..{max(xs):.1f}  y {min(ys):.1f}..{max(ys):.1f}")
# picture: free map around the start (white free both, light: one layer, dark: blocked), reached in red
try:
    from PIL import Image
    W = 2 * r + 1
    img = Image.new("RGB", (W, W))
    for a in range(W):
        for b in range(W):
            i, j = i0 - r + a, j0 - r + b
            if not (0 <= i < g.nx and 0 <= j < g.ny):
                continue
            f0, f1 = fr[0][i, j], fr[1][i, j]
            c = (255, 255, 255) if (f0 and f1) else ((170, 200, 255) if f0 else ((255, 230, 150) if f1 else (60, 60, 60)))
            if (i, j, 0) in seen or (i, j, 1) in seen:
                c = (255, 0, 0)
            img.putpixel((a, W - 1 - b), c)
    img = img.resize((W * 4, W * 4), Image.NEAREST)
    img.save(f"/foss/designs/pll_compact/layout/lm5/probe_{net}.png")
    print("png written")
except Exception as e:
    print("no png", e)
if len(sys.argv) > 6:
    tx, ty = float(sys.argv[5]), float(sys.argv[6])
    ti, tj = g.ij(tx, ty)
    for ks in (1, 0):
        for kt in (1, 0):
            pth = g.route(net, [(i0, j0, ks)], [(ti, tj, kt)], 0, (0, 0, g.nx - 1, g.ny - 1))
            print("route src layer", ks, "-> tgt layer", kt, ":", None if pth is None else len(pth))
    # what blocks M5 at the start node: shapes within 1.2 um
    pt = db.Box(round((px - 1.2) * U), round((py - 1.2) * U), round((px + 1.2) * U), round((py + 1.2) * U))
    for l in (RL, RH):
        for p in db.Region(top.begin_shapes_rec_touching(ly.layer(*LAY[l]), pt)).merged().each():
            b = p.bbox()
            print("  near", l, round(b.left / U, 2), round(b.bottom / U, 2), round(b.right / U, 2), round(b.top / U, 2))
    for l, box, nn in d.shapes:
        if l in (RL, RH) and box[0] < px + 1.5 and box[2] > px - 1.5 and box[1] < py + 1.5 and box[3] > py - 1.5:
            print("  own-list", l, nn, [round(v, 2) for v in box])
