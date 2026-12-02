#!/usr/bin/env python3
"""
TRKDAC (2026-12-01, user: "Start the layout"): the VTUNE DAC's ladder drivers run from VREF, a buffered copy of
VDD_VCO, instead of 3.3 V (design study sim/signoff/trackdac.py, trackbuf.py, trackgfsk.py; sizes WS=4 LZ=5 NF=10 CF=22).

  DRV9   9 drivers (DRVT): IN -> N1 0.5 / P1 1.5 (3.3 V inverter, node A) -> N2 2 x 2 / P2 4 x 4 um (inverter at VREF) -> OUT
         all L 0.28 um, 3.3 V devices.  Bands (bottom -> top): OUT pins (M4 pads), VSS taps, NMOS, VDD n-well (P1),
         VREF n-well (P2).  Inputs enter on Metal4 tracks from the west edge; outputs leave at the bottom edge.
  BUF    TRKBUF: NMOS-input 5T amplifier (pair 4/0.5, mirror 4/0.5, tail 4/1, bias diode 2/1 fed by 6 x 20 um
         ppolyf_u_1k from VDD), output PMOS 5 x 8 / 0.28 (drawn 10 x 4) with a 4/1 NMOS pull-down, Miller 22 x 22 um
         MIM-B + 5 um strip, input filter 10 x 20 um strips + 22 x 22 um MOS cap, output 32 x 32 um MOS cap.
         Unity-gain follower: VREF = OUT = FB follows IN (VDD_VCO, the "VSEN" pin).

Writes layout/trk/out/TRKDAC.{gds,spice,json}.  Cell origin = lower-left of DRV9.
    python3 build_trk.py [drv]      (drv: the driver block alone, cell TRK_DRV9, for a quick check)
"""
import json
import os
import sys
import klayout.db as db
HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.dirname(HERE)
sys.path.insert(0, L)
from geom import Canvas, um  # noqa: E402
import pdkcells as P  # noqa: E402
from acell import Fet, RChain, Router, Term, MimComb5, taps_row, bbox, boxes, snap, frange  # noqa: E402
import lm  # noqa: E402

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------------------------------------- driver block
DW = 5.6            # driver pitch
X0 = 0.6            # first driver origin
ND = 9
Y_N, Y_P1, Y_P2 = 2.5, 5.6, 10.3          # device origins (NMOS top-gate, PMOS bottom-gate)
Y_TVSS, Y_TVDD, Y_TVREF = 1.5, 7.9, 15.05  # tap rows
Y_OUTPIN = 0.4                            # OUT pins: M3 + v3 + M4 pad
IN_TRACK0, IN_PITCH = 1.05, 0.56          # input M4 tracks (from the west edge)


def stack12(cv, x, y):
    """v1 + v2 with M1 / M2 / M3 pads"""
    cv.pad("m1", x, y); cv.pad("v1", x, y, 0.26); cv.pad("m2", x, y); cv.pad("v2", x, y, 0.26); cv.pad("m3", x, y)


