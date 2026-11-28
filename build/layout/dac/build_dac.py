#!/usr/bin/env python3
"""
E03 analog cells for full 8-pin operation (2026-11-28).  Writes dac_cells.gds + dac_cells.spice + dac_cells.json.

  DACR  R-2R ladder of the VTUNE DAC + attenuator stage 1 (driven by e03_glue_a's inv_4 outputs D0..D7, DT)
              ladder: unit R = one 1 x 20 um ppolyf_u_1k segment (20.75 kOhm), each 2R leg = 20 + 19 um (the inv_4
              on-resistance, ~1 kOhm, makes up the missing um), node N7 = ladder output (127 - fine_code) / 256 * VDD
              stage 1: N7 -> RA (2 x 19 um) -> M -> RM (2 x 2 um in parallel, 1.1 kOhm) -> VSS   (x 1/55)
  VTN   attenuator stage 2 + VTUNE bias, next to the VCO:
              M -> RC (3 x 18.8 um, 58.5 kOhm) -> VTUNE;  VDD -> R1 (6.65 um) -> VTUNE;  VTUNE -> R2 (4.0 um) -> VSS
              CT = cap_nmos_03v3 14 x 22 um (~1.2 pF) VTUNE -> VSS
              VTUNE ~1.20 V, 10.4 uV per code at TT (2 kHz / LSB with the TT VTUNE gain, ~196 MHz/V)
  VCR   v_ctrl pad isolation: VCTRL -> 5 x 19.27 um (100 kOhm) -> V_CTRL_PAD

Every resistor row is a PDK ppolyf_u_1k pcell (1 um wide), placed with its poly running in x.  Row ends are joined
by M1 jumpers when a net has just two ends on neighbouring rows; otherwise each end gets a via1 + M2 stub to a
per-net M3 spine beside the array, and nets with ends on both sides are joined by an M4 line in a row gap.  Nets that
leave the cell end in a MetalTop landing (0.8 um pad) above the array (positions in dac_cells.json, cell frame).
"""
import json
import os
import sys
import klayout.db as db
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from geom import Canvas, um  # noqa: E402
import pdkcells as P  # noqa: E402
import lm  # noqa: E402
# 5LM (lm.LM5, default; 2026-11-28): the landings are Metal5 (the 11 kA top metal) instead of MetalTop, the VTUNE link
# to the VCO ring is a 0.5 um Metal5 wire (MT.1 >= 0.44 um); outputs in layout/lm5/dac/
OUTD = os.path.join(lm.OUT, "dac") if lm.LM5 else HERE
os.makedirs(OUTD, exist_ok=True)
TOPL = "m5" if lm.LM5 else "mt"

PITCH, RW = 2.6, 1.0
SP = 1.0                      # spine pitch


