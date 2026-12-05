#!/usr/bin/env python3
"""
Tracking-DAC layout change on the pushed layout (main 791335c), as an edit of its finished PLL_C5 (nothing else is
re-routed, so every other net keeps its metal):

  1. DACR -> DACR2 (RM 3.2 + 3.2 um), same place, same landings
  2. TRKDAC (9 VREF drivers + the VDD_VCO-following buffer) at TRK_ORG, in the free area east of glue_a
  3. the 9 DAC data wires glue_a -> DACR are removed (only their pin stacks M2 / via2 / M3 / via3 stay) and redrawn:
     glue_a pin -> Metal4 down -> Metal3 track (y 111.55 + 0.56 k) east -> TRKDAC input k;
     TRKDAC output k (Metal4 pad at its bottom edge) -> Metal4 down -> Metal3 track (y 101.9 + 0.56 m) -> Metal4 down
     onto the DACR2 landing.  All horizontals Metal3, all verticals Metal4.
  4. VSEN (= VDD_VCO), VDD and VSS to TRKDAC's east pins with the grid router (route_top.Grid, Metal4 / Metal5)
Writes layout/trk/out/PLL_C5.gds (+ eco.json: what was drawn).
    python3 eco_trk.py [SRC.gds]
"""
import json
import os
import sys
import numpy as np
import klayout.db as db
HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.dirname(HERE)
sys.path.insert(0, L)
sys.path.insert(0, HERE)
for _k, _v in (("FLOOR", "c2"), ("PFD_VARIANT", "ts"), ("LF_VARIANT", "c10"), ("PADFRAME", "v9")):
    os.environ.setdefault(_k, _v)
import lm  # noqa: E402
from route_top import Grid, RL, RH  # noqa: E402
import pwrmetal  # noqa: E402
import build_trk as BTK  # noqa: E402

BASE = os.environ.get("TRK_BASE", os.path.join(L, "lm5", "backup_main_791335c"))     # base layout dir (EV2: user 2026-12-03)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "PLL_C5.gds")
OUT = os.environ.get("TRK_OUT", os.path.join(HERE, "out"))
# TRK_RES3=1 (user 2026-12-04, DAC mismatch fix): DACR3 instead of DACR2 and VTN3 instead of VTN (build_res3.py: the
# DAC gain resistors wider and longer, same values, same landings)
RES3 = os.environ.get("TRK_RES3", "0") == "1"
DNAME = os.environ.get("TRK_DNAME", "DACR3") if RES3 else "DACR2"   # TRK_DNAME / TRK_VNAME: DACR4 / VTN4 (build_res4.py)
VNAME = os.environ.get("TRK_VNAME", "VTN3")
TRK_ORG = (-242.0, 110.5)
TRS_ORG = (39.6, 14.6)            # TRKSEN (input filter) in the free area east of the divider, beside the VDD_VCO strap
DACR_ORG = (-292.58, 62.4)
LD = {"m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0),
      "v4": (41, 0), "m5": (81, 0), "fuse": (75, 0)}
Grid.SP = {RL: 0.40, RH: 0.55}                     # as route5.py (5LM)
NETS = ["DT"] + [f"D{i}" for i in range(8)]
# driver slot -> net (slot order = DACR landing order, west -> east, so the output wires do not cross needlessly)
SLOT = ["D2", "D0", "DT", "D1", "D3", "D6", "D4", "D5", "D7"]


def u(v):
    return int(round(v * 1000))


class Draw:
    def __init__(self, ly, cell):
        self.ly, self.c = ly, cell
        self.shapes = []

    def rect(self, l, x0, y0, x1, y1, net=None):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
        self.c.shapes(self.ly.layer(*LD[l])).insert(db.Box(u(x0), u(y0), u(x1), u(y1)))
        self.shapes.append((l, (x0, y0, x1, y1), net))

    def via(self, l, x, y, net=None, pad=(0.4, 0.4)):
        """pad None: no pad on that metal (the via sits inside a 0.28 um track that runs >= 0.2 um past it)"""
        lo, hi = {"v2": ("m2", "m3"), "v3": ("m3", "m4"), "v4": ("m4", "m5")}[l]
        self.rect(l, x - 0.13, y - 0.13, x + 0.13, y + 0.13, net)
        for m, p in ((lo, pad[0]), (hi, pad[1])):
            if p:
                self.rect(m, x - p / 2, y - p / 2, x + p / 2, y + p / 2, net)

    def hw(self, l, x0, x1, y, w, net=None):
        x0, x1 = sorted((x0, x1))
        self.rect(l, x0 - w / 2, y - w / 2, x1 + w / 2, y + w / 2, net)

    def vw(self, l, x, y0, y1, w, net=None):
        y0, y1 = sorted((y0, y1))
        self.rect(l, x - w / 2, y0 - w / 2, x + w / 2, y1 + w / 2, net)


