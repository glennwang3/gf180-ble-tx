#!/usr/bin/env python3
"""
5LM version of the VCO cell (2026-11-28): the Chipathon shuttle has no MetalTop / Via5, MIM-B is Metal4 / Metal5.

Source (read only): ../vco_lc/Differential_VCO_LC.gds (the user's delivered low-cap VCO minus the doubler's 2nd / 3rd
                    inverters, 6LM: doubler cap = MIM-B Metal5 bottom / MetalTop top)
Writes:             ../lm5/vco/Differential_VCO_LC.gds (same cell name / ports) + ref_5lm_seed.spice (-> vco_cc/ref_mcud.py:
                    ref_5lm.spice = the gf180mcuD extraction, the LVS reference)

1. Doubler cap X19 (MIM_TOP - DOUBLER_K, 5 x 5 um, FuseTop unchanged at -14.27 .. -9.27, 1.475 .. 6.475): replaced by
   the PDK MIM-B 5LM cell (Metal4 bottom plate = DOUBLER_K, Via4 sea, Metal5 top = MIM_TOP).
   DOUBLER_K: M4 tab from the plate over its old via3 landing (-8.32, 3.98) (MIMTM.2: 0.4 um enclosure).
   MIM_TOP:   Metal5 strip west to the old via4 at (-17.01, 5.22) -> M4 island cut back to 1.25 um off the plate
              (MIMTM.1) -> via3 moved from x -15.67 to -16.40, M3 pad extended west.
2. O1N (CORE_CLK diff-buffer input, Metal4 'Z' that ran under the old Metal5 bottom plate): its pin A (-9.97, 5.38) now
   rises on Metal3 to y 8.54 and the M4 route moves out of the plate keep-out (>= 1.2 um off the virtual plate):
   upper run y 8.40 .. 8.68 (was 7.54 .. 7.82), left branch x -7.00 .. -6.72 (was -7.35 .. -7.07).
3. VTUNE ring (Metal5, 0.40 um): widened to 0.50 um (5LM Metal5 is the 11 kA top metal: MT.1 >= 0.44 um).
4. CORE_CLK fix (as vco_cc/build_vco_cc.py, user-approved): series MIM 6 x 6 (bottom M4 = buffer output, top M5 = CCIN)
   + 4 x 9 um ppolyf_u_1k feedback CORE_CLK -> CCIN.
"""
import os
import sys
import klayout.db as db

HERE = os.path.dirname(os.path.abspath(__file__))
LAY = os.path.dirname(HERE)
sys.path.insert(0, LAY)
os.environ["LM5"] = "1"
from geom import Canvas, um  # noqa: E402
import pdkcells as P  # noqa: E402
import lm  # noqa: E402

SRC = os.path.join(LAY, "vco_lc", "Differential_VCO_LC.gds")
REF_SRC = os.path.join(HERE, "ref_cc.spice")
OUTD = os.path.join(LAY, "lm5", "vco")
OUT = os.path.join(OUTD, "Differential_VCO_LC.gds")
REF = os.path.join(OUTD, "ref_5lm_seed.spice")  # vco_cc/ref_mcud.py -> ref_5lm.spice (gf180mcuD)
CELL = "Differential_VCO_LC"
L = {"m1": (34, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0), "v4": (41, 0),
     "m5": (81, 0), "v5": (82, 0), "mt": (53, 0), "ft": (75, 0), "capmk": (117, 5), "miml": (117, 10),
     "mtl": (53, 10)}
DF = (-14.27, 1.475, 5.0)                       # doubler FuseTop lower-left, side

# CORE_CLK fix geometry (as build_vco_cc.py)
CUT = (-6.215, 15.595, -5.60, 15.825)
BO_PAD = (-5.22, 15.71)
BO_X = -13.00
CC_PAD = (-6.30, 17.03)
CC_X = -12.20
FX, FY, CW = -23.80, 16.90, 6.0      # 2.6 um west of the 6LM position: the top-level MC route (M4, x -15.8 .. -15.4,
                                     # from y 23.7) must stay >= 1.2 um off this Metal4 bottom plate (MIMTM.1)
RX, RY0, RLS, RW, RP, RN = -23.50, 14.70, 9.0, 1.0, 2.6, 4   # 0.5 um west of the 6LM build: its Pplus stays
                                                              # >= 0.4 um off the prescaler's NOR (PP.2)