class RArray:
    def __init__(self, cv, rows, x0, y0, name, used_gaps, wide=()):
        self.cv, self.rows, self.x0, self.y0, self.name = cv, rows, x0, y0, name
        self.wide = set(wide)          # nets that end in a MetalTop landing: 2.4 um spine slot (router clearance)
        self.used_gaps = used_gaps
        ly = cv.ly
        self.ends = {}
        for r, (L, wn, en) in enumerate(rows):
            y = y0 + r * PITCH
            cell = P.ppoly_hr(ly, RW, L)
            cv.c.insert(db.CellInstArray(cell.cell_index(), db.Trans(0, False, um(x0), um(y))))
            yc = y + RW / 2
            self.ends.setdefault(wn, []).append(("W", r, x0 - 0.46, yc))
            self.ends.setdefault(en, []).append(("E", r, x0 + L + 0.46, yc))
        self.lmax = max(L for L, _, _ in rows)
        self.ytop = y0 + (len(rows) - 1) * PITCH + RW
        self.spine = {}            # (net, side) -> x
        self.span = {}             # (net, side) -> [ylo, yhi]
        self.nside = {"W": 0, "E": 0}
        self.off = {"W": 0.0, "E": 0.0}
        self.spice = [f"X{name}_{r} {wn} {en} VSS ppolyf_u_1k r_width={RW:g}u r_length={L:g}u"
                      for r, (L, wn, en) in enumerate(rows)]

    def gap_y(self, r):
        return self.y0 + r * PITCH + RW + (PITCH - RW) / 2

    def spine_x(self, net, side):
        k = (net, side)
        if k not in self.spine:
            self.nside[side] += 1
            pitch = 2.4 if net in self.wide else SP
            if self.off[side] > 0:
                self.off[side] += pitch if net in self.wide else SP
            o = self.off[side]
            self.spine[k] = (self.x0 - 2.4 - o) if side == "W" else (self.x0 + self.lmax + 1.4 + o)
            if net in self.wide:
                self.off[side] += 1.4                   # keep the next slot 2.4 um away
            if self.off[side] == 0:
                self.off[side] = 1e-9
            self.span[k] = [1e9, -1e9]
        return self.spine[k]

    def extend(self, net, side, y):
        s = self.span[(net, side)]
        s[0], s[1] = min(s[0], y), max(s[1], y)

    def connect(self, keep=()):
        """keep: nets that must get a spine even with a jumper-able pair (they leave the array)"""
        cv = self.cv
        for net, eps in self.ends.items():
            sides = sorted({e[0] for e in eps})
            if len(eps) == 2 and len(sides) == 1 and abs(eps[0][1] - eps[1][1]) == 1 and net not in keep:
                (_, _, xa, ya), (_, _, xb, yb) = eps
                if abs(xa - xb) < 1e-6:
                    cv.rect("m1", xa - 0.19, min(ya, yb) - 0.19, xa + 0.19, max(ya, yb) + 0.19)
                else:                       # rows of different length: L-jumper on the outer end's column
                    if (sides[0] == "E") == (xa > xb):
                        (xa, ya), (xb, yb) = (xb, yb), (xa, ya)
                    # (xb, yb) = outer end: vertical there, horizontal at the inner end's row
                    cv.rect("m1", xb - 0.19, min(ya, yb) - 0.19, xb + 0.19, max(ya, yb) + 0.19)
                    cv.rect("m1", min(xa, xb) - 0.19, ya - 0.19, max(xa, xb) + 0.19, ya + 0.19)
                continue
            assert len(eps) > 1 or net in keep, (self.name, net)
            for side in sides:
                xs = self.spine_x(net, side)
                for e in eps:
                    if e[0] != side:
                        continue
                    _, _, x, y = e
                    cv.pad("v1", x, y, 0.26); cv.pad("m2", x, y)
                    cv.hline("m2", x, xs, y, w=0.28)
                    cv.pad("v2", xs, y, 0.26); cv.pad("m2", xs, y); cv.pad("m3", xs, y)
                    self.extend(net, side, y)
            if len(sides) == 2:
                rows = [e[1] for e in eps]
                cand = sorted(range(len(self.rows) - 1), key=lambda r: abs(r - sum(rows) / len(rows)))
                r = next(r for r in cand if round(self.gap_y(r), 3) not in self.used_gaps)
                yg = self.gap_y(r)
                self.used_gaps.add(round(yg, 3))
                xw, xe = self.spine[(net, "W")], self.spine[(net, "E")]
                cv.hline("m4", xw, xe, yg, w=0.28)
                for xs in (xw, xe):
                    cv.pad("m3", xs, yg); cv.pad("v3", xs, yg, 0.26); cv.pad("m4", xs, yg)
                self.extend(net, "W", yg); self.extend(net, "E", yg)

    def tie_body(self, vss_land=None):
        """M1 rail through every segment's substrate tap (x0 - 1.55) -> M2 in a free row gap -> the VSS spine"""
        cv = self.cv
        x = self.x0 - 1.55
        y0, y1 = self.y0 + RW / 2, self.y0 + (len(self.rows) - 1) * PITCH + RW / 2
        cv.rect("m1", x - 0.19, y0 - 0.19, x + 0.19, y1 + 0.19)
        side = "W"
        xs = self.spine_x("VSS", side)
        r = next(r for r in range(len(self.rows) - 1) if round(self.gap_y(r), 3) not in self.used_gaps)
        yg = self.gap_y(r)
        self.used_gaps.add(round(yg, 3))
        cv.rect("m1", x - 0.19, yg - 0.19, x + 0.19, yg + 0.19)
        cv.pad("v1", x, yg, 0.26); cv.pad("m2", x, yg)
        cv.hline("m2", x, xs, yg, w=0.28)
        cv.pad("v2", xs, yg, 0.26); cv.pad("m2", xs, yg); cv.pad("m3", xs, yg)
        self.extend("VSS", side, yg)
        return xs

    def draw_spines(self):
        for (net, side), x in self.spine.items():
            y0, y1 = self.span[(net, side)]
            if y1 > y0:
                self.cv.vline("m3", x, y0, y1, w=0.28)


def landing(cv, x, y):
    """M3 spine end -> top-metal landing (0.8 um pad: MetalTop in 6LM, Metal5 in 5LM)"""
    cv.pad("m3", x, y); cv.pad("v3", x, y, 0.26); cv.pad("m4", x, y); cv.pad("v4", x, y, 0.26)
    if lm.LM5:
        cv.rect("m5", x - 0.4, y - 0.4, x + 0.4, y + 0.4)
        return
    cv.pad("m5", x, y); cv.pad("v5", x, y, 0.26); cv.rect("mt", x - 0.4, y - 0.4, x + 0.4, y + 0.4)


