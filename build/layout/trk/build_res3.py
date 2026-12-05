#!/usr/bin/env python3
"""DACR3 + VTN3: the DAC gain resistors made larger so resistor mismatch cannot push the modulation index out of
0.45 .. 0.55 (user 2026-12-04: "TT27 failing is not good though. That needs to be fixed").  The mismatch Monte Carlo
(sim/signoff/dacmm*.py) put ~80 % of the gain spread on three small 1 um wide ppolyf_u_1k strips:
    VTN  RVT_0  VTUNE -> VSS  1 x 4 um        -> 2.6 x 10.875 um   (7.1 x the area)
    VTN  RVT_1  VDD -> VTUNE  1 x 6.65 um     -> 1.6 x 10.865 um   (2.6 x)
    DACR RM     M -> VSS      2 x (1 x 3.2 um) in parallel -> one 6.2 x 10.545 um strip   (10.2 x)
Every resistance stays the same with the PDK model (R = (1000 L + 2 x 85.45 x 1 um) / (W - 2 x 0.0148 um)), so the
nominal circuit does not change.  Mismatch sigma ~ 1 / sqrt(W L).
Space: VTN3's two wide rows grow DOWN into the empty area below VTN (rows 2..6, the landings, the VTUNE link and CT stay
where they are); DACR3's column B moves down one row pitch (2.6 um) so the wide RM row fits under the same top, so the
landings stay where they are.  Writes OUT/DACR3.{gds,spice,json} and OUT/VTN3.{gds,spice,json} and compares with the
cells they replace.        python3 build_res3.py      (OUT = $TRK_OUT, default layout/trk/out_res3)"""
import json
import os
import sys
import klayout.db as db
HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.dirname(HERE)
sys.path.insert(0, L)
sys.path.insert(0, os.path.join(L, "dac"))
for _k, _v in (("FLOOR", "c2"), ("PFD_VARIANT", "ts"), ("LF_VARIANT", "c10"), ("PADFRAME", "ev2")):
    os.environ.setdefault(_k, _v)
import lm  # noqa: E402
import build_dac as BD  # noqa: E402
import pdkcells as P  # noqa: E402
from geom import Canvas, um  # noqa: E402

OUT = os.environ.get("TRK_OUT", os.path.join(HERE, "out_res3"))
REF2 = os.environ.get("TRK_REF2", os.path.join(HERE, "out_ev2"))          # DACR2 being replaced
os.makedirs(OUT, exist_ok=True)


def r1k(w, l):
    """ppolyf_u_1k resistance (ohm) at the nominal sheet, sm141064.ngspice model"""
    return (1000.0 * l + 2 * 85.45) / (w - 2 * 0.0148)


def l_for(r, w):
    return round((r * (w - 2 * 0.0148) - 2 * 85.45) / 1000.0 / 0.005) * 0.005


# new sizes (same resistance)
W_X345, L_X345 = 2.6, l_for(r1k(1.0, 4.0), 2.6)
W_X293, L_X293 = 1.6, l_for(r1k(1.0, 6.65), 1.6)
W_RM, L_RM = 6.2, l_for(r1k(1.0, 3.2) / 2, 6.2)


