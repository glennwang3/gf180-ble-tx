"""All VDD / VSS metal of the full PLL_C5 layout (every macro's power straps and rails included), from a flat
KLayout connectivity extraction over Metal1..5 / Via1..4.  Via4 on FuseTop lands on a MIM top plate, not on Metal4, so
it is left out.  extract_rf.py PEX_PWR=1 adds it to a partition whose digital macros were removed: their straps are
part of the chip's supply grid."""
import klayout.db as db

MET = {"m1": (34, 0), "m2": (36, 0), "m3": (42, 0), "m4": (46, 0), "m5": (81, 0)}
VIA = [("v1", (35, 0), "m1", "m2"), ("v2", (38, 0), "m2", "m3"), ("v3", (40, 0), "m3", "m4"), ("v4", (41, 0), "m4", "m5")]


def power_metal(gds, cell, probes):
    """probes {net: (layer name, x um, y um)} -> {net: {(layer, datatype): Region}}"""
    ly = db.Layout(); ly.read(gds)
    top = ly.cell(cell)
    top.flatten(True)
    l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, top, []))
    R = {k: l2n.make_polygon_layer(ly.layer(*v), k) for k, v in MET.items()}
    fuse = l2n.make_polygon_layer(ly.layer(75, 0), "fuse")
    for k, ld, _, _ in VIA:
        r = l2n.make_polygon_layer(ly.layer(*ld), k + "_all")
        if k == "v4":
            r = r - fuse
            l2n.register(r, "v4")
        R[k] = r
    for k in R:
        l2n.connect(R[k])
    for k, _, a, b in VIA:
        l2n.connect(R[a], R[k]); l2n.connect(R[k], R[b])
    l2n.extract_netlist()
    out, ids = {}, {}
    for net, (l, x, y) in probes.items():
        n = l2n.probe_net(R[l], db.DPoint(x, y))
        assert n is not None, (net, l, x, y)
        ids[net] = n.expanded_name() + f"#{n.cluster_id}"
        out[net] = {}
        for k in R:
            ld = MET[k] if k in MET else next(v[1] for v in VIA if v[0] == k)
            out[net][ld] = l2n.shapes_of_net(n, R[k], True).dup()
    assert len(set(ids.values())) == len(ids), ("supply nets shorted", ids)
    print("power_metal:", ids, {n: sum(r.count() for r in v.values()) for n, v in out.items()}, flush=True)
    return ly, l2n, out
