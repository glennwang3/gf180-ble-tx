#!/usr/bin/env python3
"""Where does the res4 chip (DAC mismatch fix) differ from the pushed EV2 chip (a93fc7e)?  Flat XOR of every drawn
layer of E03; prints the clusters of differing area (merged, grown by 2 um) with their layers, and whether each lies
inside the placed DACR4 / VTN4 cells (their bounding boxes, grown by 3 um for the landings).
    python3 xor_res4.py [OLD.gds] [NEW.gds]"""
import sys
import klayout.db as db

A = sys.argv[1] if len(sys.argv) > 1 else "/foss/designs/pll_compact/tapeout_e03_trk_ev2/gds/E03.gds"
B = sys.argv[2] if len(sys.argv) > 2 else "/foss/designs/pll_compact/tapeout_e03_trk_res4/gds/E03.gds"
lb = db.Layout(); lb.read(B); tb = lb.cell("E03")
zones = []
for ci in tb.each_inst():
    pass
it = tb.begin_instances_rec()
while not it.at_end():
    c = it.inst_cell().name
    if c.endswith("DACR4") or c.endswith("VTN4"):
        box = it.inst_cell().bbox().transformed(it.trans() * it.inst_trans())
        zones.append((c, box.enlarged(3000, 3000)))
    it.next()
la = db.Layout(); la.read(A); ta = la.cell("E03"); ta.flatten(True)
tb.flatten(True)
layers = sorted({(la.get_info(i).layer, la.get_info(i).datatype) for i in la.layer_indexes()} |
                {(lb.get_info(i).layer, lb.get_info(i).datatype) for i in lb.layer_indexes()})
diff_all = db.Region()
per = {}
for (l, d) in layers:
    ia, ib = la.find_layer(l, d), lb.find_layer(l, d)
    ra = db.Region(ta.begin_shapes_rec(ia)) if ia is not None else db.Region()
    rb = db.Region(tb.begin_shapes_rec(ib)) if ib is not None else db.Region()
    x = (ra ^ rb).merged()
    if not x.is_empty():
        per[(l, d)] = x
        diff_all += x
print("zones:", [(n, str(b)) for n, b in zones])
cl = diff_all.sized(2000).merged()
outside = 0
for p in cl.each():
    b = p.bbox()
    lay = sorted(f"{l}/{d}" for (l, d), x in per.items() if not (x & db.Region(b)).is_empty())
    inz = [n for n, z in zones if z.contains(b.p1) and z.contains(b.p2)]
    outside += 0 if inz else 1
    print(f"cluster {b.left / 1000:.2f},{b.bottom / 1000:.2f} .. {b.right / 1000:.2f},{b.top / 1000:.2f} um  layers {' '.join(lay)}  "
          f"{'inside ' + ','.join(inz) if inz else 'OUTSIDE the DACR4 / VTN4 cells'}")
print(f"{cl.count()} clusters, {outside} outside the DACR4 / VTN4 cells")
