#!/usr/bin/env python3
"""
PLL_C5: 5LM top-level routing of E03 (2026-11-28; the Chipathon shuttle is Metal1..Metal5, no MetalTop).

Same floorplan logic as PLL_C3 (FLOOR=c2 + PINS8; build_top / floor_c2 with lm.LM5: 5LM cells from layout/lm5, the
taller regulator, a 14 um tx - filter channel) and the same pin / landing tables (route_top: PINS, TS_LAND, P8_LAND,
glue LEF pins).  Changes for 5LM:
  * pin escapes end on Metal5 (esc.Router, the A01 escape A* for 5 metals; MIM-B bottom plates are Metal4)
  * the raster router runs on Metal4 / Metal5 (route_top.Grid with RL / RH = m4 / m5)
  * hand routes: CORE_CLK on M5 through the opening between the prescaler's VSS M5 fingers at x -7.66 / -5.64,
    VDD_VCO on M5 from the regulator's VOUT (M4) up past VTN and into the VCO through the open top-right side of
    its VTUNE ring (the 6LM MetalTop L-strap crossed the ring), MC / RF_DRV1 / VCTRL / tail-island VSS unchanged
  * the E03 pins (ANT / vss / v_ctrl / vdd / clk / reset_n) are Metal5 straps / pads to the top edge
Writes layout/lm5/PLL_C5.gds + pins_c5.json.
"""
import json
import os
import sys
import numpy as np
import klayout.db as db

for _k, _v in (("FLOOR", "c2"), ("PFD_VARIANT", "ts"), ("LF_VARIANT", "c10")):
    os.environ.setdefault(_k, _v)
import lm  # noqa: E402
assert lm.LM5, "route5.py is the 5LM flow"
import build_top as BT  # noqa: E402
import route_top as RT  # noqa: E402
from route_top import Draw, Grid, RL, RH, LAY, U, RouteFail  # noqa: E402
import esc  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = lm.OUT
T = BT.TOP_Y
HR = {}
LAND_Z = {}                                     # (net, x, y) -> grid layer of an escape landing (0 = M4, default 1 = M5)
# pins whose escape stops on M4: glue_a's west-edge fine_code pins sit between its Metal5 power straps
M4_ESC = lambda blk, net: blk == "glue_a" and net.startswith("FINE_CODE")      # noqa: E731
VIA_LH = "v4"                                   # via between RL (m4) and RH (m5)
# 5LM Metal5 is the 11 kA top metal: space 0.46 um (MT.2a), 0.6 um to wide metal (> 10 x 10 um, MT.2b).  The 6LM grid
# kept 0.70 um (MetalTop); 0.55 um plus +0.1 um around wide obstacles (below) frees landings next to other pads.
Grid.SP = {RL: 0.40, RH: 0.55}


def stack4(d, x, y, lo, hi, net, pad=0.40):
    """via stack with `pad` pads on M1..M4 (Draw.stack uses 0.6 um on M4) and a 0.8 um M5 pad (MT.4 area)"""
    MET, VIA = ["m1", "m2", "m3", "m4", "m5"], ["v1", "v2", "v3", "v4"]
    i0, i1 = MET.index(lo), MET.index(hi)
    for i in range(i0, i1 + 1):
        p = 0.80 if MET[i] == "m5" else pad
        d.rect(MET[i], x - p / 2, y - p / 2, x + p / 2, y + p / 2, net)
    for i in range(i0, i1):
        d.rect(VIA[i], x - 0.13, y - 0.13, x + 0.13, y + 0.13, net)


def cpt(block, x, y):
    """cell-local point of a placed block -> top frame"""
    g, c, rot, mir, dx, dy = BT.PLACE[block]
    p = db.DCplxTrans(1.0, rot * 90.0, mir, dx, dy) * db.DPoint(x, y)
    return round(p.x, 3), round(p.y, 3)


def label_pt(block, name):
    """first text 'name' of a block's GDS (cell frame) -> top frame"""
    ly = db.Layout(); ly.read(BT.PLACE[block][0])
    c = ly.cell(BT.PLACE[block][1])
    for li in ly.layer_indexes():
        for s in c.shapes(li).each():
            if s.is_text() and s.text.string == name:
                return cpt(block, s.text.x * ly.dbu, s.text.y * ly.dbu)
    raise KeyError((block, name))


# ------------------------------------------------------------------------------------------------- hand routes
def ts_ports5(d):
    """TS_PFD boundary ports (M4 in the 5LM cell) up to M5; their metal is own-net for the grid router"""
    vnet = "PFD_FB" if FDBK_MUX else "FB_1M"
    for pin, net in (("R", "REF_1M"), ("V", vnet), ("UPB", "UPB"), ("DN", "DN"), ("3v3", "VDD"), ("vss", "VSS")):
        x, y = BT.ts_pt(pin)
        near = db.Box(round((x - 1.2) * U), round((y - 1.2) * U), round((x + 1.2) * U), round((y + 1.2) * U))
        if db.Region(d.top.begin_shapes_rec_touching(d.ly.layer(*LAY[VIA_LH]), near)).is_empty():
            d.stack(x, y, RL, RH, net)
        else:
            d.rect(RL, x - 0.3, y - 0.3, x + 0.3, y + 0.3, net)
            d.rect(RH, x - 0.4, y - 0.4, x + 0.4, y + 0.4, net)
        win = db.Box(round((x - 1.5) * U), round((y - 0.5) * U), round((x + 1.5) * U), round((y + 2.0) * U))
        for l in (RL, RH):
            for p in (db.Region(d.top.begin_shapes_rec_touching(d.ly.layer(*LAY[l]), win)) & db.Region(win)).each():
                bb = p.bbox()
                d.shapes.append((l, (bb.left / U, bb.bottom / U, bb.right / U, bb.top / U), net))