def build_drv9(cv):
    ly = cv.ly
    n1 = P.nfet(ly, 0.5, l=0.28, nf=1, gate="top")
    n2 = P.nfet(ly, 2.0, l=0.28, nf=2, gate="top")
    p1 = P.pfet(ly, 1.5, l=0.28, nf=1, gate="bottom")
    p2 = P.pfet(ly, 4.0, l=0.28, nf=4, gate="bottom")
    spice, pins = [], {}
    xr = X0 + (ND - 1) * DW + 5.0                       # east end of the block
    for i in range(ND):
        xd = X0 + i * DW
        cv.place(n1, xd + 0.5, Y_N)
        cv.place(n2, xd + 2.5, Y_N)
        cv.place(p1, xd + 0.5, Y_P1)
        cv.place(p2, xd + 0.9, Y_P2)
        cv.rect("nplus", xd + 0.5 - 0.59, Y_N - 0.24, xd + 2.5 + 2.05, Y_N + 2.24)   # N1 / N2 implants merged (NP.2)
        xi, xa, xo = xd + 0.83, xd + 1.60, xd + 3.23
        # IN: N1 gate pad (centre xd+0.83, Y_N+0.98) and P1 gate pad (xd+0.83, Y_P1-0.49) on the IN column
        yin = IN_TRACK0 + i * IN_PITCH
        stack12(cv, xi, Y_N + 0.98)
        stack12(cv, xi, Y_P1 - 0.49)
        cv.vline("m3", xi, min(yin, Y_N + 0.98), max(yin, Y_P1 - 0.49), w=0.40)
        # via3 inside the 0.28 um track (no pad: the next track is 0.56 um above); the track runs 0.25 um past it
        # (V3: < 0.04 um overlap on two sides needs >= 0.06 um on the other two)
        cv.pad("m3", xi, yin); cv.pad("v3", xi, yin, 0.26)
        cv.rect("m4", 0.0, yin - 0.14, xi + 0.25, yin + 0.14)    # input track to the west edge
        cv.rect("m3", 0.0, yin - 0.14, 0.6, yin + 0.14)          # pin: M3 stub (M3.3 area) + via3 at the west edge
        cv.pad("v3", 0.25, yin, 0.26)
        pins[f"IN{i}"] = (0.25, yin)
        # A: N1 drain (xd+1.37), P1 drain (xd+1.39) -> M2 stubs to the A column; N2 gate bar, P2 gate bar
        for xs, ys in ((xd + 1.37, Y_N + 0.25), (xd + 1.39, Y_P1 + 0.75)):
            cv.pad("m1", xs, ys); cv.pad("v1", xs, ys, 0.26)
            cv.hline("m2", xs, xa, ys, w=0.40)
            cv.pad("v2", xa, ys, 0.26); cv.pad("m3", xa, ys)
        cv.rect("m1", xd + 2.64, Y_N + 2.29, xd + 3.82, Y_N + 2.67)          # N2 gate pads joined
        yg = Y_N + 2.48
        cv.pad("v1", xd + 2.83, yg, 0.26); cv.pad("m2", xd + 2.83, yg)
        cv.hline("m2", xa, xd + 2.83, yg, w=0.40)
        cv.pad("v2", xa, yg, 0.26); cv.pad("m3", xa, yg)
        cv.rect("m1", xd + 1.04, Y_P2 - 0.68, xd + 3.82, Y_P2 - 0.30)        # P2 gate pads joined
        stack12(cv, xa, Y_P2 - 0.49)
        cv.vline("m3", xa, Y_N + 0.25, Y_P2 - 0.49, w=0.28)
        # OUT: N2 drain (xd+3.23) and the two P2 drains (xd+1.63, xd+3.23)
        stack12(cv, xo, Y_N + 1.0)
        yb = Y_P2 + 2.0
        for xs in (xd + 1.63, xd + 3.23):
            cv.pad("m1", xs, yb); cv.pad("v1", xs, yb, 0.26)
        cv.hline("m2", xd + 1.63, xo, yb, w=0.40)
        cv.pad("v2", xo, yb, 0.26); cv.pad("m3", xo, yb)
        cv.vline("m3", xo, Y_OUTPIN, yb, w=0.28)
        cv.pad("m3", xo, Y_OUTPIN); cv.pad("v3", xo, Y_OUTPIN, 0.26); cv.pad("m4", xo, Y_OUTPIN)
        pins[f"OUT{i}"] = (xo, Y_OUTPIN)
        # sources to the tap rails
        for xs0, xs1 in ((xd + 0.10, xd + 0.48),):                          # N1 source down
            cv.rect("m1", xs0, Y_TVSS, xs1, Y_N + 0.44)
        for xs0 in (xd + 2.10, xd + 3.98):                                    # N2 sources down
            cv.rect("m1", xs0, Y_TVSS, xs0 + 0.38, Y_N + 1.7)
        cv.rect("m1", xd + 0.08, Y_P1 + 0.305, xd + 0.46, Y_TVDD)            # P1 source up
        for xs0 in (xd + 0.48, xd + 2.24, xd + 4.00):                         # P2 sources up
            cv.rect("m1", xs0, Y_P2 + 0.28, xs0 + 0.38, Y_TVREF)
        spice += [f"XN1_{i} A{i} IN{i} VSS VSS nfet_03v3 w=0.5u l=0.28u",
                  f"XP1_{i} A{i} IN{i} VDD VDD pfet_03v3 w=1.5u l=0.28u"]
        spice += [f"XN2_{i}_{k} OUT{i} A{i} VSS VSS nfet_03v3 w=2u l=0.28u" for k in range(2)]
        spice += [f"XP2_{i}_{k} OUT{i} A{i} VREF VREF pfet_03v3 w=4u l=0.28u" for k in range(4)]
    # tap rows (M1 rail + M2 rail with via1s), n-well bands
    for y, kind in ((Y_TVSS, "p"), (Y_TVDD, "n"), (Y_TVREF, "n")):
        taps_row(cv, kind, X0 + 0.3, xr - 0.6, y, pitch=2.8)
        cv.rect("m1", X0 - 0.2, y - 0.2, xr, y + 0.2)
        w2 = 0.8 if y == Y_TVREF else 0.4
        cv.rect("m2", X0 - 0.2, y - w2 / 2, xr, y + w2 / 2)
        x = X0 + 0.2
        while x < xr - 0.3:
            cv.pad("v1", x, y, 0.26)
            x += 1.0
    cv.rect("nwell", X0 - 0.6, Y_P1 - 0.44, xr + 0.3, Y_TVDD + 0.5)
    cv.rect("nwell", X0 - 0.6, Y_P2 - 0.44, xr + 0.3, Y_TVREF + 0.5)
    rails = {"VSS": (xr, Y_TVSS), "VDD": (xr, Y_TVDD), "VREF": (xr, Y_TVREF)}
    return spice, pins, rails, (0.0, 0.0, xr + 0.3, Y_TVREF + 0.5)


