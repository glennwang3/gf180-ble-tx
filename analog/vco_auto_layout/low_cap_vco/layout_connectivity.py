#!/usr/bin/env python3
"""
Integration step 1: copy the old Differential_VCO (the source GDS is never modified), and strip
everything the new symmetric core replaces:
  * the Differential_Stage / TUNING_CAP instances and the flattened MOSCAP devices,
  * every top-level wire and via of the ring nets (O1..O4 P/N), VDD_VCO and VTUNE - the old O1P/O1N
    wiring to the Schottky diodes and the prescaler buffer was asymmetric, so it is re-routed as
    matched pairs.  Pads INSIDE the kept cells (diode anodes, buffer gates) stay.
  * conductor islands left floating by the removal.
Writes cut_vco.gds (cell Differential_VCO_CUT) and cut_pads.json: the kept in-cell pads of O1P /
O1N (where the new matched routes must land), per metal layer.
"""
import json
import os
import klayout.db as db

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "Diff_VCO_2nd_Layout_native_moscaps.gds")
um = lambda v: int(round(v * 1000))
FEOL_CUT = [(-5.95, -9.70, 8.60, 10.70), (-9.80, -8.30, -7.30, -3.30), (-12.40, 10.00, -9.95, 15.00)]
METAL = [(34, 0), (36, 0), (42, 0), (46, 0), (81, 0), (53, 0)]
VIA = [(35, 0), (38, 0), (40, 0), (41, 0), (82, 0)]
FEOL = [(22, 0), (30, 0), (31, 0), (32, 0), (33, 0), (21, 0), (204, 0), (166, 5), (5, 0)]
REMOVE = {"O1P", "O1N", "O2P", "O2N", "O3P", "O3N", "O4P", "O4N", "VDD", "VTUNE"}


def l2n_of(ly, top):
    l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, top, []))
    mk = lambda n, l, d=0: l2n.make_layer(ly.layer(l, d), n)
    comp, poly, cont = mk("comp", 22), mk("poly", 30), mk("cont", 33)
    schk, resmk, fuse = mk("schk", 241), mk("resmk", 110, 5), mk("fuse", 75)
    met = [mk(f"m{i}", *L) for i, L in enumerate(METAL)]
    vias = [mk(f"v{i}", *L) for i, L in enumerate(VIA)]
    sd = comp - poly - schk; l2n.register(sd, "sd")
    pc = poly - resmk; l2n.register(pc, "pc")
    m5 = met[4] - fuse; l2n.register(m5, "m5x")
    lay = [met[0], met[1], met[2], met[3], m5, met[5]]
    for a, b in [(sd, cont), (pc, cont), (cont, lay[0])]:
        l2n.connect(a, b)
    for x in [sd, pc, cont, fuse] + lay + vias:
        l2n.connect(x)
    for i, v in enumerate(vias):
        l2n.connect(lay[i], v); l2n.connect(v, lay[i + 1])
    l2n.connect(vias[4], fuse)
    for (l, _), m in zip(METAL, lay):
        l2n.connect(m, l2n.make_text_layer(ly.layer(l, 10), f"t{l}"))
    l2n.extract_netlist()
    return l2n, {"cont": cont, "pc": pc, "sd": sd, "via": vias, "met": lay, "fuse": fuse}