def hand_routes5(d):
    mv = BT.mv
    # CORE_CLK: VCO CORE_CLK M1 bar -> M5, north to y 23.0 (the prescaler's VSS M5 finger at x -8.26 .. -7.66 starts
    # at y 24.61), east into the 2.0 um opening between the fingers (x -7.66 / -5.64), north to y 26.91, M4 jog to the
    # prescaler CLK_IN (M2, -7.0 26.91)
    d.stack(-8.1, 14.99, "m1", "m5", "CORE_CLK", pad=0.38)
    d.wire("m5", (-8.1, 14.99), (-8.1, 23.0), 0.8, "CORE_CLK")
    d.wire("m5", (-8.1, 23.0), (-6.65, 23.0), 0.8, "CORE_CLK")
    d.wire("m5", (-6.65, 23.0), (-6.65, 26.91), 0.8, "CORE_CLK")
    d.stack(-6.65, 26.91, "m4", "m5", "CORE_CLK")
    d.wire("m4", (-6.65, 26.91), (-7.0, 26.91), 0.60, "CORE_CLK")
    d.stack(-7.0, 26.91, "m2", "m4", "CORE_CLK")
    # MC (as PLL_C2): prescaler MC pad (M2, -4.71 24.26) -> M4 west at y 23.90 -> north at x -15.6 (the VCO's
    # CORE_CLK-fix MIM was moved 2.6 um west for this: >= 1.2 um off its M4 bottom plate) -> east at y 44.38 ->
    # divider modulus_33 (M3)
    px, py = mv("divider", 22.28, 24.26)
    xc, yr = -15.6, 44.38
    d.stack(-4.71, 24.26, "m2", "m4", "MC")
    d.wire("m4", (-4.71, 24.26), (-4.71, 23.90), 0.40, "MC")
    d.wire("m4", (-4.71, 23.90), (xc, 23.90), 0.40, "MC")
    d.wire("m4", (xc, 23.90), (xc, yr), 0.40, "MC")
    d.wire("m4", (xc, yr), (px, yr), 0.40, "MC")
    d.wire("m4", (px, yr), (px, py), 0.40, "MC")
    d.stack(px, py, "m3", "m4", "MC")
    HR["MC"] = (xc, 34.0)
    # FB_1M: divider clk_feedback (M3) -> stub out of the divider -> M5; grid to TS_PFD V and glue_b fb_1m
    a, b = mv("divider", 73.56, 32.10), mv("divider", 76.60, 32.10)
    d.wire("m3", a, b, 0.40, "FB_1M")
    d.stack(*b, "m3", "m5", "FB_1M")
    ts_ports5(d)
    # RF_DRV1 (unchanged): VCO doubler output -> M3 west to the chain's S1 gate pin
    d.stack(-19.6, RT.RF_PIN[1], "m1", "m3", "RF_DRV1")
    d.wire("m3", (-19.6, RT.RF_PIN[1]), RT.RF_PIN, 0.28, "RF_DRV1")
    # VDD_VCO: regulator VOUT pin strip (M4, rotated: x vo-1.0 .. vo+1.2, top end 1 um above the label) -> M4 out of the
    # regulator top edge -> 2 x 2 via4 -> M5 strap north (east of the VTN resistor array) to y 8 .. 10 -> west over
    # VTN and into the VCO above its VTUNE ring's east side (ring top ~5.9) -> south to the VCO VDD landing (M4 -2.6 -1.85)
    vx, vy = label_pt("reg", "VOUT")
    x0, x1 = vx - 1.0, vx + 1.2
    d.rect("m4", x0, vy + 0.4, x1, -10.2, "VDD_VCO")
    for xx in (x0 + 0.6, x1 - 0.6):
        for yy in (-11.1, -10.5):
            d.rect(VIA_LH, xx - 0.13, yy - 0.13, xx + 0.13, yy + 0.13, "VDD_VCO")
    d.rect("m5", x0, -11.45, x1, 10.0, "VDD_VCO")
    d.rect("m5", -3.6, 8.0, x1, 10.0, "VDD_VCO")
    d.rect("m5", -3.6, -2.45, -1.6, 10.0, "VDD_VCO")
    stack4(d, -2.60, -1.85, "m4", "m5", "VDD_VCO")         # 0.4 um M4 pad: VSS plate 0.26 um below
    HR["VDD_VCO"] = (-2.6, 5.0)
    # VSS for the VCO prescaler-buffer tail island (unchanged)
    d.wire("m4", (-3.0, 7.30), (-3.0, 11.70), 0.40, "VSS")
    # VCTRL: loop-filter riser M4 tap -> M4 east -> the rotated regulator's VCTRL track (cell y 11.8)
    lx, ly_ = mv("lf", 152.70, -89.47)
    tx_ = BT.FC.R_RIGHT - BT.FC.REG_TOP + 11.8
    d.wire("m4", (lx, ly_), (tx_, ly_), 0.40, "VCTRL")
    HR["VCTRL"] = (round((lx + tx_) / 2, 3), ly_)


def fine_code_bus(d):
    """FINE_CODE[7:0]: tx bottom-edge pins (M2, 1.12 um apart for bits 3 / 2 / 4) -> glue_a west-edge pins (M3), hand
    routed (the raster grid cannot fan out the 1.12 um pitch):  M2 straight down out of the tx -> via2 / via3 -> M4
    east below the die (one level per bit, 0.75 um apart) -> via4 -> M5 column up the tx - filter channel (1.5 um
    pitch; west -> east = bit 7 .. 0, so every bit's top run only crosses columns that have already ended) -> M5 east
    at the glue_a pin's y -> M5 -> M3 stack just outside glue_a -> M3 onto the pin."""
    TX = BT.PLACE["tx"][4:6]
    fcx = RT._FCX                                           # tx LEF fine_code[i] x centres (tx-local)
    ga = RT.GL["glue_a"]
    xs = {i: round(TX[0] + fcx[i], 3) for i in range(8)}
    tx_bot = TX[1]
    lf_w = BT.FC.box("lf").left
    cols = {i: round(lf_w - 2.0 - 1.5 * i, 3) for i in range(8)}          # bit 0 east-most (lowest glue pin)
    order = sorted(range(8), key=lambda i: xs[i])                          # pins west -> east
    for r_, i in enumerate(order):
        x, yb = xs[i], round(tx_bot - 1.2 - 0.75 * r_, 3)
        net = f"FINE_CODE[{i}]"
        d.rect("m2", x - 0.28, yb - 0.2, x + 0.28, tx_bot + 0.56, net)       # pin rect is y 0 .. 0.56 (tx-local)
        stack4(d, x, yb, "m2", "m4", net)
        d.wire("m4", (x, yb), (cols[i], yb), 0.40, net)
        stack4(d, cols[i], yb, "m4", "m5", net)
        lv, gx, gy = ga[f"fine_code[{i}]"]
        d.wire("m5", (cols[i], yb), (cols[i], gy), 0.8, net)
        xe = round(lf_w + 1.18, 3)                                          # 0.8 um M5 pad ends 1.4 um off glue_a
        d.wire("m5", (cols[i], gy), (xe, gy), 0.8, net)
        d.stack(xe, gy, "m3", "m5", net)
        d.wire("m3", (xe, gy), (gx, gy), 0.40, net)
    HR["FINE_CODE"] = {f"FINE_CODE[{i}]": (cols[i], 0.0) for i in range(8)}


# ------------------------------------------------------------------------------------------------- E03 pins
GA_E = BT.PLACE["glue_a"][4] + 46.0                        # glue_a east edge
BPAD = {"VDD": (-60.0, 3.0), "CLK_8M": (round(GA_E + 5.0, 3), 1.0), "RST_N": (round(GA_E + 11.0, 3), 1.0)}
# clk_fdbk is a bidirectional pad (info.yaml): the pad frame connects its Y output to <name>_IN.  E03 only drives the pad
# (clk_fdbk_OUT + controls); clk_fdbk_IN is an unconnected Metal5 pin pad so the pad's Y has a user-side landing.
FDBK_IN_X = -20.0
# glue_b r2 (user 2026-11-29: "connect it to the input of the phase detector", strapped at reset): the pad's Y lands on
# glue_b's fdbk_in (Metal2, top edge, extended to the frame like the ties); glue_b's pfd_fb drives TS_PFD V (net
# PFD_FB), FB_1M = divider -> glue_b only.  No Metal5 clk_fdbk_IN stub then.
FDBK_MUX = "pfd_fb" in RT.GL["glue_b"]
# Final chip (padring v9): E03 = block type CV7 (NW), 705 x 1110 um, its pads on the chip's north side above it.  The
# PR boundary (0/0) is that frame; the design sits at its top: frame top FRAME_TOP = the old top edge + an 8 um band
# that carries the v_ctrl strap, every pin is extended straight up to the frame's top edge.  X0 puts ANT (x -32.75)
# under pad N12 (~553.5 um from the block's west edge in the v9 floorplan, 99.5 um pad pitch).
BAND = 8.0
# PADGROUPS (user 2026-11-30): every pin of a pad ends under that pad on Metal5, grouped at 3 um pitch around the pad
# centre (v9 floorplan, 99.5 um pitch, ANT under N12 at block x 555.75): N08 reset_n, N09 clk, N10 clk_fdbk, N11 Tx with
# their controls.  vss / vdd / ANT / v_ctrl stay (vss on the PA ground strap; the pad ring ties vss / vdd to its
# DVSS / DVDD rails).  The pins run in a 40 um band above the design: source -> Metal4 track (one per net) -> Metal5 up.
PADGROUPS = os.environ.get("PADGROUPS", "1") == "1"
if PADGROUPS:
    BAND = 80.0                 # signal tracks T+7..T+36, supply bars T+40..T+76 (supply_bars5)
FRAME_TOP = round(T + BAND, 3)
FRAME_X0 = -588.5
FRAME = (FRAME_X0, round(FRAME_TOP - 1110.0, 3), FRAME_X0 + 705.0, FRAME_TOP)
RFRAME = FRAME                                                 # area of the grid router (kept, so its routes do not change)
# the padframe's connections (padpins.py): every pin ends on Metal2 exactly on its pad terminal.  PADFRAME=v9 (default, user
# 2026-12-01): the Chip 13 floorplan v9, block CV7, 705 x 1110 um, N07 .. N13, and v_ctrl in the top-left corner for the hand
# strap to N06.  PADFRAME=ev2: the organizers' public floorplan (EV2, 1005 x 605 um, N07 .. N14).  Neither moves the circuit:
# the v9 frame keeps its place (x -588.5: the design's left edge is at -587.55), so N12's centre is 3.25 um left of the ANT
# strap and only the ANT bar at the top edge moves there (power_fix5.py); in the EV2 frame ANT is centred on N13
EXACT = PADGROUPS
if EXACT:
    import padpins
    EVT = padpins.table()
    FRAME_X0 = {"v9": -588.5, "ev2": -685.25}[EVT["frame"]]
    FRAME = (FRAME_X0, round(FRAME_TOP - EVT["block"]["h"], 3), round(FRAME_X0 + EVT["block"]["w"], 3), FRAME_TOP)