def drv_only():
    ly = db.Layout(); ly.dbu = 0.001
    top = ly.create_cell("TRK_DRV9")
    cv = Canvas(ly, top)
    spice, pins, rails, bb = build_drv9(cv)
    for n, (x, y) in pins.items():
        cv.label("m3t" if n.startswith("IN") else "m4t", n, x, y)
    for n, (x, y) in rails.items():
        cv.label("m2t", n, x - 0.3, y)
    ports = " ".join([f"IN{i}" for i in range(ND)] + [f"OUT{i}" for i in range(ND)] + ["VDD", "VREF", "VSS"])
    for c in list(ly.top_cells()):
        if c.cell_index() != top.cell_index():
            ly.delete_cell(c.cell_index())
    ly.write(os.path.join(OUT, "TRK_DRV9.gds"))
    open(os.path.join(OUT, "TRK_DRV9.spice"), "w", newline="\n").write(
        f".subckt TRK_DRV9 {ports}\n" + "\n".join(spice) + "\n.ends TRK_DRV9\n")
    print("TRK_DRV9 bbox", [round(v, 2) for v in bbox(ly, top)])


# ---------------------------------------------------------------------------------------------- buffer + assembly
W_CELL = 161.6          # TRKDAC east edge (PLL x -80.4 with the origin at -242.0)
H_CELL = 39.6           # top (PLL y 150.1 with the origin at 110.5; the pad band starts at 150.82)
NROW = [("MB", "n", 2, 1, 1, "NB", "NB", "VSS"), ("MT", "n", 4, 1, 1, "T", "NB", "VSS"),
        ("M1", "n", 4, 0.5, 1, "G", "INF", "T"), ("M2", "n", 4, 0.5, 1, "X", "VREF", "T"),
        ("MS", "n", 4, 1, 1, "VREF", "NB", "VSS")]
PROW = [("M3", "p", 4, 0.5, 1, "X", "X", "VDD"), ("M4", "p", 4, 0.5, 1, "G", "X", "VDD"),
        ("MP", "p", 40, 0.28, 10, "VREF", "G", "VDD")]


