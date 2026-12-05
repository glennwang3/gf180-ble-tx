#!/usr/bin/env python3
"""DACR4 + VTN4: the DAC gain resistors made larger WITHOUT changing how they move over process and temperature
(user 2026-12-04: "TT27 failing is not good though. That needs to be fixed").
build_res3.py made them single wide strips of the same resistance.  But in the PDK model the ppolyf_u_1k end
(contact) resistance, 85.45 ohm.um / W, does not follow the sheet corner (+-20 %) and has an 8x larger temperature
coefficient (tc1 -7.92e-3 against -9.39e-4), and its share of R is set by the strip LENGTH alone:
    share = 2 x 85.45 / (1000 L + 2 x 85.45)        RM 1 x 3.2 um 5.1 %, RVT_0 1 x 4 um 4.1 %; DACR3 / VTN3 strips ~1.6 %
so DACR3 / VTN3 moved the FF/-40 index from 0.480 to 0.467 (trkpex_res3).  Here every new resistor is a chain of
segments of the ORIGINAL length (same share, same corner behaviour), each segment as wide as the chain needs for the
same total resistance; the area grows by n^2 for n segments:
    VTN  RVT_0  VTUNE -> VSS  1 x 4 um                   -> 2 segments 1.97 x 4 um      (3.9 x the area)
    VTN  RVT_1  VDD -> VTUNE  1 x 6.65 um                -> unchanged (2 x 6.65 um segments do not fit VTN's row)
    DACR RM     M -> VSS      2 x (1 x 3.2 um) parallel  -> 3 segments 5.85 x 3.2 um   (8.8 x)
The segments of a chain sit side by side in one row: segment 1 is mirrored so its contact head faces segment 0's
(Metal1 jumper over the full head); segment 2 shares segment 1's substrate tap and is reached by a Metal2 bridge.
Rows, spines and landings as build_res3.py (DACR: column B one pitch lower; VTN: row 0 grows down).
    python3 build_res4.py      -> OUT/DACR4.{gds,spice,json}, OUT/VTN4.{gds,spice,json}   (OUT = $TRK_OUT, out_res4)"""
import json
import os
import sys
import klayout.db as db
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("TRK_OUT", os.path.join(HERE, "out_res4"))
sys.path.insert(0, HERE)
import build_res3 as B3  # noqa: E402
from build_res3 import BD, P, Canvas, um, lm  # noqa: E402

OUT = os.environ["TRK_OUT"]
os.makedirs(OUT, exist_ok=True)
GA, GB = 1.7, 3.1                  # body gap (HRES.3: poly2 resistors >= 0.4 um apart): contact heads facing (M1 jumper) / shared substrate tap (M2 bridge)


def r1k(w, l):
    return B3.r1k(w, l)


def w_for(r, n, l):
    """segment width (0.005 um grid) for n series segments of length l with total resistance r"""
    return round((n * (1000.0 * l + 2 * 85.45) / r + 2 * 0.0148) / 0.005) * 0.005


def span(n, l):
    return n * l + (GA if n >= 2 else 0.0) + (GB if n >= 3 else 0.0)


R_X345, R_RM = r1k(1.0, 4.0), r1k(1.0, 3.2) / 2
N_X345, L_X345 = 2, 4.0
W_X345 = w_for(R_X345, N_X345, L_X345)
N_RM, L_RM = 3, 3.2
W_RM = w_for(R_RM, N_RM, L_RM)