def load_cell(ly, path, name, flatten):
    """copy cell `name` of `path` into ly (flattened: no subcell name clashes with the chip's cells)"""
    src = db.Layout(); src.read(path)
    c = src.cell(name)
    if flatten:
        c.flatten(True)
    new = ly.create_cell(name)
    for li in src.layer_indexes():
        info = src.get_info(li)
        new.shapes(ly.layer(info.layer, info.datatype)).insert(c.shapes(li))
    assert not flatten or c.child_cells() == 0
    return new


def main():
    rep = {}
    ly = db.Layout(); ly.read(SRC)
    top = ly.cell("PLL_C5")
    # ---- 3a: the data wires' top-level shapes (found on the source layout) --------------------------------------
    pins = json.load(open(os.path.join(BASE, "pins_c5.json")))
    glue = {n: (x, y) for n, b, x, y in pins["land"] if b == "glue_a" and n.startswith("DAC_D")}
    dland = {n: (x, y) for n, b, x, y in pins["land"] if b == "dacr" and n.startswith("DAC_D")}
    probes = {n: ("m5", *dland["DAC_" + n]) for n in NETS}
    _, _, nets = pwrmetal.power_metal(SRC, "PLL_C5", probes)
    rip, kept = 0, 0
    for n in NETS:
        gx, gy = glue["DAC_" + n]
        keep = db.Box(u(gx - 0.35), u(116.6), u(gx + 0.35), u(117.45))           # pin stack M2 / v2 / M3 / v3
        for k, ld in LD.items():
            if k == "fuse":
                continue
            netr = nets[n].get(ld)
            if netr is None or netr.count() == 0:
                continue
            sh = top.shapes(ly.layer(*ld))
            for s in list(sh.each()):
                if s.is_text():
                    continue
                p = db.Region(s.polygon if s.is_polygon() or s.is_box() or s.is_path() else s.polygon)
                if (p & netr).is_empty():
                    continue
                if k in ("m2", "v2", "m3", "v3") and keep.contains(s.bbox().p1) and keep.contains(s.bbox().p2):
                    kept += 1
                    continue
                sh.erase(s)
                rip += 1
    rep["ripped_shapes"], rep["kept_pin_shapes"] = rip, kept
    for n in NETS:                                          # each pin must still have its M2 / via2 / M3 / via3
        gx, gy = glue["DAC_" + n]
        keep = db.Box(u(gx - 0.35), u(116.6), u(gx + 0.35), u(117.45))
        got = [k for k in ("m2", "v2", "m3", "v3") if not db.Region(top.shapes(ly.layer(*LD[k]))).interacting(db.Region(keep)).is_empty()]
        assert got == ["m2", "v2", "m3", "v3"], (n, got)
    print(f"data wires: {rip} top-level shapes removed, {kept} pin-stack shapes kept")
    # ---- 1 / 2: cells -------------------------------------------------------------------------------------------
    d2 = load_cell(ly, os.path.join(OUT, f"{DNAME}.gds"), DNAME, True)
    if RES3:                                                # VTN -> VTN3 (drawn in top-level coordinates, at 0, 0)
        v3 = load_cell(ly, os.path.join(OUT, f"{VNAME}.gds"), VNAME, True)
        n_vtn = 0
        for inst in list(top.each_inst()):
            if inst.cell.name == "VTN":
                t = inst.trans
                assert t.disp.x == 0 and t.disp.y == 0 and t.rot == 0 and not t.is_mirror()
                inst.delete()
                n_vtn += 1
        assert n_vtn == 1
        old = ly.cell("VTN")
        if old is not None and old.parent_cells() == 0:
            ly.delete_cell(old.cell_index())
        top.insert(db.CellInstArray(v3.cell_index(), db.Trans(0, 0)))
    tk = load_cell(ly, os.path.join(OUT, "TRKDAC.gds"), "TRKDAC", True)
    n_dacr = 0
    for inst in list(top.each_inst()):
        if inst.cell.name == "DACR":
            t = inst.trans
            assert (round(t.disp.x / 1000, 3), round(t.disp.y / 1000, 3)) == DACR_ORG and t.rot == 0 and not t.is_mirror()
            inst.delete()
            n_dacr += 1
    assert n_dacr == 1
    old = ly.cell("DACR")
    if old is not None and old.parent_cells() == 0:
        ly.delete_cell(old.cell_index())
    top.insert(db.CellInstArray(d2.cell_index(), db.Trans(u(DACR_ORG[0]), u(DACR_ORG[1]))))
    top.insert(db.CellInstArray(tk.cell_index(), db.Trans(u(TRK_ORG[0]), u(TRK_ORG[1]))))
    ts = load_cell(ly, os.path.join(OUT, "TRKSEN.gds"), "TRKSEN", True)
    top.insert(db.CellInstArray(ts.cell_index(), db.Trans(u(TRS_ORG[0]), u(TRS_ORG[1]))))
    d = Draw(ly, top)
    tj = json.load(open(os.path.join(OUT, "TRKDAC.json")))
    tp = {k: (round(TRK_ORG[0] + x, 3), round(TRK_ORG[1] + y, 3)) for k, (x, y) in tj["land"].items()}
    sj = json.load(open(os.path.join(OUT, "TRKSEN.json")))
    sp_ = {k: (round(TRS_ORG[0] + x, 3), round(TRS_ORG[1] + y, 3)) for k, (x, y) in sj["land"].items()}
    # ---- TRKSEN: VSEN from the VDD_VCO Metal5 strap (x 34.18 .. 36.38) -> Metal5 east at y 2 (below VTUNE's link to
    # VCR: Metal4 x 34 .. 37.9 at y 6.17 .. 6.77, Metal5 from x 37.2 at y >= 6.07) -> via4 -> Metal4 up x 39.0 (0.8 um
    # east of that Metal4, under VTUNE's and VSS's Metal5) -> Metal4 onto TRKSEN's VSEN track; its VSS track -> via4 ->
    # Metal5 down onto the VSS Metal5 that feeds VCR's VSS landing (y 12.0 .. 13.47, x 34 .. 41.2)
    vx, vy = sp_["VSEN"]
    d.hw("m5", 35.6, 39.0, 2.0, 0.8, "VDD_VCO")
    d.via("v4", 39.0, 2.0, "VDD_VCO", pad=(0.6, 0.8))
    d.vw("m4", 39.0, 2.0, vy, 0.6, "VDD_VCO")
    d.hw("m4", 39.0, vx + 0.4, vy, 0.4, "VDD_VCO")
    qx, qy = sp_["VSS"]
    d.via("v4", qx + 0.4, qy, "VSS", pad=(0.4, 0.8))
    d.vw("m5", qx + 0.4, qy, 13.0, 0.8, "VSS")
    rep["trksen"] = {"origin": TRS_ORG, "VSEN": (vx, vy), "VSS": (qx, qy), "INF": sp_["INF"]}
    tp["INF_SRC"] = sp_["INF"]
    # ---- 3b: inputs ---------------------------------------------------------------------------------------------
    W3, W4 = 0.28, 0.30
    routes = {}
    for k, n in enumerate(SLOT):
        gx, gy = glue["DAC_" + n]
        ix, iy = tp[f"DIN{k}"]
        d.rect("m4", gx - 0.2, gy - 0.2, gx + 0.2, gy + 0.2, n)                        # M4 pad on the kept via3
        d.vw("m4", gx, gy, iy, W4, n)
        d.via("v3", gx, iy, n, pad=(None, 0.4))                  # no M3 pad: the tracks are 0.56 um apart
        d.hw("m3", gx - 0.2, ix, iy, W3, n)
        routes[n] = {"glue": (gx, gy), "in_track": iy}
    # ---- 3c: outputs --------------------------------------------------------------------------------------------
    for k, n in enumerate(SLOT):
        ox, oy = tp[f"DOUT{k}"]
        lx, ly_ = dland["DAC_" + n]
        yo = round(101.9 + 0.56 * k, 3)
        d.vw("m4", ox, oy, yo, W4, n)
        d.via("v3", ox, yo, n, pad=(None, 0.4))
        d.hw("m3", ox + (0.2 if ox > lx else -0.2), lx + (-0.2 if ox > lx else 0.2), yo, W3, n)
        d.via("v3", lx, yo, n, pad=(None, 0.4))
        d.vw("m4", lx, yo, ly_, W4, n)
        routes[n].update({"out_pin": (ox, oy), "out_track": yo, "landing": (lx, ly_)})
    rep["routes"] = routes
    tmp = os.path.join(OUT, "PLL_C5_eco1.gds")
    ly.write(tmp)
    # ---- 4: grid routes (INF, VDD, VSS) --------------------------------------------------------------
    grid_routes(ly, top, d, tp, tmp, rep)
    ly.write(os.path.join(OUT, "PLL_C5.gds"))
    json.dump(rep, open(os.path.join(OUT, "eco.json"), "w"), indent=1)
    print("wrote", os.path.join(OUT, "PLL_C5.gds"))
    # metal-level short check of the nets this edit touches (pwrmetal asserts that the probed nets stay apart)
    pr = {"VDD_VCO": ("m5", -2.6, 5.0), "VTUNE": ("m5", 20.0, 3.6), "VDD": ("m5", 77.0, 0.0), "VSS": ("m5", -250.18, 101.2),
          "INF": ("m5", *rep["trksen"]["INF"]), "DAC_M": ("m5", -204.38, 101.2)}
    pr.update({"L" + n: ("m4", *rep["routes"][n]["out_pin"]) for n in SLOT})
    pr.update({"I" + n: ("m4", *rep["routes"][n]["glue"]) for n in SLOT})
    pwrmetal.power_metal(os.path.join(OUT, "PLL_C5.gds"), "PLL_C5", pr)
    print("short check: all", len(pr), "probed nets are separate")


