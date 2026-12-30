#!/usr/bin/env python3
"""Ring load: grounded Metal2 - Metal4 around the wires of the VCO ring, and short branches on six of its eight outputs.

Why: the extraction used for every post-layout simulation until 2026-12-30 (Magic extresist) counted the wire-to-wire capacitance of named nets
twice.  The ring was sized with 91 fF of wiring on its eight outputs, but the layout has 64 fF (3-D field solver).  The real VCO is therefore
about 12 % faster than simulated: channel 37 needs a lower VCO supply, the RF chain gets too little drive, the modulation index rises and FF/-40
cannot come down to the channel.  This metal puts the missing capacitance on the outputs, equal on both sides of every stage.  No device changes and
no wire is moved.

    python3 ringload.py IN.gds OUT.gds            coordinates in the PLL frame (E03 - (685.25, 374.18) um)"""
import sys
import klayout.db as db
GDS = dict(co=33, m1=34, v1=35, m2=36, v2=38, m3=42, v3=40, m4=46, v4=41, m5=81)
OUTS = [f"O{i}{p}" for i in range(1, 5) for p in "PN"]
# a point on each net (layer, x, y)
PT = dict(O1P=("m3", -6.10, 9.0), O1N=("m4", -5.30, 8.0), O2P=("m3", 0.30, 5.0), O2N=("m2", 4.60, 0.0), O3P=("m4", 4.30, 2.0), O3N=("m3", -5.40, 0.0),
          O4P=("m2", 1.20, 1.0), O4N=("m2", -5.45, 3.0), VSS=("m4", -3.0, 9.5))
W0 = 0.28                                       # branch width
# branches: (net, layer, x0, y0, x1, y1) centre lines; vias: (net, via, x, y)
BRANCH = [("O2P", "m4", -0.92, 5.30, 1.52, 5.30), ("O2P", "m4", -0.92, 4.45, -0.92, 6.15), ("O2P", "m4", 0.30, 4.45, 0.30, 6.15), ("O2P", "m4", 1.52, 4.45, 1.52, 6.15),
          ("O4P", "m4", -0.95, 2.88, 1.80, 2.88), ("O4P", "m4", -0.95, 1.66, 1.80, 1.66), ("O4P", "m4", 0.21, 1.66, 0.21, 2.88), ("O4P", "m2", 0.21, 2.83, 0.50, 2.83),
          ("O4P", "m4", -0.40, -4.60, -0.40, -3.30), ("O4P", "m4", -0.40, -3.45, 0.82, -3.45), ("O4P", "m4", 0.82, -4.60, 0.82, -3.45),
          ("O3N", "m4", -4.00, 0.40, -4.00, 2.90), ("O3N", "m4", -5.22, 0.40, -5.22, 2.90), ("O3N", "m4", -5.22, 1.40, -4.00, 1.40),
          ("O4N", "m2", -5.45, 6.90, -5.45, 9.00),
          ("O2N", "m2", 4.60, 2.50, 5.80, 2.50), ("O2N", "m2", 4.60, 1.28, 5.80, 1.28), ("O2N", "m2", 4.60, 0.06, 5.80, 0.06),
          ("O3P", "m4", 4.30, 5.00, 5.00, 5.00), ("O3P", "m4", 4.30, 3.78, 5.00, 3.78)]
VIA = [("O2P", "v3", 0.30, 5.30), ("O4P", "v2", 0.50, 2.83), ("O4P", "v3", 0.50, 2.83), ("O4P", "v3", -0.40, -3.30), ("O3N", "v3", -4.00, 1.40)]
SPACE = dict(m2=0.32, m3=0.32, m4=0.32)         # distance of the grounded metal to every other net
FAR = {("O1N", "m4"): 0.80, ("O3P", "m4"): 0.80}
ENDS = dict(v2=("m2", "m3"), v3=("m3", "m4"))