class RArraySeg(B3.RArrayW):
    """RArrayW whose rows in `segs` ({row: (n, l)}) are chains of n segments of length l (row span = span(n, l))"""

    def __init__(self, cv, rows, ys, ws, x0, name, used_gaps, wide=(), segs=None):
        segs = segs or {}
        plain = [(span(*segs[r]) if r in segs else ln, wn, en) for r, (ln, wn, en) in enumerate(rows)]
        self.cv, self.rows, self.x0, self.name = cv, plain, x0, name
        self.ys, self.ws = list(ys), list(ws)
        self.y0 = self.ys[0]
        self.wide = set(wide)
        self.used_gaps = used_gaps
        for r in range(len(rows) - 1):
            assert self.ys[r + 1] - (self.ys[r] + self.ws[r]) >= 1.6 - 1e-9, (name, r)
        self.ends, self.spice = {}, []
        for r, (ln, wn, en) in enumerate(plain):
            y, w = self.ys[r], self.ws[r]
            yc = y + w / 2
            if r not in segs:
                cell = P.ppoly_hr(cv.ly, w, ln)
                cv.c.insert(db.CellInstArray(cell.cell_index(), db.Trans(0, False, um(x0), um(y))))
                self.spice.append(f"X{name}_{r} {wn} {en} VSS ppolyf_u_1k r_width={w:g}u r_length={ln:g}u")
            else:
                n, l = segs[r]
                cell = P.ppoly_hr(cv.ly, w, l)
                xs = [x0, x0 + l + GA, x0 + 2 * l + GA + GB][:n]
                nets = [wn] + [f"{name}_{r}_j{k}" for k in range(1, n)] + [en]
                for k, xk in enumerate(xs):
                    if k == 1:              # mirrored about its own centre: tap on the east, heads unchanged
                        t = db.Trans(2, True, um(xk + l), um(y))
                    else:
                        t = db.Trans(0, False, um(xk), um(y))
                    cv.c.insert(db.CellInstArray(cell.cell_index(), t))
                    self.spice.append(f"X{name}_{r}_{k} {nets[k]} {nets[k + 1]} VSS ppolyf_u_1k r_width={w:g}u "
                                      f"r_length={l:g}u")
                # junction 0 -> 1: the two contact heads face each other; Metal1 over both, full head height
                cv.rect("m1", xs[0] + l + 0.27, y + 0.185, xs[1] - 0.27, y + w - 0.185)
                # the two cells' PPLUS (31/0, x .. L + 0.82) would end 0.06 um apart (PP.2 >= 0.4): one region
                cv.c.shapes(cv.ly.layer(31, 0)).insert(db.DBox(xs[0] + l + 0.80, y - 0.18, xs[1] - 0.80, y + w + 0.18))
                if n == 3:                  # junction 1 -> 2: over the shared tap in Metal2, vias along both heads
                    xa, xb = xs[1] + l + 0.46, xs[2] - 0.46
                    nv = max(1, int((w - 0.6) / 0.8) + 1)
                    yv = [y + 0.4 + (w - 0.8) * i / max(1, nv - 1) for i in range(nv)] if nv > 1 else [yc]
                    cv.rect("m2", xa - 0.2, y + 0.25, xb + 0.2, y + w - 0.25)
                    for yy in yv:
                        for xx in (xa, xb):
                            cv.pad("v1", xx, yy, 0.26)
            self.ends.setdefault(wn, []).append(("W", r, x0 - 0.46, yc))
            self.ends.setdefault(en, []).append(("E", r, x0 + ln + 0.46, yc))
        self.lmax = max(ln for ln, _, _ in plain)
        self.ytop = self.ys[-1] + self.ws[-1]
        self.spine, self.span = {}, {}
        self.nside = {"W": 0, "E": 0}
        self.off = {"W": 0.0, "E": 0.0}


def build_dacr4(ly):
    """build_dacr3 with the RM row as 3 segments of 3.2 um (column B still one pitch lower, same top)"""
    c = ly.create_cell("DACR4")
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
         (None, "VSS", "M")]
    top_b = 14 * BD.PITCH + BD.RW
    ysb = [-BD.PITCH + r * BD.PITCH for r in range(13)] + [top_b - W_RM]
    wsb = [BD.RW] * 13 + [W_RM]
    gaps = set()
    ext = ["DT"] + [f"D{i}" for i in range(8)]
    a = BD.RArray(cv, A, 8.4, 0.0, "RDA", gaps, wide=ext + ["VSS"])
    a.connect(keep=ext + ["N4"])
    xb0 = a.x0 + a.lmax + 1.4 + a.off["E"] + 3.0 + 2.4 + 12.0
    b = RArraySeg(cv, B, ysb, wsb, xb0, "RDB", gaps, wide=ext + ["M", "VSS"], segs={13: (N_RM, L_RM)})
    assert abs(b.ytop - top_b) < 1e-9 and b.lmax == U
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