def build_trkdac():
    from build_bias import place_row
    from build_reg import decap_row
    ly = db.Layout(); ly.dbu = 0.001
    top = ly.create_cell("TRKDAC")
    cv = Canvas(ly, top)
    dspice, pins, rails, dbb = build_drv9(cv)
    RAILX = {"VSS": 51.6, "VDD": 53.0, "VREF": 54.4}          # one router column each, 1.4 um apart
    for net, (x, y) in rails.items():                       # rails reach the router columns east of the block
        cv.rect("m2", x - 0.5, y - 0.2, RAILX[net] + 0.4, y + 0.2)
    # bias resistor above the drivers: RB (VDD -> b3 -> NB, 2 x 3 x 20 um).  The input filter (RF + CF) is the separate
    # cell TRKSEN next to VDD_VCO, so the long wire to this cell carries the filtered node INF, not VDD_VCO itself
    rba = RChain(cv, 3, 20.0, 3.2, 31.0, "RBA", "VDD", "B3")
    rbb = RChain(cv, 3, 20.0, 27.2, 31.0, "RBB", "B3", "NB")
    chains = [rba, rbb]
    # output capacitor CL (32 x 32 um cap_nmos, gate = VREF) with the Miller MIM CC (22 x 22 um) on top of it
    ucl, tcl, bcl = decap_row(cv, 55.9, 55.9 + 33.5, 3.0, 32.0, 32.0, gate_net="VREF")
    assert len(ucl) == 1, ucl
    xm = snap((bcl[0] + bcl[2]) / 2 - 11.0 + 1.6)          # off centre: its bottom-tab column clears CL's gate column
    cc = MimComb5(cv, 1, 22.0, 22.0, xm, snap(bcl[1] + 5.4), "Z", "VREF", name="CC")
    # transistors: one row, NMOS (substrate taps below) then PMOS in an n-well (n-well taps below), so every router
    # column runs straight up from its device
    taps_n = taps_row(cv, "p", 92.4, 106.0, 1.6, pitch=3.0)
    nrow = place_row(cv, NROW, 92.4, 106.4, 3.0)
    prow = place_row(cv, PROW, 109.8, 127.8, 3.0)
    pmax = max(f.bb[3] for f in nrow + prow)
    cv.rect("nwell", 108.8, 0.9, 128.8, max(f.bb[3] for f in prow) + 0.3)
    taps_p = taps_row(cv, "n", 109.8, 127.8, 1.6, pitch=3.0)
    rz = RChain(cv, 1, 5.0, 133.0, 12.0, "RZ", "Z", "G")                     # Miller zero strip
    chains.append(rz)
    # ---- router ------------------------------------------------------------------------------------------
    r = Router(cv, 0.6, H_CELL - 0.4, 0.0, W_CELL)
    r.blockage("m3", (0.0, 0.0, 50.9, 16.1), None)          # the driver block's columns
    r.blockage("m4", (0.0, 0.0, 49.0, 6.4), None)           # its input tracks and output pin pads
    for f in nrow + prow:
        r.add(f.terms())
    for c in chains:                                        # chain body taps: their own track (VSSH), strapped to VSS below
        r.add(c.terms(sub="VSSH", stub=2.0, tap=True))
    r.add(tcl)
    cc.hook(r)
    r.fixed_track["VREF"] = 38.4                          # above the MIM: its bottom-plate link and CL's gate share a column
    for net, (x, y) in rails.items():
        r.add([Term(net, [RAILX[net]], y, "m2", "drv." + net)])
    r.add([Term("VSS", frange(x - 1.0, x + 1.0), 1.6, "m1", "ptap") for x in taps_n[1::3]])
    r.add([Term("VDD", frange(x - 1.0, x + 1.0), 1.6, "m1", "ntap") for x in taps_p[1::3]])
    for net in ("INF", "VDD", "VSS"):                        # pins at the east edge
        r.extra_track_x.setdefault(net, []).append(W_CELL - 0.6)
    r.extra_track_x.setdefault("VSSH", []).append(W_CELL - 1.6)
    trk = r.solve()
    xs_ = W_CELL - 1.6                                       # VSSH -> VSS strap (M3) at the east edge
    for net in ("VSS", "VSSH"):
        cv.pad("m3", xs_, trk[net]); cv.pad("v3", xs_, trk[net], 0.26); cv.pad("m4", xs_, trk[net])
    cv.vline("m3", xs_, trk["VSS"], trk["VSSH"], w=0.40)
    # the ladder current runs on the VREF and VSS tracks: widen them to 1.2 um (about 5 and 7 ohm end to end)
    m4 = db.Region(top.shapes(ly.layer(46, 0))).merged()
    for net in ("VREF", "VSS"):
        y = trk[net]
        line = [p.bbox() for p in m4.each() if p.bbox().bottom <= um(y) - 100 and p.bbox().top >= um(y) + 100
                and p.bbox().width() > um(5.0) and p.bbox().left >= um(50.0)]       # not the driver input tracks
        xa, xb = min(b.left for b in line) / 1e3, max(b.right for b in line) / 1e3
        cv.rect("m4", xa, y - 0.6, xb, y + 0.6)
        print(f"{net} track widened: x {xa:.2f} .. {xb:.2f}")
    cc.finish()
    print("tracks", {k: round(v, 2) for k, v in sorted(trk.items(), key=lambda kv: kv[1])})
    # pins: M4 track ends -> via4 -> 0.8 um Metal5 pad (east edge); driver pins as drawn (M3 / M4)
    land = {}
    for net in ("INF", "VDD", "VSS"):
        x, y = W_CELL - 0.6, trk[net]
        cv.pad("m4", x, y); cv.pad("v4", x, y, 0.26); cv.rect("m5", x - 0.4, y - 0.4, x + 0.4, y + 0.4)
        cv.label("m5t", net, x, y)
        land[net] = (x, y)
    for n, (x, y) in pins.items():
        cv.label("m3t" if n.startswith("IN") else "m4t", "D" + n, x, y)
        land["D" + n] = (x, y)
    # ---- netlist -----------------------------------------------------------------------------------------
    sp = list(dspice)
    for f in nrow + prow:
        w, l_, nf, kind = f.spec
        model, body = ("nfet_03v3", "VSS") if kind == "n" else ("pfet_03v3", "VDD")
        for i in range(nf):
            sp.append(f"X{f.name}_{i} {f.nets['d']} {f.nets['g']} {f.nets['s']} {body} {model} w={w / nf:g}u l={l_:g}u")
    for c in chains:
        sp += c.spice()
    sp.append("XCL VREF VSS cap_nmos_03v3 c_width=32u c_length=32u")
    sp += cc.spice()
    sp = [s.replace(" IN", " DIN").replace(" OUT", " DOUT") if s.startswith(("XN1_", "XP1_", "XN2_", "XP2_")) else s for s in sp]
    ports = " ".join([f"DIN{i}" for i in range(ND)] + [f"DOUT{i}" for i in range(ND)] + ["INF", "VDD", "VSS"])
    for c in list(ly.top_cells()):
        if c.cell_index() != top.cell_index():
            ly.delete_cell(c.cell_index())
    ly.write(os.path.join(OUT, "TRKDAC.gds"))
    open(os.path.join(OUT, "TRKDAC.spice"), "w", newline="\n").write(
        f".subckt TRKDAC {ports}\n" + "\n".join(sp) + "\n.ends TRKDAC\n")
    b = top.dbbox()
    json.dump({"land": land, "bbox": [b.left, b.bottom, b.right, b.top], "tracks": trk},
              open(os.path.join(OUT, "TRKDAC.json"), "w"), indent=1)
    print(f"TRKDAC bbox {b.left:.2f},{b.bottom:.2f} .. {b.right:.2f},{b.top:.2f}; CL {bcl}, MIM at {xm}")