def ringload(ly, top, branch=BRANCH, via=VIA, space=SPACE, far=FAR, margin=1.0, width=0.28, verbose=True):
    u = ly.dbu; um = lambda v: round(v / u); n5 = lambda v: 5 * round(v / u / 5)
    R = lambda l, d=0: db.Region(top.begin_shapes_rec(ly.layer(l, d))).merged()
    B = lambda x0, y0, x1, y1: db.Box(n5(x0), n5(y0), n5(x1), n5(y1))
    add = {k: db.Region() for k in GDS}
    for net, k, x0, y0, x1, y1 in branch: add[k].insert(B(min(x0, x1) - W0 / 2, min(y0, y1) - W0 / 2, max(x0, x1) + W0 / 2, max(y0, y1) + W0 / 2))
    for net, v, x, y in via:
        add[v].insert(B(x - 0.13, y - 0.13, x + 0.13, y + 0.13))
        for k in ENDS[v]: add[k].insert(B(x - 0.20, y - 0.20, x + 0.20, y + 0.20))
    comp, poly, res = R(22), R(30), R(110, 5)

    def nets(C):
        x = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, top, [])); x.threads = 3
        for k in C: x.register(C[k], k); x.connect(C[k])
        for a, b in (("sd", "co"), ("poly", "co"), ("co", "m1"), ("m1", "v1"), ("v1", "m2"), ("m2", "v2"), ("v2", "m3"), ("m3", "v3"), ("v3", "m4"), ("m4", "v4"), ("v4", "m5")): x.connect(C[a], C[b])
        x.extract_netlist(); by = {n.cluster_id: n for n in [c for c in x.netlist().each_circuit()][0].each_net()}; nid = {}
        for n, (k, a, b) in PT.items():
            z = x.probe_net(C[k], db.Point(um(a), um(b))); assert z is not None, n; nid[n] = z.cluster_id
        assert len(set(nid.values())) == len(PT), ("two of the nets are joined", nid)
        return x, by, nid
    C = dict(sd=(comp - poly).merged(), poly=(poly - res), **{k: (R(v) + add[k]).merged() for k, v in GDS.items()})
    x, by, nid = nets(C); sh = lambda n, k: x.shapes_of_net(by[nid[n]], C[k], True).merged()
    for net, k, x0, y0, x1, y1 in branch: assert not (db.Region(B(min(x0, x1), min(y0, y1), max(x0, x1) + .01, max(y0, y1) + .01)) & sh(net, k)).is_empty(), ("branch not on its net", net, k, x0, y0)
    bb = db.Box()
    for n in OUTS:
        for k in ("m1", "m2", "m3", "m4"): bb += sh(n, k).bbox()
    mg = um(margin); W = db.Box(*(5 * round(v / 5) for v in (bb.left - mg, bb.bottom - mg, bb.right + mg, bb.top + mg))); g = n5(width / 2)
    own = {k: sh("VSS", k) for k in GDS}; new = {}; keeps = {}
    plate = (C["m4"].interacting(R(75)) - own["m4"]).sized(n5(1.25), 2)                       # MIMTM.1: 1.2 um to a MIM bottom plate
    for k, s in space.items():
        keep = (C[k] - own[k]).sized(n5(s), 2)
        for (n, kk), d in far.items():
            if kk == k: keep += (sh(n, k) - add[k]).sized(n5(d), 2)
        if k == "m4": keep += plate
        keep.merge(); keeps[k] = keep; r = (db.Region(W) - keep).sized(-g, 2).sized(g, 2)
        r = db.Region([p for p in r.merged().each() if p.area() * u * u >= 0.6]); lim = n5(0.28)
        r += ((own[k] + r).merged().sized(g, 2).sized(-g, 2) - own[k] - r) - keep               # no notches against existing vss metal
        for _ in range(12):                                                                     # what is still too narrow or too close goes away
            m = (own[k] + r).merged(); bad = db.Region()
            for e in [*m.width_check(lim).each(), *m.space_check(lim).each(), *m.notch_check(lim).each()]: bad.insert(e.bbox().enlarged(n5(0.02), n5(0.02)))
            hit = bad & r.sized(5)
            if hit.is_empty(): break
            r = (r - bad.merged().sized(n5(0.10), 2)).merged(); r = ((own[k] + r).merged().sized(-g, 2).sized(g, 2) & r) - keep; r.merge(); r.snap(5, 5); r.merge()
        else: raise SystemExit(f"{k}: narrow places left")
        new[k] = r
    vias = {}
    for v, (lo, hi) in ENDS.items():
        if lo not in new or hi not in new: continue
        lap = ((new[lo] + own[lo]).merged() & (new[hi] + own[hi]).merged()).sized(-n5(0.19), 2).sized(n5(0.19), 2)
        core = ((new[lo] + own[lo]).merged() & (new[hi] + own[hi]).merged()).sized(-n5(0.07), 2)      # the whole via with 0.07 enclosure on both metals
        old = C[v].sized(n5(0.40), 2); out = db.Region(); p = n5(1.60)
        def tryat(cx, cy):
            b = db.Box(cx - n5(0.13), cy - n5(0.13), cx + n5(0.13), cy + n5(0.13)); q = db.Region(b)
            if (q - core).is_empty() and (q & old).is_empty() and (q & out.sized(n5(0.40), 2)).is_empty(): out.insert(b); return True
            return False
        for i in range(W.width() // p + 1):
            for j in range(W.height() // p + 1): tryat(5 * round((W.left + n5(0.6) + i * p) / 5), 5 * round((W.bottom + n5(0.6) + j * p) / 5))
        for q in [*new[lo].each(), *new[hi].each()]:                 # every piece that has no connection yet gets one, wherever it fits
            r = db.Region(q)
            if not (r & (own[lo] + own[hi])).is_empty() or not (r & out).is_empty(): continue
            done = False
            for t in (r & core).sized(-n5(0.13), 2).decompose_trapezoids_to_region().each():
                c = t.bbox().center()
                if tryat(5 * round(c.x / 5), 5 * round(c.y / 5)): done = True; break
        vias[v] = out
    # keep only what is tied to vss
    M = {k: (C[k] + new.get(k, db.Region()) + vias.get(k, db.Region())).merged() for k in C}
    x2, by2, nid2 = nets(M); lost = 0
    for k in new:
        v = x2.shapes_of_net(by2[nid2["VSS"]], M[k], True).merged(); lost += (new[k] - v).merged().count(); new[k] = (new[k] & v).merged()
    for v in vias: vias[v] = db.Region([p for p in vias[v].each() if (db.Region(p) - (new[ENDS[v][0]] + own[ENDS[v][0]]).merged()).is_empty() and (db.Region(p) - (new[ENDS[v][1]] + own[ENDS[v][1]]).merged()).is_empty()])
    for k in GDS:
        r = db.Region()
        if k in new: r += new[k] - own[k]
        if k in vias: r += vias[k]
        r += add[k]
        if not r.is_empty(): top.shapes(ly.layer(GDS[k], 0)).insert(r.merged() if k not in ("v2", "v3") else r)
    if verbose:
        print("  grounded metal: " + ", ".join(f"{k} {(new[k] - own[k]).area() * u * u:.0f} um2 in {new[k].count()}" for k in new) + "; " + ", ".join(f"{r.count()} {v}" for v, r in vias.items()) + f"; {lost} loose pieces left out")
        ln = {}
        for net, k, x0, y0, x1, y1 in branch: ln[net] = ln.get(net, 0) + abs(x1 - x0) + abs(y1 - y0)
        print("  branches (um): " + ", ".join(f"{n} {v:.1f}" for n, v in ln.items()) + f"; window {W.left * u:.2f} {W.bottom * u:.2f} {W.right * u:.2f} {W.top * u:.2f}")
    return W


def nofill(ly, top, cells=("RF_CHAIN_PA", "Differential_VCO_LC")):
    """marker PMNDMY (152/5) over the VCO and the RF chain: the fill generator keeps its metal 6 um away from it"""
    n = 0
    for i in top.each_inst():
        if ly.cell(i.cell_index).name in cells: top.shapes(ly.layer(152, 5)).insert(i.bbox()); n += 1
    assert n == len(cells), n; print(f"  fill marker over {n} cells")


if __name__ == "__main__":
    ly = db.Layout(); ly.read(sys.argv[1]); ringload(ly, ly.top_cell()); ly.write(sys.argv[2]); print("wrote", sys.argv[2])