def grid_routes(ly, top, d, tp, flat_src, rep):
    # existing metal of the three nets (flat), probed at known points
    probes = {"VDD": ("m5", 77.0, 0.0), "VSS": ("m5", -250.18, 101.2)}
    _, _, nm = pwrmetal.power_metal(flat_src, "PLL_C5", probes)
    win_all = (-250.0, -20.0, 60.0, 151.5)
    g = Grid(*win_all)
    flat = db.Layout(); flat.read(flat_src)
    ft = flat.cell("PLL_C5"); ft.flatten(True)
    W = db.Box(*[u(v) for v in win_all])
    for l, ld in ((RL, LD["m4"]), (RH, LD["m5"])):
        reg = (db.Region(ft.begin_shapes_rec_touching(flat.layer(*ld), W)).merged() & db.Region(W))
        for p in reg.decompose_convex_to_region().each():
            b = p.bbox()
            g.add(l, (b.left / 1e3, b.bottom / 1e3, b.right / 1e3, b.top / 1e3))
    fuse = db.Region(ft.begin_shapes_rec_touching(flat.layer(*LD["fuse"]), W)).merged()
    for p in fuse.each():
        b = p.bbox()
        bx = (b.left / 1e3, b.bottom / 1e3, b.right / 1e3, b.top / 1e3)
        g.add(RH, (bx[0] - 2.3, bx[1] - 2.3, bx[2] + 2.3, bx[3] + 2.3))
        i0, i1 = g._span(bx[0], bx[2], 1.6, 0); j0, j1 = g._span(bx[1], bx[3], 1.6, 1)
        g.via_blk[i0:i1 + 1, j0:j1 + 1] = True
    # keep-outs: the RF blocks (VCO, RF chain + PA, prescaler) and a margin around ANT
    # + the feedback divider (its clocks would couple onto the INF wire)
    KEEP = [(-62.0, -2.0, -25.0, 75.0), (-28.0, -12.0, 12.0, 25.0), (-16.0, 20.0, 16.0, 47.0), (-27.0, 44.4, 38.0, 98.2)]
    for bx in KEEP:
        g.add(RL, bx); g.add(RH, bx)
    # own metal of each net (free for that net) and the source nodes
    src_nodes = {}
    for net, regs in nm.items():
        nodes = set()
        for l, ld in ((RL, LD["m4"]), (RH, LD["m5"])):
            r = regs[ld] & db.Region(W)
            for p in r.decompose_convex_to_region().each():
                b = p.bbox()
                box = (b.left / 1e3, b.bottom / 1e3, b.right / 1e3, b.top / 1e3)
                g.own_add(l, box, net)
                i0, i1 = g._span(box[0], box[2], 0.0, 0)                            # grid nodes inside the shape
                j0, j1 = g._span(box[1], box[3], 0.0, 1)
                for i in range(i0, i1 + 1):
                    for j in range(j0, j1 + 1):
                        nodes.add((i, j, 0 if l == RL else 1))
        src_nodes[net] = nodes
    def snap_pin(net, px, py):
        """Metal5 stub from a pin pad to its grid node (registered as the net's own metal); returns the node"""
        i, j = g.ij(px, py)
        gx, gy = g.xy(i, j)
        d.hw("m5", px, gx, py, 0.8, net); d.vw("m5", gx, py, gy, 0.8, net)
        g.own_add(RH, (min(px, gx) - 0.4, min(py, gy) - 0.4, max(px, gx) + 0.4, max(py, gy) + 0.4), net)
        return (i, j, 1)

    # INF (TRKSEN -> TRKDAC) first; supplies: the nearest existing metal west of x -40 (not the PA / ANT ground riser
    # and vdd trunk further east)
    jobs = [("INF", "INF", (-90.0, 14.0, 60.0, 151.5)),
            ("VSS", "VSS", (-125.0, 50.0, -40.0, 151.0)), ("VDD", "VDD", (-125.0, 50.0, -40.0, 151.0))]
    src_nodes["INF"] = {snap_pin("INF", *tp["INF_SRC"])}
    rep["grid"] = {}
    for net, pin, win in jobs:
        px, py = tp[pin]
        i, j, _ = snap_pin(net, px, py)
        wi = (g.ij(win[0], win[1]) + g.ij(win[2], win[3]))
        wi = (max(0, wi[0]), max(0, wi[1]), min(g.nx - 1, wi[2]), min(g.ny - 1, wi[3]))
        src = [s for s in src_nodes[net] if wi[0] <= s[0] <= wi[2] and wi[1] <= s[1] <= wi[3]]
        assert src, (net, "no source nodes in the window")
        path = g.route(net, src, [(i, j, 1)], 0, wi)
        if path is None:
            raise RuntimeError(f"grid route failed: {net} -> {pin}")
        segs = []
        for a, b in zip(path, path[1:]):
            (xa, ya), (xb, yb) = g.xy(a[0], a[1]), g.xy(b[0], b[1])
            if a[2] == b[2]:
                l = "m5" if a[2] else "m4"
                w = g.W[RH] if a[2] else g.W[RL]
                if xa == xb:
                    d.vw(l, xa, ya, yb, w, net)
                else:
                    d.hw(l, xa, xb, ya, w, net)
                g.add(RH if a[2] else RL, (min(xa, xb) - w / 2, min(ya, yb) - w / 2, max(xa, xb) + w / 2, max(ya, yb) + w / 2), net)
            else:
                d.via("v4", xa, ya, net, pad=(0.6, 0.8))
            segs.append((round(xa, 3), round(ya, 3), a[2]))
        segs.append((round(g.xy(path[-1][0], path[-1][1])[0], 3), round(g.xy(path[-1][0], path[-1][1])[1], 3), path[-1][2]))
        length = sum(abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(segs, segs[1:]))
        rep["grid"][net] = {"pin": (px, py), "start": segs[0], "length_um": round(length, 1), "path": segs}
        print(f"{net:8s} -> TRKDAC {pin}: {len(path)} nodes, {length:.1f} um, from {segs[0]}")


if __name__ == "__main__":
    main()