def build_trksen():
    """TRKSEN: the buffer's input filter next to VDD_VCO: RF 10 x 20 um ppolyf_u_1k (VSEN -> INF) and CF 22 x 22 um
    cap_nmos (INF -> VSS).  Pins (Metal4 track ends at the west edge): VSEN (bottom), VSS, INF (top, + Metal5 pad)."""
    from build_reg import decap_row
    P._cache.clear()                                        # pdkcells caches cells of the previous layout
    ly = db.Layout(); ly.dbu = 0.001
    top = ly.create_cell("TRKSEN")
    cv = Canvas(ly, top)
    rf = RChain(cv, 10, 20.0, 4.2, 1.6, "RF", "VSEN", "INF")
    ucf, tcf, bcf = decap_row(cv, 2.6, 2.6 + 23.5, 30.4, 22.0, 22.0, gate_net="INF")
    assert len(ucf) == 1, ucf
    h = snap(bcf[3] + 1.6)
    r = Router(cv, 0.6, h, 0.0, 27.0)
    r.add(rf.terms(sub="VSS", stub=2.0, tap=True))
    r.add(tcf)
    r.fixed_track.update({"VSEN": 1.0, "VSS": 2.6, "INF": h - 0.6})
    for net in ("VSEN", "VSS", "INF"):
        r.extra_track_x.setdefault(net, []).append(0.4)
    trk = r.solve()
    land = {}
    for net in ("VSEN", "VSS", "INF"):
        x, y = 0.4, trk[net]
        if net == "INF":
            cv.pad("m4", x, y); cv.pad("v4", x, y, 0.26); cv.rect("m5", x - 0.4, y - 0.4, x + 0.4, y + 0.4)
        cv.label("m5t" if net == "INF" else "m4t", net, x, y)
        land[net] = (x, y)
    sp = rf.spice() + ["XCF INF VSS cap_nmos_03v3 c_width=22u c_length=22u"]
    for c in list(ly.top_cells()):
        if c.cell_index() != top.cell_index():
            ly.delete_cell(c.cell_index())
    ly.write(os.path.join(OUT, "TRKSEN.gds"))
    open(os.path.join(OUT, "TRKSEN.spice"), "w", newline="\n").write(
        ".subckt TRKSEN VSEN INF VSS\n" + "\n".join(sp) + "\n.ends TRKSEN\n")
    b = top.dbbox()
    json.dump({"land": land, "bbox": [b.left, b.bottom, b.right, b.top], "tracks": trk},
              open(os.path.join(OUT, "TRKSEN.json"), "w"), indent=1)
    print(f"TRKSEN bbox {b.left:.2f},{b.bottom:.2f} .. {b.right:.2f},{b.top:.2f}; tracks {trk}")


if __name__ == "__main__":
    if sys.argv[1:] == ["drv"]:
        drv_only()
    else:
        build_trkdac()
        build_trksen()