def main():
    ly = db.Layout(); ly.read(SRC)
    top = ly.cell("Differential_VCO")
    l2n, L = l2n_of(ly, top)
    circ = l2n.netlist().circuit_by_name("Differential_VCO")
    # conductor geometry of the nets to remove, per GDS layer
    kill = {}
    for net in circ.each_net():
        if net.expanded_name() not in REMOVE:
            continue
        for (lay, lr) in zip(METAL + VIA, L["met"] + L["via"]):
            kill.setdefault(lay, db.Region())
            kill[lay] += l2n.shapes_of_net(net, lr, True)
        kill.setdefault((33, 0), db.Region())
        kill[(33, 0)] += l2n.shapes_of_net(net, L["cont"], True)
    # in-cell pads of O1P / O1N (diode anodes, buffer gates): shapes in sub-cells
    toplevel = {lay: db.Region(top.shapes(ly.layer(*lay))) for lay in METAL}
    pads = {}
    for net in circ.each_net():
        nm = net.expanded_name()
        if nm in ("O1P", "O1N"):
            for i, (lay, lr) in enumerate(zip(METAL, L["met"])):
                inner = l2n.shapes_of_net(net, lr, True) - toplevel[lay]
                for p in inner.merged().each():
                    b = p.bbox()
                    pads.setdefault(nm, []).append({"layer": f"M{i+1}", "box": [b.left / 1e3, b.bottom / 1e3,
                                                                                 b.right / 1e3, b.top / 1e3]})
    # remove instances: ring stages, MOSCAP cells, via cells that sit on removed nets
    feol_cut = db.Region()
    for b in FEOL_CUT:
        feol_cut.insert(db.Box(*map(um, b)))
    for inst in list(top.each_inst()):
        nm = inst.cell.name
        if nm.startswith(("Differential_Stage", "TUNING_CAP")):
            inst.delete(); continue
        if nm.startswith(("via_dev", "Stage_Via", "Ring_Ground")):
            # delete only if the via cell's OWN conductor shapes overlap removed geometry on the
            # same layer (a bbox test also hit via stacks of other nets lying under a removed wire)
            hit = False
            for lay, r in kill.items():
                own = db.Region(inst.cell.begin_shapes_rec(ly.layer(*lay))).transformed(inst.cplx_trans)
                if not own.is_empty() and not (own & r).is_empty():
                    hit = True
                    break
            if hit:
                inst.delete()
    # remove top-level wires of the removed nets, and FEOL of the flattened MOSCAPs
    for li in ly.layer_indexes():
        info = (ly.get_info(li).layer, ly.get_info(li).datatype)
        sh = top.shapes(li)
        if info in kill or info in FEOL:
            texts = [s.text.dup() for s in sh.each() if s.is_text()]
            reg = db.Region(sh)
            if info in kill:
                reg -= kill[info]
            if info in FEOL:
                reg -= feol_cut
            sh.clear(); sh.insert(reg)
            for t in texts:
                if t.string not in REMOVE:
                    sh.insert(t)
        elif info[1] == 10:                                  # labels of removed nets
            keep = [s.text.dup() for s in sh.each() if s.is_text() and s.text.string not in REMOVE]
            sh.clear()
            for t in keep:
                sh.insert(t)
    # floating conductor islands (no device, no label) left behind
    l2n2, L2 = l2n_of(ly, top)
    c2 = l2n2.netlist().circuit_by_name("Differential_VCO")
    islands = 0
    # only fragments next to removed geometry count as cut leftovers (the L2N here has no device
    # extraction, so unlabeled but legitimate top-level wires would also look 'floating')
    removed = feol_cut.dup()
    for r in kill.values():
        removed += r
    near = removed.sized(um(0.30))
    for net in c2.each_net():
        if net.pin_count() or net.terminal_count() or net.subcircuit_pin_count():
            continue
        if not net.expanded_name().startswith("$"):
            continue
        tot = db.Region()
        for lr in L2["met"]:
            tot += l2n2.shapes_of_net(net, lr, True)
        if tot.is_empty() or (tot - near).area() > 0.0:
            continue                                   # not entirely a leftover of the cut
        for (lay, lr) in zip(METAL + VIA, L2["met"] + L2["via"]):
            r = l2n2.shapes_of_net(net, lr, False)
            if not r.is_empty():
                sh = top.shapes(ly.layer(*lay))
                reg = db.Region(sh) - r
                texts = [s.text.dup() for s in sh.each() if s.is_text()]
                sh.clear(); sh.insert(reg)
                for t in texts:
                    sh.insert(t)
        islands += 1
    top.name = "Differential_VCO_CUT"
    ly.write(os.path.join(HERE, "cut_vco.gds"))
    json.dump(pads, open(os.path.join(HERE, "cut_pads.json"), "w"), indent=1)
    print("removed floating islands:", islands)
    for nm, lst in pads.items():
        for p in lst:
            print(nm, p["layer"], " ".join(f"{v:7.2f}" for v in p["box"]))


if __name__ == "__main__":
    main()
