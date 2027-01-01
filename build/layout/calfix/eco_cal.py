#!/usr/bin/env python3
"""Fix of the organizers' Calibre DRC errors on E03 (2026-12-19), as an edit of layout/trk/out_res4/PLL_C5.gds (main ad94b28):

  MIMTM.10 (1086)  a MIM bottom plate may not sit on a net that holds a Via3 before it has gone up to Metal5.  Every one of the 40
                   plates loses its Via3: Via4 on the plate edge -> Metal5 patch -> separate Metal4 island (>= 1.2 um away) ->
                   Via3 -> the same Metal3 as before
  MSLOT.1_M1 (1)   the 31.0 x 32.9 um Metal1 plate of TRKDAC's output MOS cap gets a 2 x 27 um opening
  IO.1a1/a2/b (30) the PA (drain on the ANT pad) moves by (-1.4, +13.95) um, away from every PMOS (> 15 um), and gets a closed P+ ring
                   (VSS) and a closed 2 um N-well ring (VDD).  Same device, same finger count; D1's wire grows by ~14 um, ANT's strap shrinks
  2026-12-25, second Calibre run:
  MSLOT.9d (39)    the Metal5 of a top plate may not end inside its FuseTop: the 12-19 patches had pulled it back by 0.3 um.  Metal5 now ends
                   on the FuseTop edge again (as in ad94b28, 0 errors there); each bottom-plate patch starts 0.6 um outside it
  IO.0_deck (1)    Latchup_MK (137/5) exactly on the PA's COMP, as the PDK pad cells mark their own pad-connected COMP
  2026-12-30, zero-area check:
  zero area (2)    32_33_Complete_Prescaler had two boxes without width and height, from its original drawing: Via1 at (22.44, 15.11) and
                   Metal2 at (22.96, 10.45).  They were on no mask
  clean-up         tidy.py removes them and what else a checker of the raw file could report: boxes off the 5 nm grid that lie under other
                   metal, empty labels and cells, repeated path points, polygons over 200 points.  No mask changes
  LU.10            49 of the 1,815 substrate taps, 14 strips beside resistor banks, had no metal path to VSS, only the substrate.  Each strip
                   is tied now (Metal1, for the RF chain a Metal3 wire up to the Metal5 ground).  LVS cannot see this
  2026-12-31, right capacitances:
  VCO, RF chain    the wiring, varactor and well capacitances of the earlier simulations had been wrong.  RF driver twice as wide (driver2x.py),
  VTUNE            stages 1 and 2 of the RF chain as strong as stage 3 (chain12.py), its feedback resistors half as long (chainres.py),
                   VTUNE from 1.20 to 1.73 V (tunebias.py), no fill near the VCO and the RF chain (nofill.py)
  2027-01-01, supply wiring:
  vdd, vss         the DAC, the UART / modulator, the phase detector, the pump and the bias block get their own wires from the pads (starwire.py, Metal5 and
                   84 Via4): their supply current no longer runs through the wires of the VCO's regulator
  2027-01-01, quieter regulator:
  VCO_REG_L        five transistors of its amplifier resized, three capacitors added (regquiet.py, new cell REG_CAPS): its own noise had made the carrier jump by
                   80 - 150 kHz rms from bit to bit
The DRC fixes and the supply wires do not change the circuit; the groups of 2026-12-31 and the regulator do, and build/spice/macros has the same sizes.
    python3 eco_cal.py IN.gds OUT.gds          (IN = trk/out_res4/PLL_C5.gds; then export_cal.sh)
Coordinates: PLL frame; e(...) takes E03 coordinates (E03 = PLL + (685.25, 374.18))."""
import sys
import klayout.db as db
sys.path.insert(0, "/foss/designs/pll_compact/layout")

