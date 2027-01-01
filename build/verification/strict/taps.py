"""DF.13 / DF.14: distance from every n+ (outside the n-well) to the substrate taps and from every p+ in an n-well to its taps: nearest point and farthest point of each shape, per cell.   python3 taps.py FILE.gds [FILE.gds ..]"""
import collections, sys
import klayout.db as db
for f in sys.argv[1:]:
    ly = db.Layout(); ly.read(f); top = ly.cell("E03"); R = lambda l, d=0: db.Region(top.begin_shapes_rec(ly.layer(l, d))).merged()
    comp, nw, np_, pp, poly, dn = R(22), R(21), R(32), R(31), R(30), R(12); n = (comp & np_) - nw - dn; ptap = (comp & pp) - nw - dn; sd = n - poly; cells = []
    for i in top.each_inst(): cells.append((i.cell.name, db.Region(i.bbox())))
    far = {d: ptap.sized(int(d * 1000), 5) for d in (15, 20, 21, 22, 23, 24, 25, 26, 28, 30, 35)}
    whole = n.merged(); print(f, ": n+ areas outside the wells:", whole.count(), "| whole area (with gate) farther than 20 um at its NEAREST point:", (whole - whole.interacting(ptap.sized(20000, 5))).count(), " s/d pieces:", (sd - sd.interacting(ptap.sized(20000, 5))).count())
    H = collections.defaultdict(dict)
    for d in (20, 21, 22, 23, 24, 25, 26, 28, 30, 35):
        rest = (n - far[d]).merged()
        for name, b in cells:
            k = (rest & b).count()
            if k: H[name][d] = k
    for name in sorted(H): print(f"   {name:24s} pieces with a point farther than d um: " + ", ".join(f"{d}: {k}" for d, k in H[name].items()))
    p = (comp & pp) & nw; nt = (comp & np_) & nw; print("   p+ in n-wells farther than 20 um from a tap:", (p - nt.sized(20000, 5)).count())