def ev_rects(name):
    """the pad terminal's Metal2 rectangles of a pin: [(x1, x2)] in the PLL frame"""
    return [(round(a + FRAME_X0, 3), round(b + FRAME_X0, 3)) for l, a, b in EVT["pins"][name]["rects"] if l == "Metal2"]


def ev_x(name, k=0):
    a, b = ev_rects(name)[k]
    return round((a + b) / 2, 3)


# SLIM (user 2026-12-01: "way too many vias", vdd must not cross ANT, less vdd / vss metal): supply_slim5, both frames
SLIM = os.environ.get("SLIM", "1") == "1" and EXACT           # v9 and (user 2026-12-03) EV2
YBAND = round(T + 4.0, 3)                                      # v_ctrl M4 run in the band
HAND = EXACT and "v_ctrl" in EVT["hand"]                # v_ctrl by hand strap: its pin is the block's top-left corner
VCTL_X = round(FRAME_X0 + (6.0 if not EXACT else EVT["pins"]["v_ctrl"]["rects"][0][2] / 2 if HAND
                           else EVT["pins"]["v_ctrl"]["center"]), 3)
# v_ctrl now exposes VTUNE (user, final chip): VCR's input landing is a VTUNE landing (was VCTRL); VTUNE also lands on
# VTN's VTUNE Metal5 link (east end, x 32.03, y 3.6)
P8_LAND = ([(("VTUNE",) + t[1:]) if (t[1] == "vcr" and t[0] == "VCTRL") else t for t in RT.P8_LAND if t[1] != "pin"]
           + [(n, "pin", x, round(T - 1.6, 3)) for n, (x, w) in BPAD.items()]
           + [("VTUNE", "vtn", 32.03, 3.6)])
P8_LABELS = []
# M2 pins on the macros' top edges (glue ties, clk_fdbk_OUT, the tx uart_rx = Tx): extended to the frame edge
M2_PINS = [(n, x) for n, l, x, y in RT.P8_LABELS] + [("Tx", round(BT.mv("tx", RT.TX0[0] + 20.44, 0.0)[0], 3))]


PAD_PITCH = 99.5
PAD_X = {f"N{k:02d}": round(RFRAME[0] + 555.75 + (k - 12) * PAD_PITCH, 3) for k in range(6, 14)}          # v9 frame only
PAD_GROUPS = [("N09", ["clk", "clk_PU", "clk_PD"]), ("N08", ["reset_n", "reset_n_PU", "reset_n_PD"]),
              ("N11", ["Tx", "Tx_PU", "Tx_PD"]),
              ("N10", ["clk_fdbk_IN", "clk_fdbk_OUT", "clk_fdbk_OE", "clk_fdbk_IE", "clk_fdbk_PU", "clk_fdbk_PD",
                       "clk_fdbk_CS", "clk_fdbk_SL", "clk_fdbk_PDRV0", "clk_fdbk_PDRV1"])]


def pad_groups5(d, YT):
    """route every pin of pads N08..N11 into a group under its pad: source (Metal5 pin pad for clk / reset_n, the macros'
    Metal2 top-edge pins otherwise) -> its own Metal4 track in the band -> Metal5 up to the frame edge at the pad.
    clk / reset_n (Metal5 risers) take the lowest tracks, so every Metal5 drop starts above every riser.
    Returns {pin name: x of its Metal5 drop}."""
    src = {n: ("m2", x, n) for n, x in M2_PINS}
    src["clk"] = ("m5", BPAD["CLK_8M"][0], "CLK_8M")
    src["reset_n"] = ("m5", BPAD["RST_N"][0], "RST_N")
    tgt = {}
    for pad, names in PAD_GROUPS:
        for k, n in enumerate(names):
            tgt[n] = round(PAD_X[pad] + (k - (len(names) - 1) / 2) * 3.0, 3)
    order = ["clk", "reset_n"] + [n for _, ns in PAD_GROUPS for n in ns if n not in ("clk", "reset_n")]
    if EXACT:
        # Tx below reset_n (needed in the EV2 frame): reset_n's terminal (x -566.30) is next to the Tx riser (x -566.94), so its stub must start above
        # it.  The ten clk_fdbk nets keep their tracks (they cross the ANT corridor)
        fb = [n for n in order if n.startswith("clk_fdbk")]
        order = ["clk", "Tx", "Tx_PU", "Tx_PD", "clk_PU", "clk_PD", "reset_n", "reset_n_PU", "reset_n_PD"] + fb
        assert sorted(order) == sorted(src), (sorted(order), sorted(src))
        tgt = {n: ev_x(n) for n in order}
        # no Metal2 stub may run beside a source riser (Metal2, half width 0.28; its stack ends 0.4 above the track)
        ytr = {n: T + 7.0 + 1.6 * k for k, n in enumerate(order)}
        for a in order:
            for b in order:
                if a != b and src[b][0] == "m2" and abs(tgt[a] - src[b][1]) < 0.19 + 0.28 + 0.30 and ytr[a] < ytr[b] + 1.0:
                    raise RuntimeError(f"stub of {a} beside the riser of {b}")
    for k, n in enumerate(order):
        lay, xs, tag = src[n]
        xt, y = tgt[n], round(T + 7.0 + 1.6 * k, 3)
        if lay == "m5":
            d.rect("m5", xs - 0.5, T - 3.0, xs + 0.5, y + 0.4, tag)
            stack4(d, xs, y, "m4", "m5", tag)
        else:
            # antenna: the long Metal4 track reaches the gate (e.g. Tx -> the UART's uart_rx) only through a Metal5
            # jumper: M2 -> M5 at the source, 1.6 um on M5 toward the pad, then down to the track
            d.rect("m2", xs - 0.28, T - 0.56, xs + 0.28, y + 0.2, tag)
            stack4(d, xs, y, "m2", "m5", tag)
            xj = round(xs + (1.6 if xt > xs else -1.6), 3)
            d.wire("m5", (xs, y), (xj, y), 0.80, tag)
            stack4(d, xj, y, "m4", "m5", tag)
            xs = xj
        d.wire("m4", (xs, y), (xt, y), 0.60, tag)
        # the pad cells' core-side signal pins (A, Y, OE, IE, PU, PD, CS, SL, PDRV*, ASIG5V) and the chipathon pad routes
        # are Metal2: the pin ends on a 1 um Metal2 stub at the frame edge
        stack4(d, xt, y, "m2", "m4", tag)
        if EXACT:
            a, b = ev_rects(n)[0]                             # exactly the pad terminal (0.38 um)
            d.rect("m2", a, y - 0.2, b, YT, tag)
        else:
            d.rect("m2", xt - 0.5, y - 0.2, xt + 0.5, YT, tag)
    return tgt


def m5_to_m2_end(d, x0, x1, YT, net):
    """end a Metal5 strap (x0 .. x1, up to 0.9 um below the frame edge) on Metal2 at the frame edge: M5 / M4 / M3 / M2
    plates over the top 2.2 um of the band (above every pad-group track) joined by via arrays, Metal2 up to the edge"""
    y0, y1 = round(YT - 3.1, 3), round(YT - 0.9, 3)
    for l in ("m5", "m4", "m3"):
        d.rect(l, x0, y0, x1, y1, net)
    d.rect("m2", x0, y0, x1, YT, net)
    xs = [round(x0 + 0.5 + 0.6 * i, 3) for i in range(max(1, int((x1 - x0 - 0.7) / 0.6) + 1))]
    for vx in xs:
        for vy in (y0 + 0.5, y0 + 1.1, y0 + 1.7):
            for v in ("v2", "v3", "v4"):
                d.rect(v, vx - 0.13, vy - 0.13, vx + 0.13, vy + 0.13, net)


