"""3-D conductors of the VCO region for FasterCap: the eight ring outputs each as one conductor, everything else (other nets, substrate) grounded.
python3 fc_geo.py GDS TOP OUTDIR [margin_um]      uniform oxide er = 4.0; heights from the PDK technology file; poly over active is left out (transistor gates)"""
import klayout.db as db, sys, os, collections
gds, topn, out = sys.argv[1:4]; mg = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
os.makedirs(out, exist_ok=True); ly = db.Layout(); ly.read(gds); top = ly.cell(topn); u = ly.dbu
R = lambda l, d=0: db.Region(top.begin_shapes_rec(ly.layer(l, d))).merged()
comp, poly, res = R(22), R(30), R(110, 5)
L = dict(poly=(poly - comp - res), co=R(33), m1=R(34), v1=R(35), m2=R(36), v2=R(38), m3=R(42), v3=R(40), m4=R(46), v4=R(41), m5=R(81), ft=R(75))
sd = (comp - poly).merged()
Z = dict(poly=(0.32, 0.52), co=(0.52, 1.23), m1=(1.23, 1.78), v1=(1.78, 2.38), m2=(2.38, 2.93), v2=(2.93, 3.53), m3=(3.53, 4.08), v3=(4.08, 4.68), m4=(4.68, 5.23), v4=(5.23, 5.83), m5=(5.83, 6.8325))
x = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, top, [])); C = dict(L, sd=sd, polyall=(poly - res))
for k in C: x.register(C[k], k); x.connect(C[k])
x.connect(C["sd"], C["co"]); x.connect(C["polyall"], C["co"]); x.connect(C["poly"], C["polyall"])
for a, b in (("co", "m1"), ("m1", "v1"), ("v1", "m2"), ("m2", "v2"), ("v2", "m3"), ("m3", "v3"), ("v3", "m4"), ("m4", "v4"), ("v4", "m5")): x.connect(C[a], C[b])
x.extract_netlist(); circ = [c for c in x.netlist().each_circuit()][0]; by = {n.cluster_id: n for n in circ.each_net()}
MET = {(34, 10): "m1", (36, 10): "m2", (42, 10): "m3", (46, 10): "m4", (81, 10): "m5", (34, 0): "m1", (36, 0): "m2", (42, 0): "m3", (46, 0): "m4", (81, 0): "m5"}
want = [f"O{i}{p}" for i in range(1, 5) for p in "PN"]; nid = {}
for li in ly.layer_indexes():
    i = ly.get_info(li)
    if (i.layer, i.datatype) in MET:
        for q in top.shapes(li).each():
            if q.is_text() and q.text.string in want:
                n = x.probe_net(C[MET[(i.layer, i.datatype)]], db.Point(q.text.trans.disp.x, q.text.trans.disp.y))
                if n is not None: nid[q.text.string] = n.cluster_id
print("outputs found:", {k: nid.get(k) for k in want}); assert len(set(nid.values())) == 8
sh = {n: {k: x.shapes_of_net(by[c], C[k], True).merged() for k in Z} for n, c in nid.items()}
bb = db.Box()
for n in want:
    for k in Z: bb += sh[n][k].bbox()
W = bb.enlarged(round(mg / u), round(mg / u)); print("window um:", W.left * u, W.bottom * u, W.right * u, W.top * u, " outputs' box", bb.width() * u, "x", bb.height() * u)
allout = {k: sum((sh[n][k] for n in want), db.Region()).merged() for k in Z}
rest = {k: ((L[k] - allout[k]) & db.Region(W)).merged() for k in Z}
def panels(rs, name, f, amax):
    """surface of the conductor: horizontal faces from rectangles, side faces from the edges; faces hidden by a via of the same net are cut out"""
    n = 0
    order = ["poly", "co", "m1", "v1", "m2", "v2", "m3", "v3", "m4", "v4", "m5"]
    def quad(p): nonlocal n; n += 1; f.write(f"Q {name} " + " ".join(f"{a:.4f} {b:.4f} {c:.4f}" for a, b, c in p) + "\n")
    for i, k in enumerate(order):
        r = rs[k]
        if r.is_empty(): continue
        z0, z1 = Z[k]
        up = rs[order[i + 1]] if i + 1 < len(order) else db.Region(); dn = rs[order[i - 1]] if i else db.Region()
        for z, cut in ((z0, dn), (z1, up)):
            for p in (r - cut).decompose_trapezoids_to_region().each():
                b = p.bbox()
                if p.is_box(): quad([(b.left * u, b.bottom * u, z), (b.right * u, b.bottom * u, z), (b.right * u, b.top * u, z), (b.left * u, b.top * u, z)])
                else:
                    q = [(a.x * u, a.y * u, z) for a in p.each_point_hull()]
                    if len(q) == 4: quad(q)
                    elif len(q) == 3: n += 1; f.write(f"T {name} " + " ".join(f"{a:.4f} {b_:.4f} {c:.4f}" for a, b_, c in q) + "\n")
        for e in r.edges().each():
            quad([(e.p1.x * u, e.p1.y * u, z0), (e.p2.x * u, e.p2.y * u, z0), (e.p2.x * u, e.p2.y * u, z1), (e.p1.x * u, e.p1.y * u, z1)])
    return n
tot = 0
with open(f"{out}/vco.lst", "w") as g:
    g.write("* VCO outputs, all other conductors grounded\n")
    for n in want:
        with open(f"{out}/{n}.qui", "w") as f: f.write(f"0 {n}\n"); k = panels(sh[n], n, f, 0)
        g.write(f"C {n}.qui 4.0 0 0 0\n"); tot += k; print(n, k, "faces")
    with open(f"{out}/rest.qui", "w") as f:
        f.write("0 rest\n"); k = panels(rest, "rest", f, 0); b = W.enlarged(5000, 5000)
        f.write(f"Q rest {b.left*u:.4f} {b.bottom*u:.4f} 0 {b.right*u:.4f} {b.bottom*u:.4f} 0 {b.right*u:.4f} {b.top*u:.4f} 0 {b.left*u:.4f} {b.top*u:.4f} 0\n")
    g.write("C rest.qui 4.0 0 0 0\n"); tot += k; print("rest", k, "faces; total", tot)