class RArrayW(BD.RArray):
    """BD.RArray with a width and a bottom y per row (rows still 1.6 um apart at least)"""

    def __init__(self, cv, rows, ys, ws, x0, name, used_gaps, wide=()):
        self.cv, self.rows, self.x0, self.name = cv, rows, x0, name
        self.ys, self.ws = list(ys), list(ws)
        self.y0 = self.ys[0]
        self.wide = set(wide)
        self.used_gaps = used_gaps
        for r in range(len(rows) - 1):
            assert self.ys[r + 1] - (self.ys[r] + self.ws[r]) >= 1.6 - 1e-9, (name, r)
        self.ends = {}
        for r, (ln, wn, en) in enumerate(rows):
            y, w = self.ys[r], self.ws[r]
            cell = P.ppoly_hr(cv.ly, w, ln)
            cv.c.insert(db.CellInstArray(cell.cell_index(), db.Trans(0, False, um(x0), um(y))))
            yc = y + w / 2
            self.ends.setdefault(wn, []).append(("W", r, x0 - 0.46, yc))
            self.ends.setdefault(en, []).append(("E", r, x0 + ln + 0.46, yc))
        self.lmax = max(ln for ln, _, _ in rows)
        self.ytop = self.ys[-1] + self.ws[-1]
        self.spine, self.span = {}, {}
        self.nside = {"W": 0, "E": 0}
        self.off = {"W": 0.0, "E": 0.0}
        self.spice = [f"X{name}_{r} {wn} {en} VSS ppolyf_u_1k r_width={self.ws[r]:g}u r_length={ln:g}u"
                      for r, (ln, wn, en) in enumerate(rows)]

    def gap_y(self, r):
        return (self.ys[r] + self.ws[r] + self.ys[r + 1]) / 2

    def tie_body(self, vss_land=None):
        cv = self.cv
        x = self.x0 - 1.55
        y0, y1 = self.ys[0] + self.ws[0] / 2, self.ys[-1] + self.ws[-1] / 2
        cv.rect("m1", x - 0.19, y0 - 0.19, x + 0.19, y1 + 0.19)
        xs = self.spine_x("VSS", "W")
        r = next(r for r in range(len(self.rows) - 1) if round(self.gap_y(r), 3) not in self.used_gaps)
        yg = self.gap_y(r)
        self.used_gaps.add(round(yg, 3))
        cv.rect("m1", x - 0.19, yg - 0.19, x + 0.19, yg + 0.19)
        cv.pad("v1", x, yg, 0.26); cv.pad("m2", x, yg)
        cv.hline("m2", x, xs, yg, w=0.28)
        cv.pad("v2", xs, yg, 0.26); cv.pad("m2", xs, yg); cv.pad("m3", xs, yg)
        self.extend("VSS", "W", yg)
        return xs


def build_dacr3(ly):
    """build_dacr2 with column B one pitch lower and its two RM rows replaced by one wide row under the same top"""
    c = ly.create_cell("DACR3")
    cv = Canvas(ly, c)
    U, U2 = 20.0, 19.0
    A = [(U, "DT", "XT"), (U2, "N0", "XT"),
         (U2, "N0", "X0"), (U, "D0", "X0"), (U, "N0", "N1"),
         (U2, "X1", "N1"), (U, "X1", "D1"), (U, "N2", "N1"),
         (U2, "N2", "X2"), (U, "D2", "X2"), (U, "N2", "N3"),
         (U2, "X3", "N3"), (U, "X3", "D3"), (U, "N4", "N3")]
    B = [(U2, "N4", "X4"), (U, "D4", "X4"), (U, "N4", "N5"),
         (U2, "X5", "N5"), (U, "X5", "D5"), (U, "N6", "N5"),
         (U2, "N6", "X6"), (U, "D6", "X6"), (U, "N6", "N7"),
         (U2, "X7", "N7"), (U, "X7", "D7"),
         (19.0, "RA", "N7"), (19.0, "RA", "M"),
         (L_RM, "VSS", "M")]
    top_b = 14 * BD.PITCH + BD.RW                          # DACR2's column B top (15 rows from y 0): 37.4
    ysb = [-BD.PITCH + r * BD.PITCH for r in range(13)] + [top_b - W_RM]
    wsb = [BD.RW] * 13 + [W_RM]
    gaps = set()
    ext = ["DT"] + [f"D{i}" for i in range(8)]
    a = BD.RArray(cv, A, 8.4, 0.0, "RDA", gaps, wide=ext + ["VSS"])
    a.connect(keep=ext + ["N4"])
    xb0 = a.x0 + a.lmax + 1.4 + a.off["E"] + 3.0 + 2.4 + 12.0
    b = RArrayW(cv, B, ysb, wsb, xb0, "RDB", gaps, wide=ext + ["M", "VSS"])
    assert abs(b.ytop - top_b) < 1e-9
    b.connect(keep=ext + ["N4", "M", "VSS"])
    r = next(r for r in range(len(A) - 1) if round(a.gap_y(r), 3) not in gaps)
    yg = a.gap_y(r)
    gaps.add(round(yg, 3))
    xa, xb = a.spine[("N4", "W")], b.spine[("N4", "W")]
    cv.hline("m4", xa, xb, yg, w=0.28)
    for xs in (xa, xb):
        cv.pad("m3", xs, yg); cv.pad("v3", xs, yg, 0.26); cv.pad("m4", xs, yg)
    a.extend("N4", "W", yg); b.extend("N4", "W", yg)
    a.tie_body(); b.tie_body()
    land = {}
    ytop = max(a.ytop, b.ytop) + 1.4
    side = {n: s for (n, s) in list(a.spine) + list(b.spine)}
    BD.land_all(a, [n for n in ext if (n, "W") in a.spine or (n, "E") in a.spine], side, ytop, cv, land, rows=1)
    la = {}
    BD.land_all(a, ["VSS"], side, ytop, cv, la, rows=1)
    land["VSS_A"] = la["VSS"]
    BD.land_all(b, [n for n in ext + ["M", "VSS"] if (n, "W") in b.spine or (n, "E") in b.spine], side, ytop, cv, land,
                rows=1)
    a.draw_spines(); b.draw_spines()
    return c, a.spice + b.spice, land