def land_all(arr, nets, side_of, y_base, cv, out, rows=3, dy=1.6):
    """spines of `nets` run up to staggered landing rows above the array; returns {net: (x, y)}"""
    items = sorted(((arr.spine[(n, side_of[n])], n) for n in nets))
    for k, (x, n) in enumerate(items):
        y = y_base + (k % rows) * dy
        arr.extend(n, side_of[n], y)
        landing(cv, x, y)
        out[n] = (round(x, 3), round(y, 3))


def build_dacr(ly):
    c = ly.create_cell("DACR")
    cv = Canvas(ly, c)
    U, U2 = 20.0, 19.0
    # column A: termination + bits 0..3 (series s3 ends on N4, west); column B: bits 4..7 + RA + RM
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
         (2.0, "VSS", "M"), (2.0, "VSS", "M")]
    gaps = set()
    ext = ["DT"] + [f"D{i}" for i in range(8)]
    a = RArray(cv, A, 8.4, 0.0, "RDA", gaps, wide=ext + ["VSS"])
    a.connect(keep=ext + ["N4"])
    # column B west spines start 2 um east of column A's east spines
    xb0 = a.x0 + a.lmax + 1.4 + a.off["E"] + 3.0 + 2.4 + 12.0
    b = RArray(cv, B, xb0, 0.0, "RDB", gaps, wide=ext + ["M", "VSS"])
    b.connect(keep=ext + ["N4", "M", "VSS"])
    # N4: column A west spine <-> column B west spine, M4 in a free gap of both columns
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
    land_all(a, [n for n in ext if (n, "W") in a.spine or (n, "E") in a.spine], side, ytop, cv, land, rows=1)
    la = {}
    land_all(a, ["VSS"], side, ytop, cv, la, rows=1)
    land["VSS_A"] = la["VSS"]
    land_all(b, [n for n in ext + ["M", "VSS"] if (n, "W") in b.spine or (n, "E") in b.spine], side, ytop, cv, land,
             rows=1)
    a.draw_spines(); b.draw_spines()
    return c, a.spice + b.spice, land


def build_vtn(ly):
    """drawn in TOP-LEVEL coordinates (instance at the origin).  Resistor rows x 19.4..30.6, y 0.6..17.6 (above the
    VDD_VCO MetalTop strap y -2.85..-0.65); west spines VSS / VDD / M at x 17.0 / 13.2 / 9.4 (VCO east edge 8.58),
    MetalTop landings in one row at y 19.0 (prescaler: x <= 19.82, y >= 21.62).  CT east of the prescaler (x >= 20.27)
    above the array, below the divider (y 45.4).  VTUNE: M5 link west to the VCO's VTUNE M5 rail (x 8.18..8.58)."""
    c = ly.create_cell("VTN")
    cv = Canvas(ly, c)
    LRC = 11.23                                            # 5 x 11.23 um = 58.6 kOhm
    rows = [(4.0, "VSS", "VTUNE"), (6.65, "VDD", "VTUNE"), (LRC, "RC1", "VTUNE"), (LRC, "RC1", "RC2"),
            (LRC, "RC3", "RC2"), (LRC, "RC3", "RC4"), (LRC, "M", "RC4")]
    r = RArray(cv, rows, 19.4, 0.6, "RVT", set(), wide=["VSS", "VDD", "M"])
    r.connect(keep=["VSS", "VDD", "M", "VTUNE"])
    r.tie_body()
    xv = r.spine[("VTUNE", "E")]
    land = {}
    side = {n: s_ for (n, s_) in r.spine}
    yl = r.ytop + 1.4
    LC, WC = 13.0, 21.0
    mc = P.moscap(ly, LC, WC)
    mb = mc.dbbox()
    cx, cy = 20.9, yl + 1.0 - mb.bottom                   # S/D U bottom 1.0 um above the landing row
    c.insert(db.CellInstArray(mc.cell_index(), db.Trans(0, False, um(cx), um(cy))))
    # gate: its M1 sticks out 0.57 um above the S/D U at the top; via1 there, M2 east to the VTUNE spine
    gx, gy = cx + (mb.left + mb.right) / 2, cy + mb.top - 0.19
    cv.pad("v1", gx, gy, 0.26); cv.pad("m2", gx, gy)
    cv.hline("m2", gx, xv, gy, w=0.28)
    cv.pad("v2", xv, gy, 0.26); cv.pad("m2", xv, gy); cv.pad("m3", xv, gy)
    r.extend("VTUNE", "E", gy)
    # S/D U (VSS): via1 on its bottom bar, M2 west to the VSS spine
    sx, sy = cx + mb.left + 0.45, cy + mb.bottom + 0.30
    xs_vss = r.spine[("VSS", "W")]
    cv.pad("v1", sx, sy, 0.26); cv.pad("m2", sx, sy)
    cv.hline("m2", sx, xs_vss, sy, w=0.28)
    cv.pad("v2", xs_vss, sy, 0.26); cv.pad("m2", xs_vss, sy); cv.pad("m3", xs_vss, sy)
    r.extend("VSS", "W", sy)
    land_all(r, ["M", "VDD", "VSS"], side, yl, cv, land, rows=1)
    # VTUNE: M5 from the spine (bottom row) west onto the VCO's east VTUNE rail
    yp = 3.6
    cv.pad("m3", xv, yp); cv.pad("v3", xv, yp, 0.26); cv.pad("m4", xv, yp); cv.pad("v4", xv, yp, 0.26)
    cv.pad("m5", xv, yp, 0.80 if lm.LM5 else 0.40)
    cv.hline("m5", 8.38, xv, yp, w=0.50 if lm.LM5 else 0.40)
    r.extend("VTUNE", "E", yp)
    land["VTUNE_M5"] = (8.38, yp)
    r.draw_spines()
    spice = r.spice + [f"XCT VTUNE VSS cap_nmos_03v3 c_length={LC:g}u c_width={WC:g}u"]
    return c, spice, land


