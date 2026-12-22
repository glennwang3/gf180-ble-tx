#!/usr/bin/env python3
"""The five rules that only the organizers' Calibre deck reported on E03 (main ad94b28, GDS md5 8cf84dbb), as KLayout checks:

  MIMTM.10   a MIM bottom plate (Metal4 under FuseTop) must go up through Via4 first: on the connectivity below Via4 its net may hold
             no Via3.  ad94b28: 1087 here, 1086 in Calibre (a check of "Via3 on the plate itself" gives 910)
  MSLOT.1_M1 no Metal1 that holds a 30 x 30 um square (Metal1 slot layer 34/3 and drawn openings count as openings).  ad94b28: 1 / 1
  IO.1a1     n+ in the substrate wired straight to a signal pad needs a closed p+ ring.  ad94b28: 1 / 1 (the PA on ANT)
  IO.1a2     ... and a closed n-well ring within 15 um.  ad94b28: 1 here (the PA), 5 in Calibre.  Not reproduced: the other 4 could be the
             ESD diodes inside the asig_5p0 cell of ANT, or one result for each side of the PA (docs/calibre_drc.md)
  IO.1b      every PMOS within 15 um of such n+ needs an n-well tap within 2 um.  ad94b28: 15 in the block (Calibre 24, its way of
             counting was not found); so here the target is the strict one: no PMOS of the block within 15 um at all

The IO rules need the pads: give the assembly of the block and its pad cells, build/layout/lm5/ev2fit.gds, written by ev2fit.py.
"Wired straight" = metal only: resistor bodies (110/5) and MIM capacitors are open.  Supply pads are left out.

    python3 calibre_checks.py E03.gds [EV2FIT.gds]          exit code 0 = nothing found in the block
"""
import sys
import klayout.db as db

UM = 1000


def load(path, cell=None):
    ly = db.Layout()
    ly.read(path)
    assert abs(ly.dbu - 0.001) < 1e-9
    top = ly.cell(cell) if cell else ly.top_cell()

    def region(layer, dt=0):
        i = ly.find_layer(layer, dt)
        return db.Region(top.begin_shapes_rec(i)).merged() if i is not None else db.Region()
    return ly, top, region


def layers(R):
    comp, poly, ft = R(22), R(30), R(75)
    sd = comp - poly
    return {"ndiff": sd & R(32), "pdiff": sd & R(31), "poly": poly - R(110, 5), "co": R(33), "m1": R(34), "v1": R(35), "m2": R(36),
            "v2": R(38), "m3": R(42), "v3": R(40), "m4": R(46), "v4": R(41) - ft, "m5": R(81)}


STACK = ("co", "m1", "v1", "m2", "v2", "m3", "v3", "m4", "v4", "m5")


def extract(ly, top, L, upto):
    l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, top, []))
    use = [n for n in ("ndiff", "pdiff", "poly") + STACK[:STACK.index(upto) + 1]]
    for n in use:
        l2n.register(L[n], n)
    for n in use:
        l2n.connect(L[n])
    for n in ("ndiff", "pdiff", "poly"):
        l2n.connect(L[n], L["co"])
    for a, b in zip(STACK, STACK[1:]):
        if b in use:
            l2n.connect(L[a], L[b])
    l2n.extract_netlist()
    return l2n


def block(path):
    ly, top, R = load(path)
    L = layers(R)
    plates = L["m4"].interacting(R(75))
    on = L["v3"].interacting(plates).count()
    l2n = extract(ly, top, L, "m4")
    seen, n = set(), 0
    for p in plates.each():
        for t in db.Region(p).decompose_trapezoids_to_region().each():
            net = l2n.probe_net(L["m4"], t.bbox().center())
            if net is not None:
                if net.cluster_id not in seen:
                    seen.add(net.cluster_id)
                    n += l2n.shapes_of_net(net, L["v3"], True).count()
                break
    print(f"MIMTM.10    {n:5d}   via3 on the nets of {plates.count()} MIM bottom plates below Via4 ({on} on the plates themselves)")
    m1 = L["m1"] - R(34, 3)
    h = 15 * UM
    wide = m1.sized(-h).sized(h).merged()
    print(f"MSLOT.1_M1  {wide.count():5d}   " + " ".join(str(p.bbox().to_dtype(ly.dbu)) for p in wide.each()))
    return n + wide.count()


def hull(p):
    return db.Region(db.Polygon(list(p.each_point_hull())))


def pads(path):
    ly, top, R = load(path, "EV2FIT")
    L = layers(R)
    comp, nw = R(22), R(21)
    n, p = comp & R(32), comp & R(31)
    ntap, pmos, nsub, ptap = n & nw, p & nw, n - nw - R(12), p - nw - R(12)
    pring = [(q, hull(q)) for q in ptap.each() if q.holes()]
    nring = [(q, hull(q)) for q in ntap.each() if q.holes()]
    inst = next(i for i in top.each_inst() if i.cell.name == "E03")
    e03 = db.Region(inst.bbox())
    l2n = extract(ly, top, L, "m5")
    cnt = {"block": [0, 0, 0], "pad cells": [0, 0, 0]}
    done = set()
    for pad in R(37).each():
        net = l2n.probe_net(L["m5"], pad.bbox().center())
        if net is None or net.cluster_id in done:
            continue
        done.add(net.cluster_id)
        nd = l2n.shapes_of_net(net, L["ndiff"], True)
        if (ntap & nd).merged().count() > 20 or (ptap & l2n.shapes_of_net(net, L["pdiff"], True)).merged().count() > 20:
            continue                                            # vdd / vss
        for q in nsub.interacting(nd).each():
            r = db.Region(q)
            who = "block" if not (r & e03).is_empty() else "pad cells"
            c = cnt[who]
            c[0] += not any(r.inside(h).count() for _, h in pring)
            c[1] += not any(r.inside(h).count() and not (r.sized(15 * UM, 5) & db.Region(t)).is_empty() for t, h in nring)
            near = pmos.interacting(r.sized(15 * UM, 5))
            if who == "block":
                c[2] += near.count()
            else:
                c[2] += near.interacting(near - ntap.sized(2 * UM, 5)).count()
    for k, rule in enumerate(("IO.1a1", "IO.1a2", "IO.1b")):
        note = "   (block: every PMOS within 15 um; pad cells: those with a tap > 2 um away)" if k == 2 else ""
        print(f"{rule:10s}  {cnt['block'][k]:5d}   in the block, {cnt['pad cells'][k]} inside the PDK pad cells{note}")
    return sum(cnt["block"])


if __name__ == "__main__":
    bad = block(sys.argv[1])
    if len(sys.argv) > 2:
        bad += pads(sys.argv[2])
    print("RESULT      " + ("nothing found in the block" if not bad else f"{bad} findings in the block"))
    sys.exit(1 if bad else 0)