def build_vtn3(ly):
    """BD.build_vtn with rows 0 / 1 wide and below row 2 (rows 2..6 at VTN's y, so ytop, the landings and CT stay)"""
    c = ly.create_cell("VTN3")
    cv = Canvas(ly, c)
    LRC = 11.23
    rows = [(L_X345, "VSS", "VTUNE"), (L_X293, "VDD", "VTUNE"), (LRC, "RC1", "VTUNE"), (LRC, "RC1", "RC2"),
            (LRC, "RC3", "RC2"), (LRC, "RC3", "RC4"), (LRC, "M", "RC4")]
    y2 = 0.6 + 2 * BD.PITCH                                # row 2 of VTN: 5.8
    ws = [W_X345, W_X293] + [BD.RW] * 5
    y1 = y2 - 1.6 - W_X293
    y0 = y1 - 1.6 - W_X345
    ys = [y0, y1] + [y2 + k * BD.PITCH for k in range(5)]
    r = RArrayW(cv, rows, ys, ws, 19.4, "RVT", set(), wide=["VSS", "VDD", "M"])
    assert abs(r.ytop - (0.6 + 6 * BD.PITCH + BD.RW)) < 1e-9 and r.lmax == LRC
    r.connect(keep=["VSS", "VDD", "M", "VTUNE"])
    r.tie_body()
    xv = r.spine[("VTUNE", "E")]
    land = {}
    side = {n: s_ for (n, s_) in r.spine}
    yl = r.ytop + 1.4
    LC, WC = 13.0, 21.0
    mc = P.moscap(ly, LC, WC)
    mb = mc.dbbox()
    cx, cy = 20.9, yl + 1.0 - mb.bottom
    c.insert(db.CellInstArray(mc.cell_index(), db.Trans(0, False, um(cx), um(cy))))
    gx, gy = cx + (mb.left + mb.right) / 2, cy + mb.top - 0.19
    cv.pad("v1", gx, gy, 0.26); cv.pad("m2", gx, gy)
    cv.hline("m2", gx, xv, gy, w=0.28)
    cv.pad("v2", xv, gy, 0.26); cv.pad("m2", xv, gy); cv.pad("m3", xv, gy)
    r.extend("VTUNE", "E", gy)
    sx, sy = cx + mb.left + 0.45, cy + mb.bottom + 0.30
    xs_vss = r.spine[("VSS", "W")]
    cv.pad("v1", sx, sy, 0.26); cv.pad("m2", sx, sy)
    cv.hline("m2", sx, xs_vss, sy, w=0.28)
    cv.pad("v2", xs_vss, sy, 0.26); cv.pad("m2", xs_vss, sy); cv.pad("m3", xs_vss, sy)
    r.extend("VSS", "W", sy)
    BD.land_all(r, ["M", "VDD", "VSS"], side, yl, cv, land, rows=1)
    yp = 3.6
    cv.pad("m3", xv, yp); cv.pad("v3", xv, yp, 0.26); cv.pad("m4", xv, yp); cv.pad("v4", xv, yp, 0.26)
    cv.pad("m5", xv, yp, 0.80 if lm.LM5 else 0.40)
    cv.hline("m5", 8.38, xv, yp, w=0.50 if lm.LM5 else 0.40)
    r.extend("VTUNE", "E", yp)
    land["VTUNE_M5"] = (8.38, yp)
    r.draw_spines()
    spice = r.spice + [f"XCT VTUNE VSS cap_nmos_03v3 c_length={LC:g}u c_width={WC:g}u"]
    return c, spice, land