def pins8_routes5(d):
    """ANT / vss straps from the PA to the frame's top edge, the v_ctrl route (VCR pad side -> band -> top-left corner),
    the vdd / clk / reset_n / clk_fdbk_IN pin pads (M5) and the macros' M2 pins, all extended to FRAME_TOP"""
    YT = FRAME_TOP
    d.stack(-31.15, 74.0, "m4", "m5", "PA_DRAIN")
    if SLIM:           # Metal5 ends below the vss bar; Metal2 goes on to the pad (supply_slim5)
        d.rect("m5", -34.5, 73.6, -31.0, 170.0, "PA_DRAIN")
    elif PADGROUPS:    # ANT = asig_5p0 pad, its ASIG5V pin is Metal2: the strap ends on Metal2 (via arrays)
        d.rect("m5", -34.5, 73.6, -31.0, round(YT - 0.9, 3), "PA_DRAIN")
        m5_to_m2_end(d, -34.5, -31.0, YT, "PA_DRAIN")
    else:
        d.rect("m5", -34.5, 73.6, -31.0, YT, "PA_DRAIN")
    # vss over the whole PA ground strap (chain-local x 54.5 .. 64.5 -> top y 59.07 .. 69.07) up to the frame edge
    d.rect("m5", -30.0, 58.6, -26.2, round(T + 58.0, 3) if PADGROUPS else YT, "VSS")
    # v_ctrl: VCR pad-side landing -> M5 north (east of the divider / glue_b) -> M4 west along the band -> M5 up at the
    # block's top-left corner
    x, y = RT.VCR_PAD
    d.rect("m5", x - 0.4, y - 0.4, x + 0.4, YBAND + 0.4, "V_CTRL_PAD")
    stack4(d, x, YBAND, "m4", "m5", "V_CTRL_PAD")
    d.wire("m4", (VCTL_X, YBAND), (x, YBAND), 0.60, "V_CTRL_PAD")
    if not EXACT:
        stack4(d, VCTL_X, YBAND, "m4", "m5", "V_CTRL_PAD")
    if HAND:           # v_ctrl by hand strap: a Metal2 riser in the corner, ending in the pin (touches the left and top edges)
        w, h = EVT["pins"]["v_ctrl"]["rects"][0][2], EVT["pins"]["v_ctrl"]["height"]
        stack4(d, VCTL_X, YBAND, "m2", "m4", "V_CTRL_PAD")
        d.rect("m2", VCTL_X - 0.5, YBAND - 0.2, VCTL_X + 0.5, round(YT - h + 0.1, 3), "V_CTRL_PAD")
        d.rect("m2", FRAME_X0, round(YT - h, 3), round(FRAME_X0 + w, 3), YT, "V_CTRL_PAD")
    elif EXACT:        # v_ctrl on its own pad: Metal2 up under the vss bar, a bar below the eight fingers, then the fingers
        stack4(d, VCTL_X, YBAND, "m2", "m4", "V_CTRL_PAD")
        d.rect("m2", VCTL_X - 0.5, YBAND - 0.2, VCTL_X + 0.5, round(YT - 1.0, 3), "V_CTRL_PAD")
        f = ev_rects("v_ctrl")
        d.rect("m2", f[0][0], round(YT - 3.0, 3), f[-1][1], round(YT - 1.0, 3), "V_CTRL_PAD")
        for a, b in f:
            d.rect("m2", a, round(YT - 1.1, 3), b, YT, "V_CTRL_PAD")
    elif PADGROUPS:    # v_ctrl = asig_5p0 pad (ASIG5V Metal2)
        d.rect("m5", VCTL_X - 0.5, YBAND - 0.4, VCTL_X + 0.5, round(YT - 0.9, 3), "V_CTRL_PAD")
        m5_to_m2_end(d, VCTL_X - 0.6, VCTL_X + 0.6, YT, "V_CTRL_PAD")
    else:
        d.rect("m5", VCTL_X - 0.5, YBAND - 0.4, VCTL_X + 0.5, YT, "V_CTRL_PAD")
    grouped = {}
    if PADGROUPS:
        grouped = pad_groups5(d, YT)
    for n, (x, w) in BPAD.items():
        if (n == "CLK_8M" and "clk" in grouped) or (n == "RST_N" and "reset_n" in grouped):
            continue
        d.rect("m5", x - w / 2, T - 3.0, x + w / 2, round(T + 42.0, 3) if (PADGROUPS and n == "VDD") else YT, n)
    if not FDBK_MUX:
        d.rect("m5", FDBK_IN_X - 0.5, T - 3.0, FDBK_IN_X + 0.5, YT, "clk_fdbk_IN")
    for n, x in M2_PINS:
        if n not in grouped:
            d.rect("m2", x - 0.28, T - 0.56, x + 0.28, YT, n)
    for n, blk, x, y in P8_LAND:
        if blk != "pin":
            d.shapes.append((RH, (x - 0.4, y - 0.4, x + 0.4, y + 0.4), n))
            d.shapes.append((RL, (x - 0.2, y - 0.2, x + 0.2, y + 0.2), n))
    yl = round(YT - 0.3, 3)
    if EXACT:
        P8_LABELS[:] = ([(n, "m2", x, yl) for n, x in grouped.items()] +
                        [(n, "m2", ev_x(n, 3), yl) for n in ("vss", "vdd")] +
                        [("v_ctrl", "m2", VCTL_X if HAND else ev_x("v_ctrl", 3), yl)] +
                        [("ANT", "m2", -32.75 if EVT["frame"] == "v9" else ev_x("ANT", 3), yl)])
        # v9: on the strap itself (power_fix5 probes the net there); EV2: the pad centre (-32.75) falls between two
        # terminals above the slim bar, so the label sits on terminal 4
        return
    if PADGROUPS:
        P8_LABELS[:] = ([(n, "m2", x, yl) for n, x in grouped.items()] +
                        [(n, "m2", x, yl) for n, x in M2_PINS if n not in grouped] +
                        [("ANT", "m2", -32.75, yl), ("vss", "m5", PAD_X["N07"], yl), ("v_ctrl", "m2", VCTL_X, yl),
                         ("vdd", "m5", PAD_X["N13"], yl)])
        return
    P8_LABELS[:] = ([(n, "m2", x, yl) for n, x in M2_PINS] +
                    [("ANT", "m5", -32.75, yl), ("vss", "m5", -28.10, yl), ("v_ctrl", "m5", VCTL_X, yl),
                     ("vdd", "m5", -60.0, yl), ("clk", "m5", BPAD["CLK_8M"][0], yl),
                     ("reset_n", "m5", BPAD["RST_N"][0], yl)] +
                    ([] if FDBK_MUX else [("clk_fdbk_IN", "m5", FDBK_IN_X, yl)]))