SRC, DST = sys.argv[1:3]
EX, EY = 685.25, 374.18
LD = {"nw": (21, 0), "comp": (22, 0), "pp": (31, 0), "np": (32, 0), "co": (33, 0), "m1": (34, 0), "v1": (35, 0), "m2": (36, 0),
      "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0), "v4": (41, 0), "m5": (81, 0), "ft": (75, 0), "lu": (137, 5)}
ly = db.Layout(); ly.read(SRC)
dbu = ly.dbu
assert abs(dbu - 0.001) < 1e-9
top = ly.cell("PLL_C5")
MACROS = ("RF_CHAIN_PA", "PLL_LF_L10", "DECAP_100P", "VCO_REG_L", "TRKDAC", "Differential_VCO_LC", "PLL_BIAS")
inst = {i.cell.name: i for i in top.each_inst()}
T = {"top": db.ICplxTrans(), **{m: db.ICplxTrans(inst[m].trans) for m in MACROS}}
CELL = {"top": top, **{m: ly.cell(m) for m in MACROS}}


def g(v):
    return int(round(v * 200)) * 5


def b(x0, y0, x1, y1):
    return db.Box(g(x0), g(y0), g(x1), g(y1))


def e(x0, y0, x1, y1):
    return b(x0 - EX, y0 - EY, x1 - EX, y1 - EY)


def sq(x, y, w=0.26):
    return b(x - w / 2, y - w / 2, x + w / 2, y + w / 2)


def es(x, y, w=0.26):
    return sq(x - EX, y - EY, w)


def add(cell, lay, *boxes):
    inv = T[cell].inverted()
    sh = CELL[cell].shapes(ly.layer(*LD[lay]))
    for q in boxes:
        sh.insert(q.transformed(inv))


def cut(lay, reg, cells=None):
    """subtract `reg` (PLL frame) from the layer in the top cell and the macros (their own shapes)"""
    reg = reg if isinstance(reg, db.Region) else db.Region(reg)
    n = 0
    for c in cells or T:
        loc = reg.transformed(T[c].inverted()).merged()
        sh = CELL[c].shapes(ly.layer(*LD[lay]))
        hit = db.Region()
        for s in [s for s in sh.each_touching(loc.bbox()) if not s.is_text()]:
            if not (db.Region(s.polygon) & loc).is_empty():
                hit.insert(s.polygon); sh.erase(s); n += 1
        if not hit.is_empty():
            sh.insert((hit.merged() - loc).merged())
    return n


def rmvia(lay, box, cells=None, expect=None):
    """remove every via that touches the box"""
    n = 0
    for c in cells or T:
        loc = box.transformed(T[c].inverted())
        sh = CELL[c].shapes(ly.layer(*LD[lay]))
        for s in [s for s in sh.each_touching(loc) if not s.is_text()]:
            assert s.bbox().width() <= 270 and s.bbox().height() <= 270, ("not a single via", lay, s.bbox())
            sh.erase(s); n += 1
    assert expect is None or n == expect, (lay, str(box), "removed", n, "expected", expect)
    return n


def patch5(cell, box, sp=0.6):
    """Metal5 patch of a bottom plate: every other Metal5 keeps `sp` from it"""
    cut("m5", db.Region(box).sized(g(sp)))
    add(cell, "m5", box)


# ------------------------------------------------------------------------------------------------ MIM pcells -> their parent cell
moved = {"PLL_LF_L10": ("MIM_28p16x25p45", 0.0, 0.46), "VCO_REG_L": ("MIM_", 0.32, 0.0)}
for m in ("PLL_LF_L10", "DECAP_100P", "VCO_REG_L", "RF_CHAIN_PA"):
    n = 0
    for i in [i for i in CELL[m].each_inst() if i.cell.name.startswith("MIM_")]:
        if m in moved and i.cell.name.startswith(moved[m][0]):
            d = db.Trans(db.Vector(g(moved[m][1]), g(moved[m][2])))
            loc = (T[m].inverted() * db.ICplxTrans(d) * T[m])
            i.transform(db.Trans(int(round(loc.disp.x)), int(round(loc.disp.y))))
        i.flatten(); n += 1
    print(f"{m}: {n} MIM cells opened")

# ---- contact edge of a bottom plate, distances from the FuseTop edge: Metal5 patch 0.60, Via4 0.64 .. 0.90, end of the Metal4 plate 1.30,
#      island >= 2.50 (MIMTM.1: 1.2 um); a plate edge without contacts ends at 0.60 (MIMTM.3)
VC4, PL4, PT5 = 0.77, 1.30, 0.60


def patches5(cell, boxes, sp=0.6):
    """one Metal5 patch made of several overlapping boxes"""
    r = db.Region(); [r.insert(q) for q in boxes]; r.merge()
    cut("m5", r.sized(g(sp)))
    add(cell, "m5", *boxes)


def rowgap(cell, yL, yU, c, d0, n, pitch=0.66):
    """5 um gap between two plate rows: left half of plate pair `c` contacts the lower plate, right half the upper one"""
    for s, y0, u in ((-1, yL, 1), (1, yU, -1)):
        xs = [c + s * (d0 + pitch * k) for k in range(n)]
        xa, xb = min(xs), max(xs)
        Y = lambda v: y0 + u * v
        def bx(x0, v0, x1, v1):
            return e(x0, min(Y(v0), Y(v1)), x1, max(Y(v0), Y(v1)))
        add(cell, "m4", bx(xa - 0.53, 0.50, xb + 0.53, PL4), bx(xa - 0.25, 2.52, xb + 0.25, 3.18))
        for x in xs:
            add(cell, "v4", es(x, Y(VC4)), es(x, Y(2.85)))
            add(cell, "v3", es(x, Y(2.85)))
        yield bx(xa - 0.20, PT5, xb + 0.20, 3.05)


# ------------------------------------------------------------------------------------------------ loop filter C2: 2 x 6 plates
LF, yL, yU = "PLL_LF_L10", 307.24, 312.24                            # FuseTop edges of the row gap
fx = [385.57 + 31.16 * i for i in range(6)]
cut("m4", e(384.5, yL + 0.60, 570.6, yU - 0.60), [LF])
rmvia("v3", e(384.5, yL + 0.1, 570.6, yU - 0.1), [LF], 360)
ps = []
for x0 in fx:
    ps += rowgap(LF, yL, yU, x0 + 14.08, 1.78, 18)
patches5(LF, ps + [e(387.1, yL + 2.0, 568.0, yU - 2.0)])
# ---- C1X: the row moves up by 0.32 um
yC2, yB = 393.48, 397.085 + 0.46                                     # C2's plate edge, C1X's FuseTop edge
cut("m4", e(384.5, yC2 + 0.05, 570.6, yB - PL4), [LF])
rmvia("v3", e(384.5, 394.9, 570.6, 396.6), [LF], 180)
for x0 in fx:
    add(LF, "m4", e(x0 - 0.6, yB - PL4, x0 + 28.76, yB + 0.1))
    for k in range(27):
        x = x0 + 2.38 + 0.9 * k
        add(LF, "v4", es(x, yB - VC4), es(x, yC2 + 1.38))
        add(LF, "v3", es(x, yC2 + 1.38))
add(LF, "m4", e(386.9, yC2 + 1.2, 568.2, yC2 + 1.56))
add(LF, "m3", e(386.9, 394.55, 568.2, 395.4))
patch5(LF, e(387.1, yC2 + 1.1, 568.0, yB - PT5))

# ------------------------------------------------------------------------------------------------ decap: 2 x 6 plates
DC, yL, yU = "DECAP_100P", 150.72, 155.72
cut("m4", e(605.6, yL + 0.60, 792.1, yU - 0.60), [DC])
rmvia("v3", e(605.6, yL + 0.1, 792.1, yU - 0.1), [DC], 360)
for i in range(6):
    c = 606.85 + 31.16 * i + 14.08
    patches5(DC, [*rowgap(DC, yL, yU, c, 1.02, 14), e(c - 9.8, yL + 2.0, c + 9.8, yU - 2.0)])

# ------------------------------------------------------------------------------------------------ regulator: 5 plates (moved 0.32 um)
RG, fl = "VCO_REG_L", 634.71 + 0.32
for y, yc in ((239.90, 239.86), (262.95, 262.95), (291.25, 291.25), (319.55, 319.55), (347.85, 347.85)):     # M3 wire, tab centre
    cut("m4", e(632.0, y - 1.1, fl - PL4, y + 1.1), [RG])
    rmvia("v3", e(632.9, y - 0.2, 633.3, y + 0.2), [RG], 1)
    add(RG, "m4", e(fl - PL4, yc - 0.9, fl - 0.4, yc + 0.9), e(632.20, y - 0.25, 632.53, y + 0.25))
    rmvia("v4", e(631.4, y - 0.95, 632.05, y + 0.95))                 # the crossing VSS strap loses these where it is notched
    add(RG, "v4", es(fl - VC4, y), es(632.365, y))
    add(RG, "v3", es(632.365, y))
    patch5(RG, e(632.17, y - 0.3, fl - PT5, y + 0.3))

# ------------------------------------------------------------------------------------------------ TRKDAC Miller cap 22 x 22
TD, x, fb = "TRKDAC", 517.80, 491.005
cut("m4", e(516.0, 488.0, 520.0, fb - PL4), [TD])
rmvia("v3", es(x, 489.405, 0.1), [TD], 1)
add(TD, "m4", e(x - 0.25, 488.04, x + 0.25, 488.50))
add(TD, "v4", es(x, fb - VC4), es(x, 488.27))
add(TD, "v3", es(x, 488.27))
add(TD, "m3", e(x - 0.2, 488.06, x + 0.2, 489.5))
patch5(TD, e(x - 0.4, 488.0, x + 0.4, fb - PT5))
# ---- MSLOT.1: the Metal1 plate over the 32 x 32 um MOS cap (contacts only along its top and bottom edges)
assert cut("m1", e(515.2, 490.2, 517.2, 517.2), [TD]) >= 1

# ------------------------------------------------------------------------------------------------ VCO cell
VC = "Differential_VCO_LC"
#   CORE_CLK coupling cap 6 x 6: the long Metal4 tab is cut, Metal5 over the gap
cut("m4", e(668.73, 389.3, 671.9, 391.2), [VC])
add(VC, "v4", es(668.2, 390.15), es(672.25, 389.97))
patch5(VC, e(667.95, 389.75, 672.5, 390.36), 0.47)
#   doubler cap 5 x 5: new way down below the plate, Metal3 under the plate back to the same Metal2 wire
fb = 375.655
cut("m4", e(676.58, 377.0, 678.0, 379.3), [VC])
rmvia("v3", es(676.93, 378.155, 0.1), [VC], 1)
rmvia("v2", es(676.93, 378.155, 0.1), [VC], 1)
cut("m3", e(676.6, 377.8, 677.25, 378.5), [VC])
add(VC, "m4", e(670.9, fb - PL4, 672.1, fb - 0.3), e(671.25, fb - 2.965, 671.75, fb - 2.505))
add(VC, "v4", es(671.5, fb - VC4), es(671.5, fb - 2.735))
add(VC, "v3", es(671.5, fb - 2.735))
add(VC, "m3", e(671.3, fb - 2.94, 671.7, 378.355))
add(VC, "v2", es(671.5, 378.155))
add(VC, "m2", es(671.5, 378.155, 0.4))
patch5(VC, e(671.15, fb - 3.0, 671.85, fb - PT5))

# ------------------------------------------------------------------------------------------------ RF chain: two 6 x 6 coupling caps
CH = "RF_CHAIN_PA"
x, fb = 651.65, 395.98
cut("m4", e(645.5, 392.5, 653.8, fb - PL4), [CH])
rmvia("v3", es(x, 393.88, 0.1), [CH], 1)
add(CH, "m4", e(x - 0.25, 393.01, x + 0.25, 393.47))
add(CH, "v4", es(x, fb - VC4), es(x, 393.24))
add(CH, "v3", es(x, 393.24))
add(CH, "m3", e(x - 0.2, 393.03, x + 0.2, 394.1))
patch5(CH, e(x - 0.35, 392.97, x + 0.35, fb - PT5))
fr, y = 652.65, 424.60
cut("m4", e(645.5, 429.44, 653.8, 432.2), [CH])
rmvia("v3", es(x, 430.94, 0.1), [CH], 1)
cut("m3", e(651.3, y + 0.2, 652.0, 431.4), [CH])
add(CH, "m3", e(651.45, y - 0.2, 655.57, y + 0.2))
add(CH, "m4", e(fr + 0.3, y - 0.53, fr + PL4, y + 0.53), e(655.16, y - 0.28, 655.58, y + 0.28))
add(CH, "v4", es(fr + VC4, y), es(655.37, y))
add(CH, "v3", es(655.37, y))
patch5(CH, e(fr + PT5, y - 0.33, 655.54, y + 0.33))

# ================================================================================================ PA: move + guard rings
DX, DY = -1.4, 13.95
KILL = b(-37.2, 58.6, -29.1, 73.4)
for l in ("m1", "m2", "m3", "m4"):
    cut(l, KILL, ["top", CH])
cut("m5", b(-37.2, 57.9, -30.3, 73.4), ["top"])
cut("m4", b(-37.2, 73.3, -29.3, 75.0), ["top", CH])
for l in ("v1", "v2", "v3"):
    rmvia(l, KILL, ["top", CH])
rmvia("v4", b(-37.2, 57.9, -30.3, 74.75), ["top", CH])
tc = T[CH]
NR = (-38.56, 69.10, -27.00, 90.60)                                   # N-well ring, outer edge
for i in list(CELL[CH].each_inst()):
    bb = i.bbox().transformed(tc)
    if i.cell.name.startswith("NFET_W3p125_L0p28_NF16"):
        d = tc.inverted() * db.ICplxTrans(db.Trans(db.Vector(g(DX), g(DY)))) * tc
        i.transform(db.Trans(int(round(d.disp.x)), int(round(d.disp.y))))
        pab = i.bbox().transformed(tc)
        print("PA now at", pab.to_dtype(dbu))
    elif i.cell.name.startswith("TAP_SUB") and bb.bottom > g(68.0):
        i.delete()
ncomp = b(-32.725 + DX, 59.15 + DY, -29.6 + DX, 72.65 + DY)           # the PA's N+ diffusion
L0, B0, R0, T0 = -34.125, 73.10, -31.0, 86.60
assert ncomp == b(L0, B0, R0, T0)
# the bias block's last substrate tap in that row is in the way of the N-well ring
bi = CELL["PLL_BIAS"]; tb = T["PLL_BIAS"]; nt = 0
for i in list(bi.each_inst()):
    bb = i.bbox().transformed(tb)
    if i.cell.name.startswith("TAP_SUB") and bb.overlaps(b(-38.7, 76.3, -37.9, 77.1)):
        i.delete(); nt += 1
assert nt == 1, nt
cut("m1", b(-40.9, 76.2, -37.8, 77.2), ["PLL_BIAS"])


def frame(o, i):
    return (db.Region(b(*o)) - db.Region(b(*i))).merged()


def grow(q, d):
    return (q[0] - d, q[1] - d, q[2] + d, q[3] + d)


PO = (-35.80, 71.86, -29.76, 87.84)                                  # P+ ring (COMP): outer, inner; 0.6 um wide
PI = grow(PO, -0.60)
NO = (-38.36, 69.30, -27.20, 90.40)                                  # N+ ring in the N-well (COMP): 2.0 um wide
NI = grow(NO, -2.00)
WI = grow(NI, -0.20)                                                 # N-well ring: 0.2 um around the N+
WO = grow(NO, 0.20)
assert PI[0] < L0 and PI[1] < B0 and PI[2] > R0 and PI[3] > T0


def put(lay, reg):
    add(CH, lay, *[p for p in reg.each()])


add(CH, "lu", ncomp)                                                 # IO.0: pad-connected COMP is marked, overlap 0
put("comp", frame(PO, PI)); put("pp", frame(grow(PO, 0.16), grow(PI, -0.16)))
put("comp", frame(NO, NI)); put("np", frame(grow(NO, 0.16), grow(NI, -0.16)))
put("nw", frame(WO, WI))
put("m1", frame(grow(PO, -0.04), grow(PI, 0.04)))
NM = (grow(NO, -0.06), grow(NI, 0.06))


def contacts(o, i, rows):
    """rows of 0.22 um contacts (pitch 0.5) along a rectangular ring, every corner filled on the same grid"""
    r = db.Region()
    w = i[0] - o[0]
    xs0 = [(w - (rows - 1) * 0.5) / 2 + 0.5 * k for k in range(rows)]
    def line(a, c):
        n = int((c - a) / 0.5 + 1e-6)
        s = (c - a - n * 0.5) / 2
        return [a + s + 0.5 * k for k in range(n + 1)]
    for d in xs0:
        for x in line(o[0] + xs0[0], o[2] - xs0[0]):
            r.insert(sq(x, o[1] + d, 0.22)); r.insert(sq(x, o[3] - d, 0.22))
        for y in line(i[1] + 0.40, i[3] - 0.40):
            r.insert(sq(o[0] + d, y, 0.22)); r.insert(sq(o[2] - d, y, 0.22))
    return r


put("co", contacts(PO, PI, 1)); put("co", contacts(NO, NI, 3))
# Metal1 of the N-well ring (VDD): the VSS Metal1 plate makes room, VSS crosses the ring on Metal2 / Metal3
cut("m1", db.Region(b(*grow(NM[0], 0.35))) - db.Region(b(*grow(PO, 0.2))), ["top", CH])
for v in ("v1",):
    rmvia(v, b(-30.2, NM[0][1] - 0.4, NM[0][2] + 0.4, NM[0][3] + 0.4), ["top", CH])
put("m1", frame(NM[0], NM[1]))
add(CH, "m1", b(-42.6, 57.0, -41.6, 70.6), b(-42.6, 69.6, -38.0, 70.6))     # VDD from the chain's rail
# gate (D1): the Metal1 bar as before, Metal2 over it and down to the driver's output
gx = -33.205 + DX
add(CH, "m1", b(gx - 0.19, 59.71 + DY, gx + 0.19, 72.09 + DY))
add(CH, "m2", b(gx - 0.20, 57.93, gx + 0.20, 72.09 + DY))
for k in range(8):
    add(CH, "v1", sq(gx, 60.10 + DY + 1.6 * k))
for s in list(CELL[CH].shapes(ly.layer(34, 10)).each()):
    if s.is_text() and s.text.string == "D1":
        s.delete()
        q = T[CH].inverted() * db.Point(g(gx), g(60.10 + DY))
        CELL[CH].shapes(ly.layer(34, 10)).insert(db.Text("D1", db.Trans(q.x, q.y)))
# drains: Metal1..3 with 6 via stacks each (as before), Metal4 in three pieces around two crossing wires
drains = [round(60.30 + DY + 1.6 * k, 3) for k in range(8)]
srcs = [round(v + DY, 3) for v in [59.36] + [61.10 + 1.6 * k for k in range(7)] + [72.44]]
xd = [v + DX for v in (-32.19, -31.67, -31.15, -30.63, -30.11, -29.59)]
XD1 = -29.41 + DX
for y in drains:
    add("top", "m1", b(-32.63 + DX, y - 0.19, XD1, y + 0.19))
    add("top", "m2", b(-32.39 + DX, y - 0.20, XD1, y + 0.20))
    add("top", "m3", b(-32.39 + DX, y - 0.20, XD1, y + 0.20))
    for x in xd:
        add("top", "v1", sq(x, y)); add("top", "v2", sq(x, y))
# the lower of the two crossing Metal4 wires moves down by 0.12 um under ANT: each wire then runs midway between two drain strips
cut("m4", b(-37.2, 80.15, -29.9, 80.40), ["top"])
add("top", "m4", b(-37.2, 79.55, -29.9, 80.15))
M4L, M4M, M4U = b(-36.4, 73.6, -30.75, 79.26), b(-36.4, 80.43, -30.75, 80.89), b(-36.4, 82.05, -30.75, 86.4)
add("top", "m4", M4L, M4M, M4U)
for y in drains:
    for x in xd:
        v = sq(x, y)
        assert any(v.enlarged(60, 60).inside(q) for q in (M4L, M4M, M4U)), ("drain without Metal4", y)
        if True:
            add("top", "v3", v)
nv = 0
for k in range(8):
    add("top", "v4", sq(-34.9 + 0.54 * k, 80.66)); nv += 1
for q in (M4L, M4U):                                                 # Metal4 -> Metal5 (12 mA: ~110 vias)
    x = q.left + 200
    while x + 260 <= q.right - 150:
        y = q.bottom + 150
        while y + 260 <= q.top - 100:
            add("top", "v4", db.Box(x, y, x + 260, y + 260)); nv += 1
            y += 660
        x += 660
print("PA drain via4:", nv)
add("top", "m5", b(-36.6, 73.4, -30.6, 75.0))
# sources: Metal1 into the P+ ring, Metal2 / Metal3 fingers over both rings into the ground riser
for y in srcs:
    add("top", "m1", b(-31.60 + DX, y - 0.35, -29.9, y + 0.35))
    add("top", "m2", b(-32.97, y - 0.30, -28.6, y + 0.30))
    add("top", "m3", b(-32.97, y - 0.30, -28.6, y + 0.30))
    for k in range(6):
        x = -31.93 + 0.52 * k + DX
        if x > -32.84:
            add("top", "v1", sq(x, y)); add("top", "v2", sq(x, y))


def prune():
    for c in list(ly.top_cells()):
        if c.name != "PLL_C5":
            ly.prune_cell(c.cell_index(), -1)


prune()
for y in drains:
    add("top", "v1", sq(-30.06, y))                                   # P+ ring -> Metal2 ground plate
ly.write("/tmp/eco_cal2_stage1.gds")

# ---- ground plates over the rings and into Metal5 (clipped to clear every other net, like power_fix5.py)
import pwrmetal  # noqa: E402
import json  # noqa: E402
import power_fix5 as PF  # noqa: E402
j = json.load(open("/foss/designs/pll_compact/layout/trk/out_res4/pins_c5.json"))
pin = {n: (l, x, y) for n, l, x, y in j["p8_labels"]}
keep = pwrmetal.power_metal("/tmp/eco_cal2_stage1.gds", "PLL_C5", {"VDD": pin["vdd"], "VSS": pin["vss"], "ANT": pin["ANT"]})
fly, nets = keep[0], keep[2]
flat = fly.top_cell()
K = PF.LD
allm = {k: db.Region(flat.begin_shapes_rec(fly.layer(*K[k]))).merged() for k in K}
own = {k: nets["VSS"][K[k]].merged() for k in K}
PL = [("m2", -30.4, 72.5, -22.0, 87.3), ("m3", -30.4, 72.5, -22.0, 87.3), ("m4", -30.0, 82.3, -22.6, 96.0), ("m5", -30.0, 80.0, -25.7, 97.0),
      ("m2", -30.4, 87.0, -22.0, 97.0), ("m3", -30.4, 87.0, -22.0, 97.0)]
SP = {"m1": 300, "m2": 320, "m3": 320, "m4": 320, "m5": 600}
newm = {}
for k in ("m2", "m3", "m4", "m5"):
    want = db.Region()
    for p in PL:
        if p[0] == k:
            want.insert(b(*p[1:]))
    block = (allm[k] - own[k]).sized(SP[k])
    free = (want.merged() - block).sized(-250).sized(250)
    new = (free - own[k]).merged()
    own[k] = (own[k] + free).merged()
    gap = (own[k].sized(160).sized(-160) - own[k]) - block
    own[k] = (own[k] + gap).merged(); allm[k] = (allm[k] + own[k]).merged()
    top.shapes(ly.layer(*LD[k])).insert((new + gap).merged()); newm[k] = new
for v, lo, hi, win, nmax in (("v1", "m1", "m2", b(-35.8, 71.8, -29.7, 87.9), None), ("v1", "m1", "m2", b(-26.6, 72.0, -19.0, 91.0), 60),
                             ("v2", "m2", "m3", b(-30.4, 72.5, -22.0, 97.0), 160), ("v3", "m3", "m4", b(-30.2, 82.2, -22.5, 96.1), 110),
                             ("v4", "m4", "m5", b(-30.2, 82.2, -22.5, 96.1), 110)):
    lap = (own[lo] & own[hi] & db.Region(win)).sized(-70)
    r = PF.via_array(lap, allm[v].sized(360), nmax)
    allm[v] = (allm[v] + r).merged()
    top.shapes(ly.layer(*LD[v])).insert(r)
    print(f"ground {v}: {r.count()} vias")
# ---- tap strips without a metal path to VSS (E03 coordinates)
for q in ((574.51, 497.00, 574.89, 498.60),                                                        # TRKDAC: up to its VSS pad
          (658.60, 393.00, 660.20, 393.38), (669.60, 383.19, 670.70, 383.57),                      # VCO: to the VSS metal on each side
          (634.01, 500.00, 634.39, 502.50),                                                        # PLL_BIAS: upper right strip to the lower one
          (457.93, 467.30, 458.31, 468.50), (447.82, 467.30, 458.31, 467.68), (447.82, 467.30, 448.20, 468.50),    # DACR4: below the heads
          (715.71, 373.00, 716.09, 374.30), (704.00, 373.00, 716.09, 373.38), (704.00, 373.00, 704.38, 374.30),    # VTN4: the same
          (637.30, 416.45, 641.20, 416.83)):                                                       # RF chain: the single tap, to the wire below
    add("top", "m1", e(*q))
add("top", "v1", es(612.40, 510.33), es(634.20, 486.93))                                           # PLL_BIAS: under its VSS Metal2 bars
YT = (373.79, 383.04, 392.57, 402.75, 410.34, 416.64)                                              # RF chain: six strips on one Metal3 wire
for y in YT:
    add("top", "v1", es(637.50, y))
    add("top", "m2", es(637.50, y, 0.40))
    add("top", "v2", es(637.50, y))
add("top", "m3", e(637.30, YT[0] - 0.20, 637.70, YT[-1] + 0.20))
add("top", "v3", es(637.50, YT[0]))
add("top", "m4", es(637.50, YT[0], 0.40))
add("top", "v4", es(637.50, YT[0]))                                                                # the Metal5 ground lies above
# ---- RF driver, RF chain and tuning voltage for the right capacitances (docs/extraction_correction.md), fill marker
from driver2x import driver2x  # noqa: E402
from chain12 import chain12  # noqa: E402
from chainres import chainres  # noqa: E402
from tunebias import tunebias  # noqa: E402
from nofill import nofill  # noqa: E402
driver2x(ly); chain12(ly); chainres(ly); tunebias(ly); nofill(ly, top)
prune()
# ---- separate supply wires for the digital part, the DAC, the phase detector, the pump and the bias block (2027-01-01)
from starwire import apply as starwire  # noqa: E402
starwire(ly, top)
# ---- less noise from the VCO supply regulator (2027-01-01)
from regquiet import apply as regquiet  # noqa: E402
regquiet(ly, top)
from tidy import tidy  # noqa: E402
tidy(ly)
assert len(ly.top_cells()) == 1
ly.write(DST)
print("wrote", DST, top.dbbox())
