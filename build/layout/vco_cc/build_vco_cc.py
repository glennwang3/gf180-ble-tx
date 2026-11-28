#!/usr/bin/env python3
"""
CORE_CLK fix (user-approved 2026-11-28, "yes, apply it"): AC-coupled, self-biased CORE_CLK inverter in the VCO cell.

Source (read only): ../vco_lc/Differential_VCO_LC.gds (cell Differential_VCO_LC, flat)
Writes:             Differential_VCO_LC.gds (same cell name, same ports) + ref_cc.spice (LVS reference)

Change (study: sim/tx_tt/ccfix.py FIX=ac, part 30):
  * the inverter-input M1 (gate column of X2 / X20 at x -6.445..-6.215) is cut from the diff-buffer output bar
    (a_n2218_3378, x -5.60..-3.945): the gate column becomes the new net CCIN.
  * series MIM-B 6 x 6 um: bottom plate (M5) = buffer output, top plate (MT) = CCIN.
  * feedback resistor CORE_CLK -> CCIN: 4 x ppolyf_u_1k 1 x 9 um in series (~40 kOhm), body = substrate.
  Everything new sits west of the inverter (x -24.8 .. -11.95, y 14.3 .. 23.9); the area is free on all layers at the
  top level (layout/vco_lc/look_top3.png).  No transistor is changed.
"""
import os
import re
import sys
import klayout.db as db
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from geom import Canvas, um  # noqa: E402
import pdkcells as P  # noqa: E402

SRC = os.path.join(HERE, "..", "vco_lc", "Differential_VCO_LC.gds")
REF_SRC = os.path.join(HERE, "..", "vco_lc", "ref_lc.spice")
OUT = os.path.join(HERE, "Differential_VCO_LC.gds")
REF = os.path.join(HERE, "ref_cc.spice")
CELL = "Differential_VCO_LC"

# geometry (VCO cell coordinates = top-level coordinates, the VCO sits at the origin unrotated)
CUT = (-6.215, 15.595, -5.60, 15.825)       # bar piece removed between the gate column and the drains
BO_PAD = (-5.22, 15.71)                     # via1 pad on the remaining buffer-output bar
BO_X = -13.00                               # buffer-output stack (M2 -> M5) under the MIM bottom-plate tab
CC_PAD = (-6.30, 17.03)                     # via1 on the gate column's top (PMOS gate contact) pad
CC_X = -12.20                               # CCIN stack (M2 -> MT)
FX, FY, CW = -21.20, 16.90, 6.0             # MIM FuseTop lower-left, side
RX, RY0, RLS, RW, RP, RN = -23.00, 14.70, 9.0, 1.0, 2.6, 4   # resistor segments