def supply_bars5(d):
    """vss -> pad N07, vdd -> pad N13 (v9 floorplan), drawn after routing, above every signal track.  Bars on
    Metal3 + 4 + 5 in parallel; under the ANT strap (and, for vdd, the vss riser), which stay on Metal5, only
    Metal3 + 4 pass.  The pins end on Metal2..5 at the frame edge (dvss / dvdd pads: Metal5, chip routes: Metal2)."""
    YT, P = FRAME_TOP, 0.70

    def vias(x0, y0, x1, y1, net, levels=("v3", "v4")):
        nx, ny = int((x1 - x0 - 1.0) / P) + 1, int((y1 - y0 - 1.0) / P) + 1
        for i in range(nx):
            for j in range(ny):
                vx, vy = x0 + 0.5 + P * i, y0 + 0.5 + P * j
                for v in levels:
                    d.rect(v, vx - 0.13, vy - 0.13, vx + 0.13, vy + 0.13, net)

    def drop(xc, w, y0, net):
        for l in ("m3", "m4", "m5"):
            d.rect(l, xc - w / 2, y0, xc + w / 2, YT, net)
        d.rect("m2", xc - w / 2, YT - 3.0, xc + w / 2, YT, net)
        vias(xc - w / 2, YT - 3.0, xc + w / 2, YT, net, ("v2", "v3", "v4"))

    def pad_plate(pin, y0, net):
        """Metal3 + 4 + 5 over the pad's six terminals, Metal2 below them (via arrays), up to 1 um from the block edge;
        the last 1 um is Metal2 on the terminals only (the padframe's pin shapes)"""
        f = ev_rects(pin)
        x0, x1, y1 = f[0][0], f[-1][1], round(YT - 1.0, 3)
        for l in ("m3", "m4", "m5"):
            d.rect(l, x0, y0, x1, y1, net)
        d.rect("m2", x0, round(y1 - 7.0, 3), x1, y1, net)
        vias(x0, y1 - 7.0, x1, y1, net, ("v2", "v3", "v4"))
        for p, q in f:
            d.rect("m2", p, round(y1 - 0.1, 3), q, YT, net)

    if EXACT:
        # vdd: riser 10 um, bar y T+40 .. T+52, plate under the pad's six DVDD terminals
        a, b = T + 40.0, T + 52.0
        x1 = ev_rects("vdd")[-1][1]
        d.rect("m5", -65.0, T + 8.0, -55.0, b, "VDD")
        for l in ("m3", "m4"):
            d.rect(l, -65.0, a, x1, b, "VDD")
        for p, q in ((-65.0, -36.0), (-11.0, x1)):
            d.rect("m5", p, a, q, b, "VDD")
            vias(p, a, q, b, "VDD")
        pad_plate("vdd", b - 1.0, "VDD")
        # vss: riser 18 um; bar y T+56 .. T+76 as before up to x -68; west of it (no vdd bar there) y T+48 .. T+78, 30 um
        # wide instead of 20; plate under the pad's six DVSS terminals
        a, b, xw = T + 56.0, T + 76.0, -68.0
        x0 = ev_rects("vss")[0][0]
        d.rect("m5", -30.0, T + 8.0, -12.0, b, "VSS")
        for l in ("m3", "m4"):
            d.rect(l, xw - 1.0, a, -12.0, b, "VSS")
            d.rect(l, x0, T + 48.0, xw, T + 78.0, "VSS")
        d.rect("m5", xw - 1.0, a, -36.0, b, "VSS")
        d.rect("m5", x0, T + 48.0, xw, T + 78.0, "VSS")
        vias(-66.0, a, -36.0, b, "VSS")
        vias(-30.0, a, -12.0, b, "VSS")
        vias(xw - 20.0, T + 48.0, xw, T + 78.0, "VSS")
        pad_plate("vss", T + 48.0, "VSS")
        return
    # vdd: riser widened to 10 um, bar y T+40 .. T+52
    a, b, xd = T + 40.0, T + 52.0, PAD_X["N13"]
    d.rect("m5", -65.0, T + 8.0, -55.0, b, "VDD")
    for l in ("m3", "m4"):
        d.rect(l, -65.0, a, xd + 6.0, b, "VDD")
    for x0, x1 in ((-65.0, -36.0), (-11.0, xd + 6.0)):
        d.rect("m5", x0, a, x1, b, "VDD")
        vias(x0, a, x1, b, "VDD")
    drop(xd, 12.0, b - 1.0, "VDD")
    # vss: riser widened to 18 um above the signal jumpers' x range start, bar y T+56 .. T+76
    a, b, xd = T + 56.0, T + 76.0, PAD_X["N07"]
    d.rect("m5", -30.0, T + 8.0, -12.0, b, "VSS")
    for l in ("m3", "m4"):
        d.rect(l, xd - 10.0, a, -12.0, b, "VSS")
    d.rect("m5", xd - 10.0, a, -36.0, b, "VSS")
    vias(-66.0, a, -36.0, b, "VSS")
    vias(-30.0, a, -12.0, b, "VSS")
    vias(xd - 10.0, a, xd + 10.0, b, "VSS")
    drop(xd, 20.0, b - 1.0, "VSS")


def supply_slim5(d):
    """SLIM supply wiring, drawn after routing (so no signal wire moves):
      vss  24 um Metal5 bar (26 mA at 1.1 mA/um) from the PA's riser to pad N07; it crosses ANT once, above ANT's Metal2
      ANT  one straight 6 um strap: Metal5 from the PA (power_fix5), Metal2 + Metal3 under the pin tracks and the vss bar
      vdd  14 um Metal5 strap (14 mA) from pad N13 down the block's empty east edge to the regulator's vdd bar: it feeds the chip
           from the south and never comes near ANT; a Metal4 branch feeds the divider (and through it glue_b)
    Metal3 / Metal4 only below the pad terminals; every via array is sized for its current (0.18 mA per via) x 1.6 or more."""
    YT = FRAME_TOP
    y1 = round(YT - 1.0, 3)                                             # the last 1 um is Metal2 on the terminals only

    def grid(x0, y0, x1, y1_, px, py, net, levels):
        nx, ny = int((x1 - x0 - 0.6) / px) + 1, int((y1_ - y0 - 0.6) / py) + 1
        ox, oy = (x0 + x1 - (nx - 1) * px) / 2, (y0 + y1_ - (ny - 1) * py) / 2
        for i in range(nx):
            for k in range(ny):
                vx, vy = round((ox + i * px) * 200) / 200, round((oy + k * py) * 200) / 200
                for v in levels:
                    d.rect(v, vx - 0.13, vy - 0.13, vx + 0.13, vy + 0.13, net)
        return nx * ny

    def comb(pin, h, py, y0, net):
        """Metal5 from y0 up to y1 over all six terminals; on each terminal one Metal2..4 pad of height h with its own via array"""
        f = ev_rects(pin)
        d.rect("m5", f[0][0], y0, f[-1][1], y1, net)
        n = 0
        for a, b in f:
            for l in ("m2", "m3", "m4"):
                d.rect(l, a, round(y1 - h, 3), b, y1, net)
            d.rect("m2", a, round(y1 - 0.1, 3), b, YT, net)
            n += grid(a, y1 - h, b, y1, 0.9, py, net, ("v2", "v3", "v4"))
        print(f"supply_slim5: {pin} pad: {n} vias per level on {len(f)} terminals", flush=True)

    def chamfer(x, y, sx, sy, size, net, n=5):
        """fills the inside corner at (x, y) towards (sx, sy) with n Metal5 steps (current crowding)"""
        s = size / n
        for i in range(n):
            x2, y2 = x + sx * s * (i + 1), y + sy * s * (n - i)
            d.rect("m5", round(min(x - sx * 0.1, x2), 3), round(min(y - sy * 0.1, y2), 3),
                   round(max(x - sx * 0.1, x2), 3), round(max(y - sy * 0.1, y2), 3), net)

    # vss
    a, b = 200.2, 224.2
    d.rect("m5", -30.0, T + 8.0, -12.0, a + 0.1, "VSS")
    d.rect("m5", ev_rects("vss")[0][0], a, -12.0, b, "VSS")
    comb("vss", 4.2, 0.9, b - 0.1, "VSS")
    xe = ev_rects("vss")[-1][1]
    d.rect("m5", xe - 0.1, b - 0.1, xe + 8.0, y1, "VSS")                # moves the bar's inner corner away from the first terminal
    chamfer(-30.0, a, -1, -1, 18.0, "VSS", 9)                              # riser -> bar
    # ANT: one straight 6 um strap (x -36.6 .. -30.6, power_fix5.py draws its Metal5 up to y 170.6).  Between the v_ctrl track and
    # the pin tracks it goes from Metal5 to Metal2 + Metal3 in parallel, which pass under the pin tracks and the vss bar to the
    # pad; there a 4 um bar (Metal2 + Metal3) reaches its eight fingers
    xa, xb = -36.6, -30.6
    for l in ("m5", "m4", "m3", "m2"):
        d.rect(l, xa, 157.4, xb, 170.6, "PA_DRAIN")
    n4 = grid(xa, 157.4, xb, 170.6, 0.95, 0.95, "PA_DRAIN", ("v3", "v4"))
    n2 = grid(xa, 157.4, xb, 170.6, 1.35, 1.2, "PA_DRAIN", ("v2",))
    ax = round(FRAME_X0 + EVT["pins"]["ANT"]["center"], 3)
    y0 = round(YT - 1.0 - 4.0, 3)
    for l in ("m2", "m3"):
        d.rect(l, xa, 157.4, xb, y1, "PA_DRAIN")
        d.rect(l, round(ax - 22.45, 3), y0, round(ax + 22.45, 3), y1, "PA_DRAIN")
    nf = 0
    for p, q in ev_rects("ANT"):
        d.rect("m2", p, round(y1 - 0.1, 3), q, YT, "PA_DRAIN")
        nf += grid(p, y0, q, y1, 0.62, 0.95, "PA_DRAIN", ("v2",))
    print(f"supply_slim5: ANT Metal5 -> Metal2 + Metal3: {n4} via4 / via3, {n2} via2; pad bar: {nf} via2", flush=True)
    # vdd
    comb("vdd", 3.2, 1.0, round(y1 - 7.0, 3), "VDD")
    d.rect("m5", 70.0, -153.4, 84.0, y1, "VDD")
    d.rect("m5", 33.0, -153.4, 84.0, -143.0, "VDD")                     # joins the regulator's own Metal5 bar and right strip
    chamfer(70.0, -143.0, -1, 1, 8.0, "VDD", 4)
    chamfer(70.0, round(y1 - 7.0, 3), -1, -1, 6.0, "VDD", 4)
    chamfer(84.0, round(y1 - 7.0, 3), 1, -1, 6.0, "VDD", 4)
    d.rect("m4", 28.6, 89.2, 78.0, 90.8, "VDD")                         # the divider's Metal4 vdd rail, to the strap
    grid(70.4, 89.2, 77.6, 90.8, 0.95, 0.7, "VDD", ("v4",))