def B(x0, y0, x1, y1):
    return db.Box(um(x0), um(y0), um(x1), um(y1))


def erase_in(top, ly, layer, box, whole=True):
    """erase shapes of `layer` lying inside box (whole=True) or touching it (whole=False); returns count"""
    li = ly.layer(*L[layer])
    sh = top.shapes(li)
    dead = [s for s in sh.each() if ((s.bbox() & box) == s.bbox() if whole else s.bbox().touches(box))]
    for s in dead:
        sh.erase(s)
    return len(dead)


def main():
    os.makedirs(OUTD, exist_ok=True)
    ly = db.Layout(); ly.read(SRC)
    top = ly.cell(CELL)
    assert top.child_instances() == 0
    cv = Canvas(ly, top)
    # ---------------------------------------------------------------- 1. doubler cap -> 5LM
    fx, fy, fs = DF
    zone = B(fx - 3.2, fy - 0.7, fx + fs + 1.2, fy + fs + 0.7)          # (-17.47 .. -8.07, 0.775 .. 7.175)
    n = 0
    for lay in ("mt", "v5", "m5", "ft", "capmk", "miml", "mtl"):
        n += erase_in(top, ly, lay, zone)
    n += erase_in(top, ly, "v4", B(-8.50, 3.80, -8.14, 4.16))           # old bottom-plate via4 (M4 pad -> M5 plate)
    # MIM_TOP: old M4 piece (-17.38 .. -15.30, 4.85 .. 5.60) and its via3 at x -15.67
    n += erase_in(top, ly, "m4", B(-17.40, 4.84, -15.29, 5.61))
    n += erase_in(top, ly, "v3", B(-15.81, 5.08, -15.53, 5.37))
    print("doubler: erased", n, "shapes")
    mim = P.mim(ly, fs, fs)
    inst = top.insert(db.CellInstArray(mim.cell_index(), db.Trans(0, False, um(fx), um(fy))))
    inst.flatten()
    cv.rect("m4", -8.67, 3.45, -7.79, 4.51)                              # DOUBLER_K tab over the via3 (-8.32, 3.98)
    cv.rect("m5", -17.38, 4.85, fx + 0.30, 5.60)                         # MIM_TOP strip -> old via4 (-17.01, 5.22)
    cv.rect("m4", -17.38, 4.85, -16.12, 5.60)                            # island, 1.25 um off the plate (-14.87)
    cv.pad("v3", -16.40, 5.225, 0.26)
    cv.rect("m3", -16.60, 4.85, -15.30, 5.60)                            # old M3 pad extended west over the new via3
    # VSS: the M4 stub (-16.43 .. -15.43, 1.80 .. 2.20) from the VSS bar to a VSS M3 pad sits 0.56 um from the new
    # M4 plate (MIMTM.1): cut it back to the bar, move its via3 onto the bar (-16.82, 2.00), M3 pad extended west
    m4 = ly.layer(*L["m4"])
    stub = db.Region(B(-16.43, 1.75, -15.40, 2.25))
    vss = [s for s in top.shapes(m4).each() if s.bbox().touches(stub.bbox()) and s.bbox().left <= um(-25.0)]
    assert len(vss) == 1, vss
    keep = db.Region(vss[0].polygon) - stub
    top.shapes(m4).erase(vss[0])
    top.shapes(m4).insert(keep)
    erase_in(top, ly, "v3", B(-15.77, 1.86, -15.49, 2.14))
    erase_in(top, ly, "m4", B(-15.84, 1.79, -15.42, 2.21))
    cv.rect("m3", -17.02, 1.80, -15.43, 2.20)
    cv.pad("v3", -16.82, 2.00, 0.26)
    # ---------------------------------------------------------------- 2. O1N
    n = erase_in(top, ly, "m4", B(-10.18, 4.63, -5.09, 11.92))           # the whole O1N 'Z'
    n += erase_in(top, ly, "v3", B(-10.11, 5.24, -9.83, 5.52))           # via3 at pin A (under the new plate)
    print("O1N: erased", n, "shapes")
    for r in ((-7.00, 5.245, -5.10, 5.525), (-5.50, 4.64, -5.10, 5.385), (-5.44, 5.385, -5.16, 10.45),
              (-5.50, 10.45, -5.10, 10.85), (-7.00, 5.245, -6.72, 8.74), (-10.17, 8.34, -6.72, 8.74),
              (-9.64, 8.34, -9.36, 11.47), (-9.72, 11.47, -9.28, 11.91)):
        cv.rect("m4", *r)
    cv.rect("m3", -10.17, 5.185, -9.77, 8.74)
    cv.pad("v3", -9.97, 8.54, 0.26)
    # ---------------------------------------------------------------- 3. VTUNE ring 0.40 -> 0.50 um
    m5 = ly.layer(*L["m5"])
    allm5 = db.Region(top.shapes(m5)).merged()
    ring = db.Region([p for p in allm5.each() if p.bbox().left <= um(-18.4) and p.bbox().top >= um(14.3)
                      and p.bbox().right >= um(8.5)])
    assert ring.count() == 1, ring.count()
    parts = [s for s in top.shapes(m5).each() if (db.Region(s.polygon) - ring).is_empty()]
    for s in parts:
        top.shapes(m5).erase(s)
    top.shapes(m5).insert(ring.sized(um(0.05)))
    print("VTUNE ring: replaced", len(parts), "M5 shapes by the 0.50 um ring")
    # ---------------------------------------------------------------- 4. CORE_CLK fix (5LM)
    m1 = ly.layer(34, 0)
    cut = db.Region(B(*CUT))
    hit = [s for s in top.shapes(m1).each_overlapping(cut.bbox())]
    assert len(hit) == 1, hit
    poly = db.Region(hit[0].polygon) - cut
    top.shapes(m1).erase(hit[0])
    top.shapes(m1).insert(poly)
    assert poly.count() == 2, poly.count()
    x, y = BO_PAD
    cv.pad("m1", x, y, 0.38); cv.pad("v1", x, y, 0.26); cv.pad("m2", x, y)
    cv.hline("m2", x, BO_X, y, w=0.28)
    cv.via(BO_X, y, "m2", "m4")
    cv.rect("m4", FX + CW - 0.10, y - 0.30, BO_X + 0.25, FY - 0.20)      # M4 tab = part of the bottom plate
    mim6 = P.mim(ly, CW, CW)
    inst = top.insert(db.CellInstArray(mim6.cell_index(), db.Trans(0, False, um(FX), um(FY))))
    inst.flatten()
    x, y = CC_PAD
    cv.pad("v1", x, y, 0.26); cv.pad("m2", x, y)
    cv.hline("m2", x, CC_X, y, w=0.28)
    cv.via(CC_X, y, "m2", "m5")
    cv.rect("m5", FX + CW - 0.40, FY + 0.05, CC_X + 0.20, FY + 0.85)      # M5 link onto the top plate
    cv.rect("m5", CC_X - 0.38, y - 0.38, CC_X + 0.38, FY + 0.85)            # MT.1 / MT.4 (11 kA top metal)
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
    cv.rect("m1", RX - 1.74, yc[0] - 0.19, RX - 1.36, yc[-1] + 0.19)
    cv.rect("m1", xe - 0.19, yc[0] - 0.19, xe + 0.19, 16.61)
    cv.rect("m1", xe - 0.19, 16.33, -10.40, 16.61)
    cv.pad("v1", xe, yc[-1], 0.26); cv.pad("m2", xe, yc[-1])
    cv.hline("m2", xe, CC_X, yc[-1], w=0.28)
    cv.vline("m2", CC_X, CC_PAD[1], yc[-1], w=0.28)
    ly.cleanup()
    for c in list(ly.each_cell()):
        if c.cell_index() != top.cell_index():
            ly.delete_cell(c.cell_index())
    for lay in ("mt", "v5"):
        li = ly.find_layer(*L[lay])
        assert li is None or top.shapes(li).is_empty(), f"6LM layer {lay} left"
    ly.write(OUT)
    print("wrote", OUT, "bbox", top.dbbox())
    s = open(REF_SRC).read().replace("cap_mim_2f0_m5m6_noshield", lm.MIMDEV)
    s = s.replace("* ref_cc.spice:", "* ref_5lm_seed.spice (5LM MIM-B device; from vco_cc/ref_cc.spice):", 1)
    open(REF, "w", newline="\n").write(s)
    print("wrote", REF)


if __name__ == "__main__":
    main()
