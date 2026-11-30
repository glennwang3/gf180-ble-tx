#!/usr/bin/env python3
"""DECAP_100P: vdd - vss decoupling capacitor for the PA driver chain (2026-11-30, user: "Add 100 pF"), the loop filter's
MIM-over-MOS stack (build_lf.py) with low-resistance metal:

  MOS  NR rows of NU abutted cap_nmos_03v3 units (gate = VDD: M2 gate buses, via2 to the M3 strips every ~3 um;
       S/D + taps = VSS: M1 bars to M1 edge rails)
  MIM  K x 2 MIM-B plates above them (each <= 28.7 um wide with its own bottom plate, MIMTM.11): bottom plate (M4) = VDD
       (tabs in the row gap, via3 down to M3), top plate (M5) = VSS
  VDD  M3 strips (one per plate column) joined by a strap in the row gap and by the top header; VSS: M5 top plates joined
       by wide straps + M5 edge columns over M4 islands (via4) and M1 - M4 stacks on the edge rails
Writes lm5/DECAP_100P.gds / .spice (subckt DECAP_100P VDD VSS).
"""
import os
import klayout.db as db
from geom import Canvas
import pdkcells as P
from acell import boxes, snap
import build_lf as B
import lm

HERE = lm.OUT
NAME = "DECAP_100P"
NU, NR = 26, 5
LC, WC = 6.0, 20.4
GAPC, INS, K, GY = 3.0, 1.6, 6, 5.0


def build(ly):
    top = ly.create_cell(NAME)
    cv = Canvas(ly, top)
    c, u, gp = B.unit_geom(ly, LC, WC)
    pitch = snap(u[2] - u[0] - 1.0)
    rowp = snap(WC + (gp[3] - WC) + (-u[1]) + 1.45)
    Wb = snap((NU - 1) * pitch + (u[2] - u[0]))
    y0 = -u[1] + 0.95
    rows = [B.mos_row(cv, c, u, gp, 0.0, y0 + r * rowp, NU) for r in range(NR)]
    Hb = snap(rows[-1][0] + 0.8)
    wf = snap((Wb - 2 * INS - (K - 1) * GAPC) / K, 0.01)
    hf = snap((Hb - 2 * INS - GY) / 2, 0.01)
    assert wf <= 28.7, wf
    fx = [snap(INS + i * (wf + GAPC)) for i in range(K)]
    fy = [INS, snap(INS + hf + GY)]
    mcell = P.mim(ly, wf, hf)
    for x in fx:
        for y in fy:
            cv.place(mcell, x, y)
    # ---- VDD: bottom-plate tabs + via3 in the row gap, M3 strap, one M3 strip per plate column (1.2 um apart)
    for x in fx:
        cv.rect("m4", x - 0.6, fy[0] + hf + 0.6, x + wf + 0.6, fy[0] + hf + 2.1)
        cv.rect("m4", x - 0.6, fy[1] - 2.1, x + wf + 0.6, fy[1] - 0.6)
        for k in range(int((wf - 0.6) / 0.9)):
            xx = x + 0.4 + k * 0.9
            cv.pad("v3", xx, fy[0] + hf + 1.35, 0.26)
            cv.pad("v3", xx, fy[1] - 1.35, 0.26)
    cv.rect("m3", 0.0, fy[0] + hf + 0.9, Wb, fy[1] - 0.9)
    strips = [(snap(x - 0.9), snap(x + wf + 0.9)) for x in fx]
    for a, b in strips:
        cv.rect("m3", a, 0.3, b, Hb + 1.2)                          # the top 1.5 um joins the header drawn at the top level
    for yg, ybar, (xa, xb), gx in rows:
        cv.hline("m2", gx[0], gx[-1], yg, w=0.40)
        for a, b in strips:
            n = int((b - a - 1.2) / 3.0)
            for k in range(n + 1):
                x = snap(a + 0.6 + k * (b - a - 1.2) / n)
                if gx[0] <= x <= gx[-1]:
                    cv.via(x, yg, "m2", "m3")
    # ---- VSS: U bars -> M1 edge rails -> M4 islands -> M5 edge columns; plates joined by wide M5 straps
    xl, xr = -1.6, snap(Wb + 1.6)
    for yg, ybar, (xa, xb), gx in rows:
        cv.hline("m1", xl, xr, ybar, w=0.60)
    for x in (xl, xr):
        cv.rect("m1", x - 0.3, 0.0, x + 0.3, Hb)
        for yg, ybar, _, _ in rows:
            for dy in (0.0, 0.8, 1.6):
                cv.via(x, snap(ybar + dy), "m1", "m4")
        cv.rect("m4", x - 0.5, 0.3, x + 0.5, Hb - 0.3)
        for k in range(int((Hb - 1.2) / 0.8)):
            cv.pad("v4", x, snap(0.9 + k * 0.8), 0.26)
    cv.rect("m5", xl - 0.5, 0.3, INS + 1.0, Hb - 0.3)
    cv.rect("m5", Wb - INS - 1.0, 0.3, xr + 0.5, Hb - 0.3)
    for y in fy:
        for f in (0.12, 0.37, 0.63, 0.88):
            yy = snap(y + f * hf)
            cv.rect("m5", xl - 0.5, yy - 3.0, xr + 0.5, yy + 3.0)
    # plate rows joined to each other along the columns
    for x in fx:
        cv.rect("m5", x + 2.0, fy[0] + hf - 1.0, x + wf - 2.0, fy[1] + 1.0)
    cv.label("m5t", "VSS", xl, Hb / 2)
    cv.label("m3t", "VDD", strips[0][0] + 2.0, 1.0)
    b = top.dbbox()
    nmos = NR * NU
    cmos = nmos * LC * WC * 3.983e-3
    cmim = 2 * K * (1.99e-3 * wf * hf + 0.2383e-3 * 2 * (wf + hf))
    print(f"{NAME}: bbox {b.left:.2f},{b.bottom:.2f} .. {b.right:.2f},{b.top:.2f} ({b.width():.1f} x {b.height():.1f} um); "
          f"{2 * K} plates {wf} x {hf}; {cmim:.1f} pF (MIM) + {cmos:.1f} pF (MOS at 3.3 V) = {cmim + cmos:.1f} pF")
    return top, dict(nmos=nmos, wp=wf, hp=hf, nplates=2 * K, Hb=Hb, Wb=Wb, xl=xl, xr=xr, fx=fx, strips=strips)


def netlist(info):
    L = [f".subckt {NAME} VDD VSS"]
    L += [f"XCM{i} VSS VDD {lm.MIMDEV} c_width={info['wp']:g}u c_length={info['hp']:g}u" for i in range(info["nplates"])]
    L += [f"XCN{i} VDD VSS cap_nmos_03v3 c_width={WC:g}u c_length={LC:g}u" for i in range(info["nmos"])]
    L.append(f".ends {NAME}")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    ly = db.Layout(); ly.dbu = 0.001
    top, info = build(ly)
    for cc in list(ly.top_cells()):
        if cc.cell_index() != top.cell_index():
            ly.delete_cell(cc.cell_index())
    ly.write(os.path.join(HERE, NAME + ".gds"))
    open(os.path.join(HERE, NAME + ".spice"), "w", newline="\n").write(netlist(info))
    import json
    json.dump({k: v for k, v in info.items()}, open(os.path.join(HERE, NAME + ".json"), "w"))