def build_vcr(ly):
    c = ly.create_cell("VCR")
    cv = Canvas(ly, c)
    L = 19.27
    rows = [(L, "VCTRL", "a1"), (L, "a2", "a1"), (L, "a2", "a3"), (L, "a4", "a3"), (L, "a4", "V_CTRL_PAD")]
    r = RArray(cv, rows, 3.6 + 1.4, 0.0, "RVC", set(), wide=["VCTRL", "V_CTRL_PAD", "VSS"])
    r.connect(keep=["VCTRL", "V_CTRL_PAD"])
    r.tie_body()
    land = {}
    side = {n: s_ for (n, s_) in r.spine}
    land_all(r, ["VCTRL", "V_CTRL_PAD"], side, r.ytop + 1.4, cv, land, rows=1, dy=0)
    lv = {}
    land_all(r, ["VSS"], side, r.ytop + 1.4, cv, lv, rows=1)
    land["VSS"] = lv["VSS"]
    r.draw_spines()
    return c, r.spice, land


def main():
    ly = db.Layout(); ly.dbu = 0.001
    out = {}
    spice = []
    for fn, ports in ((build_dacr, "DT D0 D1 D2 D3 D4 D5 D6 D7 M VSS"), (build_vtn, "M VDD VSS VTUNE"),
                      (build_vcr, "VCTRL V_CTRL_PAD VSS")):
        c, sp, land = fn(ly)
        c.flatten(True)
        for li in ly.layer_indexes():                      # pcell labels must not name nets
            for s in list(c.shapes(li).each()):
                if s.is_text():
                    c.shapes(li).erase(s)
        cv = Canvas(ly, c)
        for net, (x, y) in land.items():
            if net == "VTUNE_M5":
                cv.label("m5t", "VTUNE", x, y)
            else:
                cv.label(TOPL + "t", net.split("_A")[0] if net == "VSS_A" else net, x, y)
        b = c.dbbox()
        out[c.name] = {"land": land, "bbox": [round(b.left, 3), round(b.bottom, 3), round(b.right, 3), round(b.top, 3)]}
        spice += [f".subckt {c.name} {ports}"] + sp + [f".ends {c.name}", ""]
        print(f"{c.name}: bbox {b}  landings {land}")
    ly.cleanup()
    for c in list(ly.each_cell()):
        if c.name not in out:
            ly.delete_cell(c.cell_index())
    ly.write(os.path.join(OUTD, "dac_cells.gds"))
    for name in out:                                   # one GDS per cell (build_top reads one cell per file)
        l2 = db.Layout(); l2.read(os.path.join(OUTD, "dac_cells.gds"))
        for c in list(l2.each_cell()):
            if c.name != name:
                l2.delete_cell(c.cell_index())
        l2.write(os.path.join(OUTD, name.lower() + ".gds"))
    open(os.path.join(OUTD, "dac_cells.spice"), "w", newline="\n").write(
        "* E03 analog cells (layout/dac/build_dac.py)\n" + "\n".join(spice) + "\n")
    json.dump(out, open(os.path.join(OUTD, "dac_cells.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
