#!/usr/bin/env python3
"""metal connectivity probe (no devices): which shapes / labels belong to the net touching (layer, x, y)
    python3 trace.py <gds> <cell> <layer> <x> <y> [<layer> <x> <y> ...]     layer in m1 m2 m3 m4 m5 mt"""
import sys
import klayout.db as db

gds, cell = sys.argv[1], sys.argv[2]
probes = [(sys.argv[i], float(sys.argv[i + 1]), float(sys.argv[i + 2])) for i in range(3, len(sys.argv), 3)]
ly = db.Layout(); ly.read(gds)
c = ly.cell(cell)
c.flatten(True)
LD = {"poly": (30, 0), "cont": (33, 0), "m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0),
      "v3": (40, 0), "m4": (46, 0), "v4": (41, 0), "m5": (81, 0), "v5": (82, 0), "mt": (53, 0)}
LB = {"m1": (34, 10), "m2": (36, 10), "m3": (42, 10), "m4": (46, 10), "m5": (81, 10), "mt": (53, 10)}
l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, c, []))
R = {k: l2n.make_layer(ly.layer(*v), k) for k, v in LD.items()}
T = {k: l2n.make_text_layer(ly.layer(*v), k + "_lbl") for k, v in LB.items()}
chain = ["m1", "v1", "m2", "v2", "m3", "v3", "m4", "v4", "m5", "v5", "mt"]
for k in chain:
    l2n.connect(R[k])
for a, b in zip(chain, chain[1:]):
    l2n.connect(R[a], R[b])
for k in LB:
    l2n.connect(R[k], T[k])
l2n.extract_netlist()
nl = l2n.netlist()
top = nl.circuit_by_name(cell)
for lay, x, y in probes:
    p = db.Point(round(x * 1000), round(y * 1000))
    net = l2n.probe_net(R[lay], p)
    if net is None:
        print(f"probe {lay} ({x},{y}): no shape"); continue
    print(f"probe {lay} ({x},{y}): net '{net.name}' expanded '{net.expanded_name()}'")
    for k in ("m1", "m2", "m3", "v3", "m4", "v4", "m5", "v5", "mt"):
        r = l2n.shapes_of_net(net, R[k], True)
        if r.is_empty():
            continue
        r.merge()
        bs = [p_.bbox() for p_ in r.each()]
        s = "; ".join(f"{b.left/1e3:.2f},{b.bottom/1e3:.2f}..{b.right/1e3:.2f},{b.top/1e3:.2f}" for b in bs[:12])
        print(f"   {k}: {len(bs)} shapes  {s}{' ...' if len(bs) > 12 else ''}")
