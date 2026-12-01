#!/usr/bin/env python3
"""Salicide shorts that LVS does not see (Chipathon organizers, issue 18, 2026-11-27).

In gf180mcu all diffusion without salicide block (SAB) is salicided, so touching n+ and p+ diffusion are connected on
the surface.  That is wanted between a source and the well tap of the same supply, and a short everywhere else (for
example a tap that touches a drain, or a transfer gate).  This script finds every n+ / p+ pair that shares an edge
outside SAB and compares the metal nets of their contacts:
  same net          both sides are contacted to the same net: harmless
  DIFFERENT NETS    a salicide short between two nets
  NO CONTACT        one side has no contact of its own (an internal node, or a strip that only the salicide connects)
                    * beside a gate: an internal source / drain node would be tied to the other side's net
    python3 buttedchk.py CHIP.gds TOPCELL"""
import sys
from collections import Counter, defaultdict
import klayout.db as db

gds, topname = sys.argv[1:3]
ly = db.Layout(); ly.read(gds)
top = ly.cell(topname)
L = {"comp": (22, 0), "poly": (30, 0), "nplus": (32, 0), "pplus": (31, 0), "sab": (49, 0), "contact": (33, 0), "fuse": (75, 0),
     "m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0), "v4": (41, 0), "m5": (81, 0)}
it = lambda k: db.RecursiveShapeIterator(ly, top, ly.layer(*L[k]))   # noqa: E731
R = {k: db.Region(it(k)).merged() for k in ("comp", "poly", "nplus", "pplus", "sab", "contact")}
diff = (R["comp"] - R["poly"]).merged()
n = ((diff & R["nplus"]) - R["sab"]).merged()
p = ((diff & R["pplus"]) - R["sab"]).merged()
print(f"{gds}: n+ diffusion pieces {n.count()}, p+ diffusion pieces {p.count()}, SAB shapes {R['sab'].count()}")
both = (n & p).area()
print(f"n+ and p+ overlapping on diffusion: {both / 1e6:.3f} um2")
# ---- metal nets: contacts join Metal1 only, nothing is connected through diffusion (flat, so a net is one object)
con = R["contact"]


def nets_of(poly):
    reg = db.Region(poly)
    return {flatnet(c.bbox().center().x, c.bbox().center().y) for c in (con & reg).merged().each()}


fl = db.Layout(); fl.dbu = ly.dbu
ft = fl.create_cell("FLAT")
for k, v in L.items():
    if k in ("contact", "m1", "v1", "m2", "v2", "m3", "v3", "m4", "v4", "m5", "fuse"):
        ft.shapes(fl.layer(*v)).insert(db.Region(it(k)).merged())
fx = db.LayoutToNetlist(db.RecursiveShapeIterator(fl, ft, []))
fx.threads = 4
F = {k: fx.make_layer(fl.layer(*L[k]), k) for k in ("contact", "m1", "v1", "m2", "v2", "m3", "v3", "m4", "v4", "m5")}
ff = fx.make_layer(fl.layer(*L["fuse"]), "fuse")
F["v4"] = F["v4"] - ff
fx.register(F["v4"], "v4x")
for k in F:
    fx.connect(F[k])
for a, b in (("contact", "m1"), ("m1", "v1"), ("v1", "m2"), ("m2", "v2"), ("v2", "m3"), ("m3", "v3"), ("v3", "m4"), ("m4", "v4"), ("v4", "m5")):
    fx.connect(F[a], F[b])
fx.extract_netlist()


def flatnet(x, y):
    q = fx.probe_net(F["m1"], db.Point(x, y))
    return None if q is None else q.cluster_id


lab = {}
for li in ly.layer_indexes():
    for s in top.shapes(li).each():
        if s.is_text() and s.text.string in ("vdd", "vss"):
            k = {36: "m2", 81: "m5"}.get(ly.get_info(li).layer, "m2")
            q = fx.probe_net(F[k], db.Point(s.text.x, s.text.y))
            if q is not None:
                lab[q.cluster_id] = s.text.string
print("supply nets:", lab)

cells = []
for inst in top.each_inst():
    cells.append((inst.bbox(), inst.cell.name))


def where(b):
    c = b.center()
    best = [(q.area(), nm) for q, nm in cells if q.contains(c)]
    return min(best)[1] if best else "top"


res, per = Counter(), defaultdict(Counter)
items = defaultdict(list)
for q in n.interacting(p).each():
    qr = db.Region(q)
    for t in p.interacting(qr).each():
        sh = (qr.edges() & db.Region(t).edges())                # shared edges (touching only at a corner does not count)
        ln = sum(e.length() for e in sh.each())
        if ln < 20:
            continue
        a, b = nets_of(q), nets_of(t)
        box = sh.bbox()
        cell = where(box)
        if not a or not b:
            side = q if not a else t
            # an internal node only matters when the side without a contact is a source / drain (it touches a gate)
            isd = not (db.Region(side).sized(10) & R["poly"]).is_empty()
            kind = "NO CONTACT, beside a gate" if isd else "no contact, not at a gate"
        elif a == b and len(a) == 1:
            kind = "same net"
        else:
            kind = "DIFFERENT NETS"
        res[kind] += 1
        per[cell][kind] += 1
        if kind != "same net":
            items[kind].append((cell, f"({box.center().x / 1e3:.2f}, {box.center().y / 1e3:.2f})", f"shared edge {ln / 1e3:.2f} um",
                                f"n+ side nets {sorted(lab.get(k, k) for k in a) or 'none'}", f"p+ side nets {sorted(lab.get(k, k) for k in b) or 'none'}"))
print("touching n+ / p+ pairs outside SAB:", dict(res) or "none")
for c, k in sorted(per.items()):
    print(f"  {c}: {dict(k)}")
for kind, v in items.items():
    print(f"--- {kind}: {len(v)}")
    for x in v[:25]:
        print("   ", *x, sep="  ")
bad = res["DIFFERENT NETS"] + res["NO CONTACT, beside a gate"]
print("BUTTED CHECK:", "OK" if not bad else f"{bad} PLACES TO REVIEW")