def main():
    ly = db.Layout(); ly.read(SRC)
    top = ly.cell(CELL)
    assert top.child_instances() == 0
    cv = Canvas(ly, top)
    m1 = ly.layer(34, 0)
    # 1) cut the bar
    reg = db.Region(top.shapes(m1))
    cut = db.Region(db.Box(um(CUT[0]), um(CUT[1]), um(CUT[2]), um(CUT[3])))
    hit = [s for s in top.shapes(m1).each_overlapping(cut.bbox())]
    assert len(hit) == 1, hit
    poly = db.Region(hit[0].polygon) - cut
    top.shapes(m1).erase(hit[0])
    top.shapes(m1).insert(poly)
    assert poly.count() == 2, poly.count()
    # 2) buffer output (BO): pad + via1 on the bar, M2 west, stack to M5, M5 tab to the bottom plate
    x, y = BO_PAD
    cv.pad("m1", x, y, 0.38); cv.pad("v1", x, y, 0.26); cv.pad("m2", x, y)
    cv.hline("m2", x, BO_X, y, w=0.28)
    cv.via(BO_X, y, "m2", "m5")
    cv.rect("m5", FX + CW - 0.10, y - 0.30, BO_X + 0.25, FY - 0.20)
    # 3) MIM (bottom plate M5 = BO, top plate MT = CCIN)
    mim = P.mim(ly, CW, CW)
    inst = top.insert(db.CellInstArray(mim.cell_index(), db.Trans(0, False, um(FX), um(FY))))
    inst.flatten()
    # 4) CCIN: via1 on the gate pad, M2 west, stack to MT, MT link onto the top plate
    x, y = CC_PAD
    cv.pad("v1", x, y, 0.26); cv.pad("m2", x, y)
    cv.hline("m2", x, CC_X, y, w=0.28)
    cv.via(CC_X, y, "m2", "mt")
    cv.rect("mt", FX + CW - 0.40, FY + 0.05, CC_X + 0.20, FY + 0.85)      # stays inside the plate's y span
    cv.rect("mt", CC_X - 0.25, y - 0.25, CC_X + 0.25, FY + 0.85)            # MT.1: >= 0.44 um around the stack
    # 5) feedback resistor: 4 segments, meander so both ends are on the east side
    res = P.ppoly_hr(ly, RW, RLS)
    ys = [RY0 + i * RP for i in range(RN)]
    for yy in ys:
        i2 = top.insert(db.CellInstArray(res.cell_index(), db.Trans(0, False, um(RX), um(yy))))
        i2.flatten()
    xw, xe = RX - 0.46, RX + RLS + 0.46
    yc = [yy + RW / 2 for yy in ys]
    for i in range(RN - 1):
        xj = xw if i % 2 == 0 else xe
        cv.rect("m1", xj - 0.19, yc[i] - 0.19, xj + 0.19, yc[i + 1] + 0.19)
    cv.rect("m1", RX - 1.74, yc[0] - 0.19, RX - 1.36, yc[-1] + 0.19)          # body-tap rail (substrate)
    # end a (segment 0, east) -> CORE_CLK M1 (a Pi shape: its top bar is x -10.51..-7.07, y 16.28..16.66)
    cv.rect("m1", xe - 0.19, yc[0] - 0.19, xe + 0.19, 16.61)
    cv.rect("m1", xe - 0.19, 16.33, -10.40, 16.61)
    # end b (segment 3, east) -> CCIN: via1, M2 east to the CCIN column, M2 down to the stack
    cv.pad("v1", xe, yc[-1], 0.26); cv.pad("m2", xe, yc[-1])
    cv.hline("m2", xe, CC_X, yc[-1], w=0.28)
    cv.vline("m2", CC_X, CC_PAD[1], yc[-1], w=0.28)
    ly.cleanup()
    for c in list(ly.each_cell()):
        if c.cell_index() != top.cell_index():
            ly.delete_cell(c.cell_index())
    ly.write(OUT)
    print("wrote", OUT, "bbox", top.dbbox())
    # LVS reference
    s = open(REF_SRC).read()
    n = 0
    out = []
    for line in s.splitlines():
        t = line.split()
        if t and t[0] in ("X2", "X20"):
            assert t[2] == "a_n2218_3378#", line
            t[2] = "CCIN"; n += 1
            line = " ".join(t)
        if t and t[0] == ".ends":
            out.append("XCAC CCIN a_n2218_3378# cap_mim_2f0_m5m6_noshield c_width=6u c_length=6u")
            nodes = ["CORE_CLK", "RCC_1", "RCC_2", "RCC_3", "CCIN"]
            for i in range(RN):
                out.append(f"XRCC_{i} {nodes[i]} {nodes[i + 1]} VSS ppolyf_u_1k r_width={RW:g}u r_length={RLS:g}u")
        out.append(line)
    assert n == 2
    hdr = "* ref_cc.spice: Differential_VCO_LC with the CORE_CLK fix (vco_cc/build_vco_cc.py); from ../vco_lc/ref_lc.spice\n"
    open(REF, "w", newline="\n").write(hdr + "\n".join(out) + "\n")
    print("wrote", REF)


if __name__ == "__main__":
    main()