def finish(ly, c, land):
    c.flatten(True)
    for li in ly.layer_indexes():                          # pcell labels must not name nets
        for s in list(c.shapes(li).each()):
            if s.is_text():
                c.shapes(li).erase(s)
    cv = Canvas(ly, c)
    for net, (x, y) in land.items():
        if net == "VTUNE_M5":
            cv.label("m5t", "VTUNE", x, y)
        else:
            cv.label("m5t", "VSS" if net == "VSS_A" else net, x, y)


def xor_report(new, ref_path, ref_name):
    l0 = db.Layout(); l0.read(ref_path)
    c0 = l0.cell(ref_name)
    ly = new.layout()
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        if info.datatype == 10:
            continue
        j = l0.find_layer(info.layer, info.datatype)
        r0 = db.Region(c0.begin_shapes_rec(j)) if j is not None else db.Region()
        r1 = db.Region(new.begin_shapes_rec(li))
        x = (r0 ^ r1).merged()
        if x.count():
            bb = x.bbox()
            print(f"  layer {info.layer}/{info.datatype}: differs in {bb.left / 1e3:.2f},{bb.bottom / 1e3:.2f} .. "
                  f"{bb.right / 1e3:.2f},{bb.top / 1e3:.2f}")


def main():
    print(f"RVT_0 {W_X345} x {L_X345} um {r1k(W_X345, L_X345):.1f} ohm (was {r1k(1, 4):.1f}, area x {W_X345 * L_X345 / 4:.2f})")
    print(f"RVT_1 {W_X293} x {L_X293} um {r1k(W_X293, L_X293):.1f} ohm (was {r1k(1, 6.65):.1f}, area x {W_X293 * L_X293 / 6.65:.2f})")
    print(f"RM    {W_RM} x {L_RM} um {r1k(W_RM, L_RM):.1f} ohm (was 2 x {r1k(1, 3.2):.1f} in parallel = {r1k(1, 3.2) / 2:.1f}, "
          f"area x {W_RM * L_RM / 6.4:.2f})")
    res = {}
    for fn, ports, ref in ((build_dacr3, "DT D0 D1 D2 D3 D4 D5 D6 D7 M VSS", (os.path.join(REF2, "DACR2.gds"), "DACR2")),
                           (build_vtn3, "M VDD VSS VTUNE", (os.path.join(lm.OUT, "dac", "vtn.gds"), "VTN"))):
        ly = db.Layout(); ly.dbu = 0.001
        c, sp, land = fn(ly)
        finish(ly, c, land)
        ly.cleanup()
        for cc in list(ly.each_cell()):
            if cc.name != c.name:
                ly.delete_cell(cc.cell_index())
        ly.write(os.path.join(OUT, f"{c.name}.gds"))
        open(os.path.join(OUT, f"{c.name}.spice"), "w", newline="\n").write(
            f"* {c.name} (layout/trk/build_res3.py)\n.subckt {c.name} {ports}\n" + "\n".join(sp) + f"\n.ends {c.name}\n")
        b = c.dbbox()
        json.dump({"land": land, "bbox": [round(b.left, 3), round(b.bottom, 3), round(b.right, 3), round(b.top, 3)]},
                  open(os.path.join(OUT, f"{c.name}.json"), "w"), indent=1)
        if c.name == "DACR3":
            old = json.load(open(os.path.join(REF2, "DACR2.json")))
        else:
            old = json.load(open(os.path.join(lm.OUT, "dac", "dac_cells.json")))["VTN"]
        same = {k: tuple(v) for k, v in old["land"].items()} == {k: tuple(v) for k, v in land.items()}
        res[c.name] = same
        print(f"{c.name}: bbox {b} (old {old['bbox']}); landings identical to {ref[1]}: {same}")
        xor_report(c, *ref)
    assert all(res.values()), res


if __name__ == "__main__":
    main()