def ant_vias5(d):
    """drawn AFTER routing, so the routed wiring does not change"""
    # ANT current: Metal5 over the whole PA drain Metal4 strap (x -32.05 .. -30.25, y 60.0 .. 74.3) with a 2 x 23 via4
    # array (incl. the stack above; it was the only via4).  Right edge -30.75: 0.75 um to the vss Metal5.
    d.rect("m5", -32.30, 60.10, -30.75, 74.30, "PA_DRAIN")
    for i in range(23):
        for vx in (-31.77, -31.15):
            if i or vx != -31.15:
                vy = round(74.0 - 0.60 * i, 3)
                d.rect("v4", vx - 0.13, vy - 0.13, vx + 0.13, vy + 0.13, "PA_DRAIN")


def pa_vss_stacks5(d):
    """M4 -> M5 stacks every 1 um along the PA ground strap under the vss M5 strap (chain fix, step 3)"""
    n = 0
    for xl in (54.5, 55.5, 56.5, 57.5, 58.5, 59.5, 61.5, 62.5, 63.5, 64.5):
        x, y = RT.chain_pt(xl, 0.1)
        d.stack(x, y, "m4", "m5", "VSS")
        n += 1
    print(f"pa_vss_stacks5: {n} M4 -> M5 stacks on the PA ground strap", flush=True)


# ------------------------------------------------------------------------------------------------- escapes
def escapes5(ly, top, d, quiet=False):
    terms = []
    for net, blk, lev, x, y in RT.PINS:
        if blk == "pfd" or net.startswith("FINE_CODE"):      # FINE_CODE: fine_code_bus (hand routed)
            continue
        if net == "VCTRL" and blk == "lf":             # c2: upper riser tap, next to the pump
            x, y = 152.70, 68.315
        if blk != "chain":
            x, y = BT.mv(blk, x, y)
        terms.append({"block": blk, "pin": net, "net": net,
                      "pins": [{"pin": net, "level": min(lev, esc.TOPZ), "xy": [round(x * U), round(y * U)]}]})
    r = esc.Router(ly, top, terms)
    land = []
    for t in terms:
        net = t["net"]
        p = t["pins"][0]
        gz = esc.ZB if M4_ESC(t["block"], net) else None
        path = r.access(p, net, goalz=gz)
        if path is None:
            path = r.access(p, net, radius=8000, goalz=gz)
        if path is None:
            raise RuntimeError(f"no escape for {t['block']}.{net} at {p['xy']}")
        for a, b in zip(path, path[1:]):
            z = a[2]
            r.trace(z, net, a, b)
            if z != b[2]:
                r.trace(b[2], net, b, b)
                r.via(z, a)
        x, y, _ = path[-1]
        for z, (a, b) in ((pp[2], (pp, qq)) for pp, qq in zip(path, path[1:]) if pp[2] == qq[2]):
            if z >= esc.ZB:
                w = esc.WIDTH[z] / 2
                d.shapes.append((RL if z == esc.ZB else RH, ((min(a[0], b[0]) - w) / U, (min(a[1], b[1]) - w) / U,
                                                            (max(a[0], b[0]) + w) / U, (max(a[1], b[1]) + w) / U), net))
        if path[-1][2] == esc.TOPZ:
            d.shapes.append((RH, ((x - 400) / U, (y - 400) / U, (x + 400) / U, (y + 400) / U), net))
        else:
            d.shapes.append((RL, ((x - 300) / U, (y - 300) / U, (x + 300) / U, (y + 300) / U), net))
            LAND_Z[(net, round(x / U, 3), round(y / U, 3))] = 0
        for (px, py, pz) in path:
            if pz == esc.ZB:
                d.shapes.append((RL, ((px - 225) / U, (py - 225) / U, (px + 225) / U, (py + 225) / U), net))
        land.append((net, t["block"], x / U, y / U))
        if not quiet:
            print(f"escape {t['block']:9s} {net:12s} -> M5 ({x / U:.2f},{y / U:.2f})  {len(path)} steps", flush=True)
    return land