def build_vtn4(ly):
    """build_vtn3 with row 0 = 2 segments of 4 um and row 1 = the original 1 x 6.65 um strip at its original y"""
    c = ly.create_cell("VTN4")
    cv = Canvas(ly, c)
    LRC = 11.23
    rows = [(None, "VSS", "VTUNE"), (6.65, "VDD", "VTUNE"), (LRC, "RC1", "VTUNE"), (LRC, "RC1", "RC2"),
            (LRC, "RC3", "RC2"), (LRC, "RC3", "RC4"), (LRC, "M", "RC4")]
    y2 = 0.6 + 2 * BD.PITCH
    ws = [W_X345, BD.RW] + [BD.RW] * 5
    y1 = 0.6 + BD.PITCH                                    # VTN's own row 1
    y0 = y1 - 1.6 - W_X345
    ys = [y0, y1] + [y2 + k * BD.PITCH for k in range(5)]
    r = RArraySeg(cv, rows, ys, ws, 19.4, "RVT", set(), wide=["VSS", "VDD", "M"], segs={0: (N_X345, L_X345)})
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


def main():
    print(f"RVT_0 {N_X345} x {W_X345} x {L_X345} um {N_X345 * r1k(W_X345, L_X345):.1f} ohm (was {R_X345:.1f}, area x "
          f"{N_X345 * W_X345 * L_X345 / 4:.2f}, end share {2 * 85.45 / (1000 * L_X345 + 2 * 85.45) * 100:.2f} %)")
    print(f"RM    {N_RM} x {W_RM} x {L_RM} um {N_RM * r1k(W_RM, L_RM):.1f} ohm (was {R_RM:.1f}, area x "
          f"{N_RM * W_RM * L_RM / 6.4:.2f}, end share {2 * 85.45 / (1000 * L_RM + 2 * 85.45) * 100:.2f} %)")
    res = {}
    for fn, ports, ref, oldj in ((build_dacr4, "DT D0 D1 D2 D3 D4 D5 D6 D7 M VSS",
                                  (os.path.join(B3.REF2, "DACR2.gds"), "DACR2"), os.path.join(B3.REF2, "DACR2.json")),
                                 (build_vtn4, "M VDD VSS VTUNE", (os.path.join(lm.OUT, "dac", "vtn.gds"), "VTN"), None)):
        ly = db.Layout(); ly.dbu = 0.001
        c, sp, land = fn(ly)
        B3.finish(ly, c, land)
        ly.cleanup()
        for cc in list(ly.each_cell()):
            if cc.name != c.name:
                ly.delete_cell(cc.cell_index())
        ly.write(os.path.join(OUT, f"{c.name}.gds"))
        open(os.path.join(OUT, f"{c.name}.spice"), "w", newline="\n").write(
            f"* {c.name} (layout/trk/build_res4.py)\n.subckt {c.name} {ports}\n" + "\n".join(sp) + f"\n.ends {c.name}\n")
        b = c.dbbox()
        json.dump({"land": land, "bbox": [round(b.left, 3), round(b.bottom, 3), round(b.right, 3), round(b.top, 3)]},
                  open(os.path.join(OUT, f"{c.name}.json"), "w"), indent=1)
        old = json.load(open(oldj)) if oldj else json.load(open(os.path.join(lm.OUT, "dac", "dac_cells.json")))["VTN"]
        same = {k: tuple(v) for k, v in old["land"].items()} == {k: tuple(v) for k, v in land.items()}
        res[c.name] = same
        print(f"{c.name}: bbox {b} (old {old['bbox']}); landings identical to {ref[1]}: {same}")
        B3.xor_report(c, *ref)
    assert all(res.values()), res


if __name__ == "__main__":
    main()