# ------------------------------------------------------------------------------------------------- grid router
def grid_route5(ly, top, d, land, order):
    bb = top.dbbox()
    # stay inside the 705 x 1110 frame and below the pin band (the v_ctrl run and the pin extensions live there)
    g = Grid(max(bb.left - 10.0, RFRAME[0] + 0.6), max(bb.bottom - 10.0, RFRAME[1] + 0.6),
             min(bb.right + 10.0, RFRAME[2] - 0.6), T)
    _a = BT.mv("lf", 176.7 - 2.1, -100.67 + 0.3)                # loop filter VSS M5 edge strap (VSS pin)
    _b = BT.mv("lf", 176.7 + 2.6, -100.67 + 169.19)
    lf_vss = (min(_a[0], _b[0]), min(_a[1], _b[1]), max(_a[0], _b[0]), max(_a[1], _b[1]))
    lf_vss_y = BT.mv("lf", 176.7, 0.0)[1]
    # net tags for existing metal: everything we drew (hand routes, escapes: d.shapes), the filter's VSS strap, and the
    # macro power straps that hold a VDD / VSS landing (the router follows them out to the macro edge).  Each obstacle
    # piece is added ONCE, with its net when its centre lies in a tagged box: blocked and own counts then come from the
    # same pieces (separately registered own areas could exceed a node's obstacle count and hide other nets' metal).
    tagged = {RL: [], RH: []}
    for l, box, net in d.shapes:
        if net is not None and l in (RL, RH):
            tagged[l].append((box, net))
    tagged[RH].append((lf_vss, "VSS"))
    rh = db.Region(top.begin_shapes_rec(ly.layer(*LAY[RH]))).merged()
    rl = db.Region(top.begin_shapes_rec(ly.layer(*LAY[RL]))).merged()
    for net, blk, x, y in land:
        # the metal polygon under every landing is that net's (an escape ended on it / it is the block's pin metal):
        # macro power straps and combs (tx, divider, glue, prescaler), the regulator's VIN bus, cell landing pads
        k_ = LAND_Z.get((net, round(x, 3), round(y, 3)), 1)
        lay_, reg_ = (RH, rh) if k_ else (RL, rl)
        if True:
            pt = db.Point(round(x * U), round(y * U))
            for p in reg_.interacting(db.Region(db.Box(pt, pt).enlarged(1, 1))).each():
                # the macro's power metal (a strap, or a comb like the prescaler's VSS): every rectangle piece is own
                parts = [p.bbox()] if p.is_box() else [t.bbox() for t in p.decompose_trapezoids(db.Polygon.TD_htrapezoids)]
                for b in parts:
                    tagged[lay_].append(((b.left / U, b.bottom / U, b.right / U, b.top / U), net))
                    d.shapes.append((lay_, (b.left / U, b.bottom / U, b.right / U, b.top / U), net))
    BIN = 10.0
    bins = {RL: {}, RH: {}}
    for l in (RL, RH):
        for k, (box, net) in enumerate(tagged[l]):
            for bi in range(int(np.floor(box[0] / BIN)), int(np.floor(box[2] / BIN)) + 1):
                for bj in range(int(np.floor(box[1] / BIN)), int(np.floor(box[3] / BIN)) + 1):
                    bins[l].setdefault((bi, bj), []).append(k)

    def tag_of(l, cx, cy):
        ns = set()
        for k in bins[l].get((int(np.floor(cx / BIN)), int(np.floor(cy / BIN))), ()):
            (x0, y0, x1, y1), n = tagged[l][k]
            if x0 - 1e-3 <= cx <= x1 + 1e-3 and y0 - 1e-3 <= cy <= y1 + 1e-3:
                ns.add(n)
        return ns.pop() if len(ns) == 1 else None
    for l in (RL, RH):
        for p in db.Region(top.begin_shapes_rec(ly.layer(*LAY[l]))).each():
            pb = p.bbox()
            e = 0.1 if (l == RH and pb.width() > 10000 and pb.height() > 10000) else 0.0    # MT.2b wide metal
            # exact obstacles: non-rectangular polygons (the VCO's VTUNE ring, the prescaler's VSS / VDD combs) are
            # split into rectangles; their bbox would block everything inside / between
            parts = [pb] if p.is_box() else [t.bbox() for t in p.decompose_trapezoids(db.Polygon.TD_htrapezoids)]
            for b in parts:
                bx = (b.left / U, b.bottom / U, b.right / U, b.top / U)
                net_ = tag_of(l, (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2)
                g.add(l, (bx[0] - e, bx[1] - e, bx[2] + e, bx[3] + e), net_)
    fuse = db.Region(top.begin_shapes_rec(ly.layer(75, 0))).merged()
    for p in fuse.each():
        b = p.bbox()
        bx = (b.left / U, b.bottom / U, b.right / U, b.top / U)
        g.add(RL, (bx[0] - 2.3, bx[1] - 2.3, bx[2] + 2.3, bx[3] + 2.3))            # MIMTM.1 (M4 bottom plates)
        g.add(RH, (bx[0] - 0.1, bx[1] - 0.1, bx[2] + 0.1, bx[3] + 0.1))            # M5 top plate = wide metal
        i0, i1 = g._span(bx[0], bx[2], 1.6, 0); j0, j1 = g._span(bx[1], bx[3], 1.6, 1)
        g.via_blk[i0:i1 + 1, j0:j1 + 1] = True
    nets = {}
    for net, blk, x, y in land:
        nets.setdefault(net, []).append((x, y))
    dbg = os.environ.get("DEBUG_NODE")                    # "x,y": print every net's view of that grid node
    for net in order:
        if net not in nets:
            continue
        pts = nets[net]
        c = 1 if net in ("VSS", "VDD") else 0
        if dbg:
            dx_, dy_ = map(float, dbg.split(","))
            i_, j_ = g.ij(dx_, dy_)
            for l_ in (RL, RH):
                for c_ in (0, 1):
                    o_ = g.own.get((net, l_, c_))
                    print(f"DBG {net:10s} {l_} c{c_} node {g.xy(i_, j_)} blk {g.blk[(l_, c_)][i_, j_]} own "
                          f"{0 if o_ is None else o_[i_, j_]}", flush=True)
        nodes = []
        fr0 = {0: g.free(net, RL, 0), 1: g.free(net, RH, 0)}
        for (x, y) in pts:
            k = LAND_Z.get((net, round(x, 3), round(y, 3)), 1)
            i0_, j0_ = g.ij(x, y)
            cand = sorted(((i0_ + di, j0_ + dj) for di in (-1, 0, 1) for dj in (-1, 0, 1)),
                          key=lambda n: (g.xy(*n)[0] - x) ** 2 + (g.xy(*n)[1] - y) ** 2)
            i, j = next((n for n in cand if 0 <= n[0] < g.nx and 0 <= n[1] < g.ny and fr0[k][n]), (i0_, j0_))
            gx, gy = g.xy(i, j)
            l_, w_ = (RH, 0.5) if k else (RL, 0.4)                 # stubs: MT.1 >= 0.44 (M5); narrow keeps pads apart
            d.wire(l_, (x, y), (gx, y), w_, net); d.wire(l_, (gx, y), (gx, gy), w_, net)
            g.add(l_, (min(x, gx) - w_ / 2, y - w_ / 2, max(x, gx) + w_ / 2, y + w_ / 2), net)
            g.add(l_, (gx - w_ / 2, min(y, gy) - w_ / 2, gx + w_ / 2, max(y, gy) + w_ / 2), net)
            nodes.append((i, j, k))
        if net == "VSS":
            i, j = g.ij((lf_vss[0] + lf_vss[2]) / 2, lf_vss_y)
            nodes.append((i, j, 1))
        tree = {nodes[0]}
        drawn = []
        pin_nodes = [(n[0], n[1]) for n in nodes]
        near_pin = lambda a: any(abs(a[0] - p[0]) * g.P <= 3.0 and abs(a[1] - p[1]) * g.P <= 3.0 for p in pin_nodes)
        for tgt in nodes[1:]:
            if tgt in tree:
                continue
            allx = [n[0] for n in tree] + [tgt[0]]; ally = [n[1] for n in tree] + [tgt[1]]
            m = int(30 / g.P)
            win = (max(0, min(allx) - m), max(0, min(ally) - m), min(g.nx - 1, max(allx) + m), min(g.ny - 1, max(ally) + m))
            path = g.route(net, list(tree), [tgt], c, win)
            cc = c
            if path is None and c == 1:
                path = g.route(net, list(tree), [tgt], 0, win)
                cc = 0
            if path is None:
                win = (0, 0, g.nx - 1, g.ny - 1)
                path = g.route(net, list(tree), [tgt], 0, win)
                cc = 0
            if path is None:
                print(f"grid route failed: {net} -> {g.xy(tgt[0], tgt[1])}", flush=True)
                raise RouteFail(net)
            tree |= set(path)
            fw = {0: g.free(net, RL, 1), 1: g.free(net, RH, 1)}
            wide_seg = lambda a, b: bool(cc and fw[a[2]][a[0], a[1]] and fw[b[2]][b[0], b[1]]   # noqa: E731
                                         and not (near_pin(a) or near_pin(b)))
            wide_via = lambda a: bool(cc and fw[0][a[0], a[1]] and fw[1][a[0], a[1]] and not near_pin(a))  # noqa: E731
            drawn.append((path, [wide_seg(a, b) if a[2] == b[2] else wide_via(a) for a, b in zip(path, path[1:])]))
            for (a, b), wd in zip(zip(path, path[1:]), drawn[-1][1]):
                if a[2] == b[2]:
                    l = RH if a[2] else RL
                    ww = g.WW[l] if wd else g.W[l]
                    (xa, ya), (xb, yb) = g.xy(a[0], a[1]), g.xy(b[0], b[1])
                    g.add(l, (min(xa, xb) - ww / 2, min(ya, yb) - ww / 2, max(xa, xb) + ww / 2, max(ya, yb) + ww / 2), net)
                else:
                    (xa, ya) = g.xy(a[0], a[1])
                    h = 1.0 if wd else 0.4
                    for l in (RL, RH):
                        g.add(l, (xa - h, ya - h, xa + h, ya + h), net)
        for path, wds in drawn:
            for (a, b), wd in zip(zip(path, path[1:]), wds):
                (xa, ya), (xb, yb) = g.xy(a[0], a[1]), g.xy(b[0], b[1])
                narrow = not wd
                if a[2] == b[2]:
                    l = RH if a[2] else RL
                    d.wire(l, (xa, ya), (xb, yb), g.WW[l] if wd else g.W[l], net)
                else:
                    nb = db.Box(round((xa - 0.6) * U), round((ya - 0.6) * U), round((xa + 0.6) * U), round((ya + 0.6) * U))
                    if not db.Region(top.begin_shapes_rec_touching(ly.layer(*LAY[VIA_LH]), nb)).is_empty():
                        d.rect(RL, xa - 0.3, ya - 0.3, xa + 0.3, ya + 0.3, net)      # an escape via is already here
                        d.rect(RH, xa - 0.4, ya - 0.4, xa + 0.4, ya + 0.4, net)
                        continue
                    d.stack(xa, ya, RL, RH, net)
                    if wd:
                        for dx, dy in ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)):
                            d.rect(VIA_LH, xa + dx - 0.13, ya + dy - 0.13, xa + dx + 0.13, ya + dy + 0.13, net)
                        d.rect(RL, xa - 1.0, ya - 1.0, xa + 1.0, ya + 1.0, net)
                        d.rect(RH, xa - 1.0, ya - 1.0, xa + 1.0, ya + 1.0, net)
        for l, sp in ((RL, 300), (RH, 480)):
            own = db.Region()
            for ll, box, nn in d.shapes:
                if ll == l and nn == net:
                    own.insert(db.Box(*[round(v * U) for v in box]))
            if net == "VSS" and l == RH:
                own.insert(db.Box(*[round(v * U) for v in lf_vss]))
            own.merge()
            fill = own.sized(sp // 2 + 5).sized(-(sp // 2 + 5)) - own
            for p in fill.each():
                top.shapes(ly.layer(*LAY[l])).insert(p)
                b_ = p.bbox()
                g.add(l, (b_.left / U, b_.bottom / U, b_.right / U, b_.top / U), net)     # later nets keep clear
            own = (own + fill).merged()
            rule = 470 if l == RH else 290                       # MT.2a 0.46 (M5) / M4.2a 0.28 (+ grid)
            for _it in range(4):                                 # patches can open new same-net notches: repeat
                eps = list(own.space_check(rule).each())
                if not eps:
                    break
                added = db.Region()
                for e in eps:
                    eb = e.bbox().enlarged(260, 260)
                    patch = db.Region(db.Box(eb.left // 5 * 5, eb.bottom // 5 * 5, -(-eb.right // 5) * 5,
                                             -(-eb.top // 5) * 5))
                    win = patch.sized(rule + 10)
                    allm = db.Region(top.begin_shapes_rec_touching(ly.layer(*LAY[l]), win.bbox())).merged()
                    foreign = allm - allm.interacting(own)
                    if (patch.sized(rule) & foreign).is_empty():
                        top.shapes(ly.layer(*LAY[l])).insert(patch)
                        added += patch
                        b_ = patch.bbox()
                        g.add(l, (b_.left / U, b_.bottom / U, b_.right / U, b_.top / U), net)
                if added.is_empty():
                    break
                own = (own + added).merged()
        L = sum(len(p) for p, _ in drawn) * g.P
        print(f"grid {net:12s} {len(pts)} pins  ~{L:.0f} um", flush=True)


def width_fix(ly, top):
    """final pass: necks below the minimum width (M4 0.28 / M5 0.44 um) where escape traces and grid pads meet at an
    offset get a small patch, if no other metal comes within spacing of it"""
    n = 0
    for l, wmin, sp in ((RL, 280, 290), (RH, 440, 470)):
        li = ly.layer(*LAY[l])
        for _it in range(3):
            own = db.Region(top.shapes(li)).merged()
            eps = list(own.width_check(wmin).each())
            if not eps:
                break
            for e in eps:
                eb = e.bbox().enlarged(160, 160)
                patch = db.Region(db.Box(eb.left // 5 * 5, eb.bottom // 5 * 5, -(-eb.right // 5) * 5, -(-eb.top // 5) * 5))
                allm = db.Region(top.begin_shapes_rec_touching(li, patch.sized(sp + 10).bbox())).merged()
                host = allm.interacting(db.Region(e.bbox().enlarged(5, 5)))
                if ((patch.sized(sp)) & (allm - host)).is_empty():
                    top.shapes(li).insert(patch)
                    n += 1
    print(f"width_fix: {n} patches", flush=True)


# ------------------------------------------------------------------------------------------------- labels / main
def ports5():
    mv = BT.mv
    out = [("VTUNE", "m1", -11.70, 14.18), ("RF_DRV1", "m3", -25.0, RT.RF_PIN[1]), ("PA_DRAIN", "m4", *RT.PA_PIN),
           ("CORE_CLK", "m5", -8.1, 20.0), ("VDD_VCO", "m5", *HR["VDD_VCO"]), ("MC", "m4", *HR["MC"]),
           ("FB_1M", "m3", *mv("divider", 75.5, 32.10)), ("REF_1M", "m5", *BT.ts_pt("R"))]
    for nm, l, x, y in (("CFG[0]", "m3", 22.28, 39.94), ("CFG[3]", "m3", 22.28, 46.66), ("CFG[4]", "m3", 22.28, 38.82),
                        ("CFG[5]", "m3", 73.56, 41.06), ("CFG[1]", "m2", 38.84, 68.82), ("CFG[2]", "m2", 37.72, 68.82)):
        out.append((nm, l, *mv("divider", x, y)))
    return out


def main():
    order = (["FB_1M", "PFD_FB", "UPB", "DN", "CP_IBIAS", "VCTRL", "VTUNE", "PRESCALED", "PRESCALED_N", "TAIL_BIAS", "RST_N",
              "REF_1M", "CLK_8M", "DAC_M"] +
             [f"DAC_D{i}" for i in range(8)] + ["DAC_DT"] + [f"CFG[{i}]" for i in range(6)] + ["VSS", "VDD"])
    order = [o for o in os.environ.get("ORDER", "").split(",") if o] + [o for o in order if o not in os.environ.get("ORDER", "").split(",")]
    for attempt in range(int(os.environ.get("TRIES", "16"))):
        ly, top, cells = BT.assemble()
        d = Draw(ly, top)
        HR.clear(); LAND_Z.clear()
        hand_routes5(d)
        fine_code_bus(d)
        pins8_routes5(d)
        land = escapes5(ly, top, d, quiet=attempt > 0)
        land = land + [tuple(t) for t in RT.TS_LAND] + [tuple(t) for t in P8_LAND]
        try:
            grid_route5(ly, top, d, land, order)
            break
        except RouteFail as e:
            order.remove(e.net)
            order.insert(0, e.net)
            print("retry with order", order, flush=True)
    else:
        raise SystemExit("routing failed")
    pa_vss_stacks5(d)
    ant_vias5(d)
    if SLIM:
        supply_slim5(d)
    elif PADGROUPS:
        supply_bars5(d)
    width_fix(ly, top)
    for name, l, x, y in ports5():
        d.label(l, name, x, y)
    for net, blk, x, y in land:
        d.label(RL if LAND_Z.get((net, round(x, 3), round(y, 3)), 1) == 0 else RH, net, x, y)
    seen_ = set()
    for name, l, x, y in P8_LABELS:
        if name not in seen_:
            d.label(l, name, x, y); seen_.add(name)
    ly.write(os.path.join(OUT, BT.TOP + ".gds"))
    top.shapes(ly.layer(0, 0)).insert(db.Box(*[round(v * U) for v in FRAME]))      # PR boundary (block frame)
    json.dump({"land": land, "order": order, "hr": HR, "p8_labels": P8_LABELS, "bpad": BPAD, "frame": FRAME,
               "land_m4": [list(k) for k in LAND_Z]},
              open(os.path.join(OUT, BT.PINS_JSON), "w"), indent=1)
    b = top.dbbox()
    print(f"wrote {BT.TOP}.gds  bbox {b.left:.2f},{b.bottom:.2f} .. {b.right:.2f},{b.top:.2f} "
          f"({b.width():.1f} x {b.height():.1f})", flush=True)


if __name__ == "__main__":
    main()
