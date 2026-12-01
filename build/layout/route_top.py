#!/usr/bin/env python3
"""
Route PLL_COMPACT (stage 2).

 1. hand routes for the short / critical links (CORE_CLK, MC, FB_1M, RF_DRV1, VDD_VCO, VCTRL jumper)
 2. pin escapes to MetalTop with the A01 integration router's A* (assemble_layout.Router.access)
 3. a raster M5/MT router joins the escape landings (wide MT for VDD/VSS)
 4. port labels; writes PLL_COMPACT.gds + pins.json
"""
import heapq
import json
import os
import sys
import numpy as np
import klayout.db as db

sys.path.insert(0, "/foss/designs/pll_integration_repo/build")
from assemble_layout import Router                      # noqa: E402
import build_top as BT                                   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
U = 1000
LAY = {"m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0),
       "m4": (46, 0), "v4": (41, 0), "m5": (81, 0), "v5": (82, 0), "mt": (53, 0)}
MET = ["m1", "m2", "m3", "m4", "m5", "mt"]
VIA = ["v1", "v2", "v3", "v4", "v5"]
# grid-router layer pair: 6LM M5 / MetalTop; 5LM (lm.LM5) M4 / M5 (M5 = 11 kA top metal: pads >= 0.75 um, MT.4)
import lm  # noqa: E402
RL, RH = ("m4", "m5") if lm.LM5 else ("m5", "mt")
LBL = {"m1": (34, 10), "m2": (36, 10), "m3": (42, 10), "m4": (46, 10), "m5": (81, 10), "mt": (53, 10)}


def chain_pt(xl, yl):
    """RF_CHAIN_PA local um -> top um (placement from build_top)"""
    _g, _c, rot, mir, dx, dy = BT.PLACE["chain"]
    p = db.DCplxTrans(1.0, rot * 90.0, mir, dx, dy) * db.DPoint(xl, yl)
    return round(p.x, 3), round(p.y, 3)


def chain_label(name):
    ly = db.Layout(); ly.read(BT.PLACE["chain"][0])
    c = ly.cell(BT.PLACE["chain"][1])
    for li in ly.layer_indexes():
        for s_ in c.shapes(li).each():
            if s_.is_text() and s_.text.string == name:
                return chain_pt(s_.text.x * ly.dbu, s_.text.y * ly.dbu)
    raise KeyError(name)


RF_PIN = chain_label("RF_DRV1")                         # S1 gate, M3
PA_PIN = chain_label("PA_DRAIN")                        # M4 strap end


class Draw:
    def __init__(self, ly, top):
        self.ly, self.top = ly, top
        self.shapes = []                 # (layer, box_um, net) of everything we draw (for the grid router)

    def rect(self, l, x0, y0, x1, y1, net=None):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
        b = db.Box(round(x0 * U / 5) * 5, round(y0 * U / 5) * 5, round(x1 * U / 5) * 5, round(y1 * U / 5) * 5)
        self.top.shapes(self.ly.layer(*LAY[l])).insert(b)
        self.shapes.append((l, (x0, y0, x1, y1), net))

    def wire(self, l, a, b, w, net=None):
        (x0, y0), (x1, y1) = a, b
        self.rect(l, min(x0, x1) - w / 2, min(y0, y1) - w / 2, max(x0, x1) + w / 2, max(y0, y1) + w / 2, net)

    def stack(self, x, y, lo, hi, net=None, pad=0.40):
        i0, i1 = MET.index(lo), MET.index(hi)
        for i in range(i0, i1 + 1):
            p = 0.80 if MET[i] == RH else (0.60 if MET[i] == RL else pad)
            self.rect(MET[i], x - p / 2, y - p / 2, x + p / 2, y + p / 2, net)
        for i in range(i0, i1):
            self.rect(VIA[i], x - 0.13, y - 0.13, x + 0.13, y + 0.13, net)

    def label(self, l, text, x, y):
        self.top.shapes(self.ly.layer(*LBL[l])).insert(db.Text(text, db.Trans(round(x * U), round(y * U))))


# ------------------------------------------------------------------------------------------------- 1
HR = {}            # FLOOR=c2: label points of the c2-specific hand routes (stored in the pins json as "hr")


def ts_ports(d):
    """TS_PFD boundary ports (M5) up to MetalTop; register the port metal as own-net for the grid router"""
    for pin, net in (("R", "REF_1M"), ("V", "FB_1M"), ("UPB", "UPB"), ("DN", "DN"), ("3v3", "VDD"), ("vss", "VSS")):
        x, y = BT.ts_pt(pin)
        near = db.Box(round((x - 0.8) * U), round((y - 0.8) * U), round((x + 0.8) * U), round((y + 0.8) * U))
        if db.Region(d.top.begin_shapes_rec_touching(d.ly.layer(*LAY["v5"]), near)).is_empty():
            d.stack(x, y, "m5", "mt", net)
        else:
            d.rect("m5", x - 0.3, y - 0.3, x + 0.3, y + 0.3, net)
            d.rect("mt", x - 0.4, y - 0.4, x + 0.4, y + 0.4, net)
        win = db.Box(round((x - 1.5) * U), round((y - 0.5) * U), round((x + 1.5) * U), round((y + 2.0) * U))
        for l in ("m5", "mt"):
            for p in (db.Region(d.top.begin_shapes_rec_touching(d.ly.layer(*LAY[l]), win)) & db.Region(win)).each():
                bb = p.bbox()
                d.shapes.append((l, (bb.left / U, bb.bottom / U, bb.right / U, bb.top / U), net))


def hand_routes_c2(d):
    """FLOOR=c2 hand routes.  VCO, prescaler and chain (flipped about the RF_DRV1 row) keep their relative geometry,
    so CORE_CLK, RF_DRV1 and the VCO VSS link are the PLL_TSPFD_C1 routes; MC, FB_1M, VDD_VCO and the
    regulator - loop filter VCTRL jumper are new."""
    mv = BT.mv
    # CORE_CLK (unchanged): VCO CORE_CLK M1 bar -> MT -> prescaler CLK_IN
    d.stack(-8.1, 14.99, "m1", "mt", "CORE_CLK", pad=0.38)
    d.wire("mt", (-8.1, 14.99), (-8.1, 26.91), 0.8, "CORE_CLK")
    d.wire("mt", (-8.1, 26.91), (-7.0, 26.91), 0.8, "CORE_CLK")
    d.stack(-7.0, 26.91, "m2", "mt", "CORE_CLK")
    # MC: prescaler MC pad (M2, -4.71 24.26) -> M4 west under the prescaler's M5 VSS bar (y 23.9 clears its M4
    # stubs) -> M4 north in the channel west of the prescaler -> M4 east between the prescaler top and the divider
    # bottom -> divider modulus_33 (M3; rotated divider: on its bottom edge)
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
    # FB_1M: divider clk_feedback (M3) -> 3.04 um stub out of the divider (old +x, now +y) -> MT; grid to TS_PFD V
    a, b = mv("divider", 73.56, 32.10), mv("divider", 76.60, 32.10)
    d.wire("m3", a, b, 0.40, "FB_1M")
    d.stack(*b, "m3", "mt", "FB_1M")
    ts_ports(d)
    # RF_DRV1 (unchanged): VCO doubler output -> straight M3 west to the chain's S1 gate pin
    d.stack(-19.6, RF_PIN[1], "m1", "m3", "RF_DRV1")
    d.wire("m3", (-19.6, RF_PIN[1]), RF_PIN, 0.28, "RF_DRV1")
    # VDD_VCO: rotated regulator's VOUT M5 bus (top end at y -12.48) -> M5 pad above the regulator -> 4 x via5 ->
    # MetalTop L strap up the east side and west over the VCO (old strap row y -2.85..-0.65) -> VCO VDD landing
    vx0, vx1 = BT.FC.R_RIGHT - 2.86, BT.FC.R_RIGHT - 0.66
    vxc = (vx0 + vx1) / 2
    d.rect("m5", vx0, -13.40, vx1, -8.80, "VDD_VCO")
    for dx_, dy_ in ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)):
        d.rect("v5", vxc + dx_ - 0.13, -10.0 + dy_ - 0.13, vxc + dx_ + 0.13, -10.0 + dy_ + 0.13, "VDD_VCO")
    d.rect("mt", vx0, -11.0, vx1, -0.65, "VDD_VCO")
    d.rect("mt", -3.0, -2.85, vx1, -0.65, "VDD_VCO")
    d.stack(-2.60, -1.85, "m4", "mt", "VDD_VCO")
    # VSS link for the VCO prescaler-buffer tail island (unchanged, VCO frame)
    d.wire("m4", (-3.0, 7.30), (-3.0, 11.70), 0.40, "VSS")
    # VCTRL: loop-filter riser M4 tap (now on the mirrored filter's east edge) -> M4 east -> the rotated regulator's
    # VCTRL track (vertical M4 at x R_LEFT + 11.6..12.0, y Y0 .. Y0 + 59.6)
    lx, ly_ = mv("lf", 152.70, -89.47)
    tx_ = BT.FC.R_RIGHT - 101.28 + 11.8
    d.wire("m4", (lx, ly_), (tx_, ly_), 0.40, "VCTRL")
    HR["VCTRL"] = (round((lx + tx_) / 2, 3), ly_)


def hand_routes(d):
    if BT.C2:
        return hand_routes_c2(d)
    # CORE_CLK: VCO CORE_CLK M1 (a Pi shape; its bottom bar x -8.49..-7.09, y 14.80..15.18 is the A01 landing)
    # -> stack to MT -> north -> prescaler CLK_IN (M2) through the M5 opening at x -7.0
    d.stack(-8.1, 14.99, "m1", "mt", "CORE_CLK", pad=0.38)      # pad = bar height, clear of the 0.23 um stub
    d.wire("mt", (-8.1, 14.99), (-8.1, 26.91), 0.8, "CORE_CLK")
    d.wire("mt", (-8.1, 26.91), (-7.0, 26.91), 0.8, "CORE_CLK")
    d.stack(-7.0, 26.91, "m2", "mt", "CORE_CLK")
    # MC: prescaler MC pad (M2, -4.71 24.26) -> M4 east -> divider modulus_33 (M3, 22.28 24.26)
    d.stack(-4.71, 24.26, "m2", "m4", "MC")
    d.wire("m4", (-4.71, 24.26), (22.28, 24.26), 0.40, "MC")
    d.stack(22.28, 24.26, "m3", "m4", "MC")
    if BT.PFD_TS:
        # FB_1M: divider clk_feedback (M3, 73.56 32.10) -> stack to MT just outside the divider; grid-routed to TS_PFD V
        d.wire("m3", (73.56, 32.10), (76.60, 32.10), 0.40, "FB_1M")
        d.stack(76.60, 32.10, "m3", "mt", "FB_1M")
        for pin, net in (("R", "REF_1M"), ("V", "FB_1M"), ("UPB", "UPB"), ("DN", "DN"), ("3v3", "VDD"), ("vss", "VSS")):
            x, y = BT.ts_pt(pin)
            near = db.Box(round((x - 0.8) * U), round((y - 0.8) * U), round((x + 0.8) * U), round((y + 0.8) * U))
            if db.Region(d.top.begin_shapes_rec_touching(d.ly.layer(*LAY["v5"]), near)).is_empty():
                d.stack(x, y, "m5", "mt", net)                    # TS_PFD boundary ports are on M5
            else:                                                 # TS_PFD already brings the net up to MT here
                d.rect("m5", x - 0.3, y - 0.3, x + 0.3, y + 0.3, net)
                d.rect("mt", x - 0.4, y - 0.4, x + 0.4, y + 0.4, net)
            # the port's own net arrives inside TS_PFD right at the port: register that metal as own for the grid router
            win = db.Box(round((x - 1.5) * U), round((y - 0.5) * U), round((x + 1.5) * U), round((y + 2.0) * U))
            for l in ("m5", "mt"):
                for p in (db.Region(d.top.begin_shapes_rec_touching(d.ly.layer(*LAY[l]), win)) & db.Region(win)).each():
                    b = p.bbox()
                    d.shapes.append((l, (b.left / U, b.bottom / U, b.right / U, b.top / U), net))
    else:
        # FB_1M: divider clk_feedback (M3, 73.56 32.10) -> PFD F_VCO (M3, 77.79 32.10)
        d.wire("m3", (73.56, 32.10), (77.79, 32.10), 0.40, "FB_1M")
    # RF_DRV1: VCO doubler (self-biased 1st inverter output, M1 x -20.04..-16.64 y 4.06..7.02) -> straight M3
    # west to the chain's S1 gate pin; ~14 um
    d.stack(-19.6, RF_PIN[1], "m1", "m3", "RF_DRV1")
    d.wire("m3", (-19.6, RF_PIN[1]), RF_PIN, 0.28, "RF_DRV1")
    # VDD_VCO: regulator VOUT M5 strip (west edge x 12.82, y -2.85..-0.65) -> via5 -> MetalTop over the VCO (its
    # VTUNE M5 ring riser at x 8.18..8.58 blocks M5) -> VCO VDD landing (M4 -2.6 -1.85)
    d.rect("m5", 9.2, -2.85, 13.2, -0.65, "VDD_VCO")
    d.stack(10.4, -1.75, "m5", "mt", "VDD_VCO")
    for dx_, dy_ in ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)):
        d.rect("v5", 10.4 + dx_ - 0.13, -1.75 + dy_ - 0.13, 10.4 + dx_ + 0.13, -1.75 + dy_ + 0.13, "VDD_VCO")
    d.rect("m5", 9.4, -2.75, 11.4, -0.75, "VDD_VCO")
    d.rect("mt", -3.0, -2.85, 11.6, -0.65, "VDD_VCO")
    d.stack(-2.60, -1.85, "m4", "mt", "VDD_VCO")
    # VSS for the VCO prescaler-buffer tail source: its M4 island (x -7.53..-2.12, y 11.42..14.13) is grounded only
    # through a substrate tap inside the VCO (the A01 top metal bridged it) -> M4 link down to VSS M4 (y <= 7.59)
    d.wire("m4", (-3.0, 7.30), (-3.0, 11.70), 0.40, "VSS")
    # VCTRL: regulator pin (M4, 149.12 -89.47) -> loop-filter riser tap (M4, 152.70 -89.47)
    d.wire("m4", (149.12, -89.47), (152.70, -89.47), 0.40, "VCTRL")


# ------------------------------------------------------------------------------------------------- 2
# (net, block, level, x, y): pins that need a MetalTop landing.  level 0..5 = M1..MT
PINS = [
    ("PRESCALED", "prescaler", 2, 4.33, 30.58), ("PRESCALED", "divider", 2, 73.56, 51.14),
    ("UPB", "pfd", 0, 80.80, 30.47), ("UPB", "pump", 1, 101.55, 32.57),
    ("DN", "pfd", 1, 83.45, 29.52), ("DN", "pump", 1, 101.83, 26.72),
    ("VCTRL", "pump", 0, 102.60, 30.27), ("VCTRL", "lf", 3, 152.70, 29.33),
    ("CP_IBIAS", "pump", 0, 99.55, 28.86), ("CP_IBIAS", "bias", 3, 108.20, 31.80),
    ("TAIL_BIAS", "bias", 3, 108.20, 19.80), ("TAIL_BIAS", "vco", 0, -1.36, 12.18),
    ("RST_N", "divider", 1, 55.64, 6.34), ("RST_N", "tx", 2, -70.28, -81.28),
    ("VDD", "vco", 3, -4.41, 18.90), ("VDD", "vco", 3, -22.40, 7.39),
    ("VDD", "chain", 3, *chain_pt(8.0, 13.2)), ("VDD", "chain", 3, *chain_pt(40.0, 13.2)),
    ("VDD", "prescaler", 3, -0.38, 31.91),
    ("VDD", "divider", 4, 48.0, 18.90), ("VDD", "divider", 4, 48.0, 43.90),
    ("VDD", "pfd", 3, 85.0, 33.50), ("VDD", "pump", 3, 96.0, 34.40), ("VDD", "bias", 3, 108.20, 35.00),
    ("VDD", "reg", 5, 146.12, -75.07), ("VDD", "tx", 4, -205.04, 82.67),
    ("VSS", "vco", 3, -3.74, -6.34), ("VSS", "chain", 3, *chain_pt(10.0, 0.1)), ("VSS", "chain", 3, *chain_pt(60.0, 0.1)),
    ("VSS", "prescaler", 4, 15.0, 33.01),
    ("VSS", "divider", 4, 48.0, 22.20), ("VSS", "divider", 4, 48.0, 47.20),
    ("VSS", "pfd", 4, 85.0, 27.40), ("VSS", "pump", 4, 97.35, 30.0), ("VSS", "bias", 3, 108.20, 15.00),
    ("VSS", "reg", 3, 149.12, -87.07), ("VSS", "tx", 4, -240.0, 85.97),
]


TS_LAND = [("REF_1M", "tspfd", *BT.ts_pt("R")), ("FB_1M", "tspfd", *BT.ts_pt("V")),
           ("FB_1M", "divider", *BT.mv("divider", 76.60, 32.10)),
           ("UPB", "tspfd", *BT.ts_pt("UPB")), ("DN", "tspfd", *BT.ts_pt("DN")),
           ("VDD", "tspfd", *BT.ts_pt("3v3")), ("VSS", "tspfd", *BT.ts_pt("vss"))]


# ------------------------------------------------------------------------------------------------- PINS8
# 8-pin final integration (2026-11-28): new pins / landings / hand routes.  Glue-macro pin positions come from their
# LibreLane LEFs; the analog cells' MetalTop landings from dac/dac_cells.json.
LEFL = {"Metal1": 0, "Metal2": 1, "Metal3": 2, "Metal4": 3, "Metal5": 4}


def lef_pins(path):
    """{pin: (level, xc, yc)} of the first PORT rectangle of each signal pin"""
    out, pin, port, lay = {}, None, False, None
    for line in open(path):
        t = line.split()
        if not t:
            continue
        if t[0] == "PIN":
            pin, port = t[1], False
        elif t[0] == "PORT":
            port, lay = True, None
        elif t[0] == "LAYER" and port:
            lay = t[1]
        elif t[0] == "RECT" and port and pin and pin not in out and lay in LEFL:
            x0, y0, x1, y1 = map(float, t[1:5])
            out[pin] = (LEFL[lay], round((x0 + x1) / 2, 3), round((y0 + y1) / 2, 3))
        elif t[0] == "END" and len(t) > 1 and t[1] == pin:
            pin, port = None, False
    return out


P8_LAND = []                 # (net, block, x, y): direct MetalTop landings (analog cells, boundary pads)
P8_LABELS = []               # (name, layer, x, y): boundary pin labels (E03 pins)
if BT.PINS8:
    _dc = json.load(open(os.path.join(HERE, "dac", "dac_cells.json")))

    def _cell_land(block, cell, netmap):
        ox, oy = BT.PLACE[block][4], BT.PLACE[block][5]
        for k, (x, y) in _dc[cell]["land"].items():
            if k in netmap:
                P8_LAND.append((netmap[k], block, round(ox + x, 3), round(oy + y, 3)))
    _cell_land("dacr", "DACR", {**{f"D{i}": f"DAC_D{i}" for i in range(8)}, "DT": "DAC_DT", "M": "DAC_M",
                                "VSS": "VSS", "VSS_A": "VSS"})
    _cell_land("vtn", "VTN", {"M": "DAC_M", "VDD": "VDD", "VSS": "VSS"})
    _cell_land("vcr", "VCR", {"VCTRL": "VCTRL", "VSS": "VSS"})
    _vo = BT.PLACE["vcr"][4:6]
    VCR_PAD = (round(_vo[0] + _dc["VCR"]["land"]["V_CTRL_PAD"][0], 3),
               round(_vo[1] + _dc["VCR"]["land"]["V_CTRL_PAD"][1], 3))
    GL = {}
    for _g in ("glue_a", "glue_b"):
        _lef = BT.PLACE[_g][0].replace("/gds/", "/lef/").replace(".gds", ".lef")
        _o = BT.PLACE[_g][4:6]
        GL[_g] = {k: (lv, round(_o[0] + x, 3), round(_o[1] + y, 3)) for k, (lv, x, y) in lef_pins(_lef).items()}
    TX0 = (-340.0, -95.0)                                   # tx origin in the OLD frame (escapes map it with mv)
    PINS = [(("PRESCALED_N",) + p_[1:]) if (p_[0] == "PRESCALED" and p_[1] == "divider") else p_ for p_ in PINS]
    _FCX = (251.16, 262.36, 226.52, 225.40, 227.64, 264.60, 263.48, 239.96)     # tx LEF fine_code[i] x centres
    _CFG = {0: (2, 22.28, 39.94), 3: (2, 22.28, 46.66), 4: (2, 22.28, 38.82), 5: (2, 73.56, 41.06),
            1: (1, 38.84, 68.82), 2: (1, 37.72, 68.82)}                     # divider cfg pins (old frame)
    ga, gb = GL["glue_a"], GL["glue_b"]
    PINS += [(f"FINE_CODE[{i}]", "tx", 1, TX0[0] + _FCX[i], TX0[1] + 0.28) for i in range(8)]
    PINS += [(f"FINE_CODE[{i}]", "glue_a", *ga[f"fine_code[{i}]"]) for i in range(8)]
    PINS += [(f"DAC_D{i}", "glue_a", *ga[f"dac_d[{i}]"]) for i in range(8)] + [("DAC_DT", "glue_a", *ga["dac_dt"])]
    PINS += [("REF_1M", "glue_a", *ga["ref_1m"]), ("CLK_8M", "glue_a", *ga["clk"]), ("RST_N", "glue_a", *ga["rst_n"]),
             ("CLK_8M", "tx", 2, TX0[0] + 0.28, TX0[1] + 283.64)]
    PINS += [("PRESCALED", "glue_b", *gb["prescaled"]), ("PRESCALED_N", "glue_b", *gb["prescaled_n"]),
             ("FB_1M", "glue_b", *gb["fb_1m"])]
    if "pfd_fb" in gb:          # glue_b r2: PFD feedback mux output -> TS_PFD V (TS_LAND), reset for the strap latch
        PINS += [("PFD_FB", "glue_b", *gb["pfd_fb"]), ("RST_N", "glue_b", *gb["rst_n"])]
        TS_LAND[:] = [(("PFD_FB",) + t[1:]) if (t[0] == "FB_1M" and t[1] == "tspfd") else t for t in TS_LAND]
    PINS += ([(f"CFG[{i}]", "divider", *_CFG[i]) for i in range(6)] +
             [(f"CFG[{i}]", "glue_b", *gb[f"cfg[{i}]"]) for i in range(6)])
    for _g in ("glue_a", "glue_b"):                        # power: the macros' Metal5 straps (first VDD / VSS)
        _o = BT.PLACE[_g][4:6]
        PINS += [("VDD", _g, 4, _o[0] + 22.0, _o[1] + 6.92), ("VSS", _g, 4, _o[0] + 22.0, _o[1] + 10.22)]
    # boundary pins (E03 names): top edge y = TOP_Y
    TIE_A = {"clk_pu": "clk_PU", "clk_pd": "clk_PD", "tx_pu": "Tx_PU", "tx_pd": "Tx_PD", "rst_pu": "reset_n_PU",
             "rst_pd": "reset_n_PD"}
    TIE_B = {"fdbk_out": "clk_fdbk_OUT", "fdbk_oe": "clk_fdbk_OE", "fdbk_ie": "clk_fdbk_IE", "fdbk_pu": "clk_fdbk_PU",
             "fdbk_pd": "clk_fdbk_PD", "fdbk_cs": "clk_fdbk_CS", "fdbk_sl": "clk_fdbk_SL",
             "fdbk_pdrv0": "clk_fdbk_PDRV0", "fdbk_pdrv1": "clk_fdbk_PDRV1"}
    if "fdbk_in" in gb:         # glue_b r2: the pad's Y (clk_fdbk_IN) lands on glue_b's top edge (Metal2)
        TIE_B = {"fdbk_in": "clk_fdbk_IN" if os.environ.get("PADFRAME", "ev2") == "ev2" else "clk_fdbk", **TIE_B}
    for k, n in TIE_A.items():
        P8_LABELS.append((n, "m2", ga[k][1], ga[k][2]))
    for k, n in TIE_B.items():
        P8_LABELS.append((n, "m2", gb[k][1], gb[k][2]))
    BPAD = {"VDD": (-60.0, 3.0), "CLK_8M": (-228.0, 1.0), "RST_N": (-222.0, 1.0)}   # x, width of the MT pin pads
    for n, (x, w) in BPAD.items():
        P8_LAND.append((n, "pin", x, round(BT.TOP_Y - 1.6, 3)))


def pins8_routes(d):
    """ANT / vss straps from the PA to the top edge, the v_ctrl stub, the vdd / clk / reset_n MT pin pads"""
    T = BT.TOP_Y
    # ANT: PA drain M4 strap end (-31.15, <= 74.25) -> MT; 3.5 um MetalTop straight up the channel between the bias
    # block (east edge -35.3) and the divider (west edge -26.0)
    d.stack(-31.15, 74.0, "m4", "mt", "PA_DRAIN")
    d.rect("mt", -34.5, 73.6, -31.0, T, "PA_DRAIN")
    # vss: from the PA ground landing (-28.70, 64.57; the PA return of the split chain rail) 3.8 um MT to the top edge
    d.rect("mt", -30.0, 64.17, -26.2, T, "VSS")
    # v_ctrl: VCR's pad-side landing straight up
    x, y = VCR_PAD
    d.rect("mt", x - 0.4, y - 0.4, x + 0.4, T, "V_CTRL_PAD")
    for n, (x, w) in BPAD.items():
        d.rect("mt", x - w / 2, T - 3.0, x + w / 2, T, n)
    for n, blk, x, y in P8_LAND:                     # the cells' landing pads + stacks are own metal for the router
        if blk != "pin":
            d.shapes.append(("mt", (x - 0.4, y - 0.4, x + 0.4, y + 0.4), n))
            d.shapes.append(("m5", (x - 0.2, y - 0.2, x + 0.2, y + 0.2), n))
    P8_LABELS.extend([("ANT", "mt", -32.75, T - 0.5), ("vss", "mt", -28.10, T - 0.5),
                      ("v_ctrl", "mt", VCR_PAD[0], T - 0.5), ("vdd", "mt", -60.0, T - 0.5),
                      ("clk", "mt", -228.0, T - 0.5), ("reset_n", "mt", -222.0, T - 0.5)])


def escapes(ly, top, d):
    terms = []
    for net, blk, lev, x, y in PINS:
        if BT.PFD_TS and blk == "pfd":
            continue
        if BT.C2:
            if net == "VCTRL" and blk == "lf":         # c2: upper riser tap (local y 169), next to the pump
                x, y = 152.70, 68.315
            if blk != "chain":                         # chain pins are computed with the c2 chain placement already
                x, y = BT.mv(blk, x, y)
        terms.append({"block": blk, "pin": net, "net": net,
                      "pins": [{"pin": net, "level": lev, "xy": [round(x * U), round(y * U)]}]})
    r = Router(ly, top, terms)
    fuse = db.Region(top.begin_shapes_rec(ly.layer(75, 0)))
    r.fuse_near = fuse.sized(1200)
    r.mim_bottom = r.native[4].interacting(fuse)
    land = []
    for t in terms:
        net = t["net"]
        p = t["pins"][0]
        path = r.access(p, net, None, 800)
        if path is None:
            raise RuntimeError(f"no escape for {t['block']}.{net} at {p['xy']}")
        for a, b in zip(path, path[1:]):
            z = a[2]
            r.trace(z, net, a, b)
            if z != b[2]:
                r.trace(b[2], net, b, b)
                r.via(z, a)
        x, y, _ = path[-1]
        # record the drawn escape for the grid router as own-net shapes on M5/MT
        for z, (a, b) in ((pp[2], (pp, qq)) for pp, qq in zip(path, path[1:]) if pp[2] == qq[2]):
            if z >= 4:
                w = (520 if z == 4 else 800) / 2
                d.shapes.append(("m5" if z == 4 else "mt", ((min(a[0], b[0]) - w) / U, (min(a[1], b[1]) - w) / U,
                                                           (max(a[0], b[0]) + w) / U, (max(a[1], b[1]) + w) / U), net))
        d.shapes.append(("mt", ((x - 400) / U, (y - 400) / U, (x + 400) / U, (y + 400) / U), net))
        for (px, py, pz) in path:
            if pz == 4:
                d.shapes.append(("m5", ((px - 260) / U, (py - 260) / U, (px + 260) / U, (py + 260) / U), net))
        land.append((net, t["block"], x / U, y / U))
        print(f"escape {t['block']:9s} {net:10s} -> MT ({x / U:.2f},{y / U:.2f})  {len(path)} steps", flush=True)
    return land


# ------------------------------------------------------------------------------------------------- 3
class Grid:
    """two-layer raster router; layer names RL (index 0) / RH (index 1): 6LM m5 / mt, 5LM m4 / m5"""
    P = 0.75
    SP = {RL: 0.40, RH: 0.70}
    W = {RL: 0.60, RH: 0.80}
    WW = {RL: 2.0, RH: 2.0}           # wide (power)

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = x0, y0
        self.nx = int((x1 - x0) / self.P) + 1
        self.ny = int((y1 - y0) / self.P) + 1
        # blocked counts per layer for normal / wide wires, and per-net own counts
        self.blk = {(l, c): np.zeros((self.nx, self.ny), np.int32) for l in (RL, RH) for c in (0, 1)}
        self.own = {}
        self.via_blk = np.zeros((self.nx, self.ny), bool)

    def ij(self, x, y):
        return int(round((x - self.x0) / self.P)), int(round((y - self.y0) / self.P))

    def xy(self, i, j):
        return self.x0 + i * self.P, self.y0 + j * self.P

    def _span(self, a, b, d, n):
        i0 = max(0, int(np.ceil((a - d - (self.x0 if n == 0 else self.y0)) / self.P - 1e-9)))
        i1 = min((self.nx if n == 0 else self.ny) - 1, int(np.floor((b + d - (self.x0 if n == 0 else self.y0)) / self.P + 1e-9)))
        return i0, i1

    def add(self, l, box, net=None, sign=1):
        if l not in (RL, RH):
            return
        x0, y0, x1, y1 = box
        for c in (0, 1):
            d = self.SP[l] + (self.WW[l] if c else self.W[l]) / 2
            i0, i1 = self._span(x0, x1, d, 0)
            j0, j1 = self._span(y0, y1, d, 1)
            if i0 > i1 or j0 > j1:
                continue
            self.blk[(l, c)][i0:i1 + 1, j0:j1 + 1] += sign
            if net is not None:
                key = (net, l, c)
                if key not in self.own:
                    self.own[key] = np.zeros((self.nx, self.ny), np.int32)
                self.own[key][i0:i1 + 1, j0:j1 + 1] += sign

    def own_add(self, l, box, net):
        for c in (0, 1):
            d = self.SP[l] + (self.WW[l] if c else self.W[l]) / 2
            i0, i1 = self._span(box[0], box[2], d, 0); j0, j1 = self._span(box[1], box[3], d, 1)
            key = (net, l, c)
            self.own.setdefault(key, np.zeros((self.nx, self.ny), np.int32))
            self.own[key][i0:i1 + 1, j0:j1 + 1] += 1

    def free(self, net, l, c):
        b = self.blk[(l, c)]
        o = self.own.get((net, l, c))
        return (b == 0) if o is None else (b - o <= 0)       # <= : a shape registered twice as own stays free

    def route(self, net, src, dst, c, win):
        """A* from a set of (i,j,layer) sources to a set of targets; layers 0=RL 1=RH"""
        fr = [self.free(net, RL, c), self.free(net, RH, c)]
        vfree = ~self.via_blk
        (wi0, wj0, wi1, wj1) = win
        tgt = set(dst)
        ti = np.array([t[0] for t in dst]); tj = np.array([t[1] for t in dst])
        h = lambda i, j: int(np.min(np.abs(ti - i) + np.abs(tj - j)))
        cost = {}
        prev = {}
        q = []
        for s in src:
            cost[s] = 0
            heapq.heappush(q, (h(s[0], s[1]), 0, s))
        stepc = (3, 2)                      # m5 / mt step cost
        while q:
            _, g, n = heapq.heappop(q)
            if cost.get(n) != g:
                continue
            if n in tgt:
                path = [n]
                while path[-1] in prev:
                    path.append(prev[path[-1]])
                return path[::-1]
            i, j, k = n
            nb = [(i + 1, j, k), (i - 1, j, k), (i, j + 1, k), (i, j - 1, k), (i, j, 1 - k)]
            for m in nb:
                mi, mj, mk = m
                if not (wi0 <= mi <= wi1 and wj0 <= mj <= wj1):
                    continue
                if not fr[mk][mi, mj] and m not in tgt:
                    continue
                if mk != k:
                    if not (vfree[i, j] and fr[0][i, j] and fr[1][i, j]):
                        continue
                    ng = g + 6
                else:
                    ng = g + stepc[mk]
                if ng < cost.get(m, 1e18):
                    cost[m] = ng
                    prev[m] = n
                    heapq.heappush(q, (ng + 2 * h(mi, mj), ng, m))
        return None


class RouteFail(RuntimeError):
    def __init__(self, net):
        super().__init__(net); self.net = net


def grid_route(ly, top, d, land, order=None):
    if BT.C2:
        bb = top.dbbox()
        g = Grid(bb.left - 10.0, bb.bottom - 10.0, bb.right + 10.0, bb.top + 10.0)
    else:
        g = Grid(-350.0, -110.0, 375.0, 212.0)
    # obstacles: every existing M5 / MT shape (flattened); MIM keep-outs
    for l in ("m5", "mt"):
        reg = db.Region(top.begin_shapes_rec(ly.layer(*LAY[l])))
        for p in reg.each():
            b = p.bbox()
            g.add(l, (b.left / U, b.bottom / U, b.right / U, b.top / U))
    fuse = db.Region(top.begin_shapes_rec(ly.layer(75, 0))).merged()
    for p in fuse.each():
        b = p.bbox()
        bx = (b.left / U, b.bottom / U, b.right / U, b.top / U)
        g.add("m5", (bx[0] - 2.3, bx[1] - 2.3, bx[2] + 2.3, bx[3] + 2.3))          # MIMTM.1 (1.06 + 1.2)
        i0, i1 = g._span(bx[0], bx[2], 1.6, 0); j0, j1 = g._span(bx[1], bx[3], 1.6, 1)
        g.via_blk[i0:i1 + 1, j0:j1 + 1] = True
    # own-net shapes (hand routes + escapes) were drawn into the layout already: register them as owned
    for l, box, net in d.shapes:
        if net is not None and l in ("m5", "mt"):
            for c in (0, 1):
                d_ = g.SP[l] + (g.WW[l] if c else g.W[l]) / 2
                i0, i1 = g._span(box[0], box[2], d_, 0); j0, j1 = g._span(box[1], box[3], d_, 1)
                key = (net, l, c)
                g.own.setdefault(key, np.zeros((g.nx, g.ny), np.int32))
                g.own[key][i0:i1 + 1, j0:j1 + 1] += 1
    # LF VSS MetalTop strap (west edge of the loop-filter plates) is a VSS pin
    if BT.C2:
        _a = BT.mv("lf", 176.7 - 2.1, -100.67 + 0.3)
        _b = BT.mv("lf", 176.7 + 2.6, -100.67 + 169.19)
        lf_vss = (min(_a[0], _b[0]), min(_a[1], _b[1]), max(_a[0], _b[0]), max(_a[1], _b[1]))
        lf_vss_y = BT.mv("lf", 176.7, 0.0)[1]
    else:
        lf_vss = (BT.PLACE["lf"][4] - 2.1, BT.PLACE["lf"][5] + 0.3, BT.PLACE["lf"][4] + 2.6, BT.PLACE["lf"][5] + 169.19)
        lf_vss_y = 0.0
    g.own_add("mt", lf_vss, "VSS")
    nets = {}
    for net, blk, x, y in land:
        nets.setdefault(net, []).append((x, y))
    order = order or ([n for n in nets if n not in ("VSS", "VDD")] + ["VSS", "VDD"])
    for net in order:
        pts = nets[net]
        c = 1 if net in ("VSS", "VDD") else 0
        w = g.WW["mt"] if c else g.W["mt"]
        wm5 = g.WW["m5"] if c else g.W["m5"]
        # snap landings to grid nodes with an MT stub
        nodes = []
        for (x, y) in pts:
            i, j = g.ij(x, y)
            gx, gy = g.xy(i, j)
            d.wire("mt", (x, y), (gx, y), 0.8, net); d.wire("mt", (gx, y), (gx, gy), 0.8, net)
            g.add("mt", (min(x, gx) - 0.4, y - 0.4, max(x, gx) + 0.4, y + 0.4), net)
            g.add("mt", (gx - 0.4, min(y, gy) - 0.4, gx + 0.4, max(y, gy) + 0.4), net)
            nodes.append((i, j, 1))
        if net == "VSS":
            i, j = g.ij((lf_vss[0] + lf_vss[2]) / 2, lf_vss_y)
            nodes.append((i, j, 1))
        tree = {nodes[0]}
        drawn = []
        pin_nodes = [(n[0], n[1]) for n in nodes]
        near_pin = lambda a: any(abs(a[0] - p[0]) * g.P <= 3.0 and abs(a[1] - p[1]) * g.P <= 3.0 for p in pin_nodes)
        for tgt in nodes[1:]:
            allx = [n[0] for n in tree] + [tgt[0]]; ally = [n[1] for n in tree] + [tgt[1]]
            m = int(30 / g.P)
            win = (max(0, min(allx) - m), max(0, min(ally) - m), min(g.nx - 1, max(allx) + m), min(g.ny - 1, max(ally) + m))
            path = g.route(net, list(tree), [tgt], c, win)
            cc = c
            if path is None and c == 1:                    # tight last leg: normal width
                path = g.route(net, list(tree), [tgt], 0, win)
                cc = 0
            if path is None:
                print(f"grid route failed: {net} -> {g.xy(tgt[0], tgt[1])}", flush=True)
                raise RouteFail(net)
            tree |= set(path)
            drawn.append((path, cc))
            w = g.WW["mt"] if cc else g.W["mt"]
            wm5 = g.WW["m5"] if cc else g.W["m5"]
            # register as own + obstacle immediately
            for a, b in zip(path, path[1:]):
                if a[2] == b[2]:
                    l = "mt" if a[2] else "m5"
                    ww = w if a[2] else wm5
                    if cc and (near_pin(a) or near_pin(b)):
                        ww = g.W[l]
                    (xa, ya), (xb, yb) = g.xy(a[0], a[1]), g.xy(b[0], b[1])
                    box = (min(xa, xb) - ww / 2, min(ya, yb) - ww / 2, max(xa, xb) + ww / 2, max(ya, yb) + ww / 2)
                    g.add(l, box, net)
        # draw
        for path, cc in drawn:
            w = g.WW["mt"] if cc else g.W["mt"]
            wm5 = g.WW["m5"] if cc else g.W["m5"]
            for a, b in zip(path, path[1:]):
                (xa, ya), (xb, yb) = g.xy(a[0], a[1]), g.xy(b[0], b[1])
                narrow = cc and (near_pin(a) or near_pin(b))
                if a[2] == b[2]:
                    l = "mt" if a[2] else "m5"
                    d.wire(l, (xa, ya), (xb, yb), g.W[l] if narrow else (w if a[2] else wm5), net)
                else:
                    d.stack(xa, ya, "m5", "mt")
                    if cc and not narrow:
                        for dx, dy in ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)):
                            d.rect("v5", xa + dx - 0.13, ya + dy - 0.13, xa + dx + 0.13, ya + dy + 0.13)
                        d.rect("m5", xa - 1.0, ya - 1.0, xa + 1.0, ya + 1.0); d.rect("mt", xa - 1.0, ya - 1.0, xa + 1.0, ya + 1.0)
        # close same-net gaps (< spacing) on M5/MT: morphological closing of the net's own shapes
        for l, sp in (("m5", 300), ("mt", 480)):
            own = db.Region()
            for ll, box, nn in d.shapes:
                if ll == l and nn == net:
                    own.insert(db.Box(*[round(v * U) for v in box]))
            if net == "VSS" and l == "mt":          # the loop filter's VSS MetalTop strap is a VSS shape too
                own.insert(db.Box(*[round(v * U) for v in lf_vss]))
            own.merge()
            fill = own.sized(sp // 2 + 5).sized(-(sp // 2 + 5)) - own
            for p in fill.each():
                top.shapes(ly.layer(*LAY[l])).insert(p)
        L = sum(len(p) for p, _ in drawn) * g.P
        print(f"grid {net:10s} {len(pts)} pins  ~{L:.0f} um", flush=True)


# ------------------------------------------------------------------------------------------------- 4
PORTS = [  # (name, layer, x, y)  labels at the pin metal
    ("VTUNE", "m1", -11.70, 14.18), ("RF_DRV1", "m3", -25.0, RF_PIN[1]), ("REF_1M", "m2", 89.11, 32.10),
    ("PA_DRAIN", "m4", *PA_PIN),
    ("CORE_CLK", "mt", -8.0, 20.0), ("VDD_VCO", "mt", 5.0, -1.75), ("MC", "m4", 10.0, 24.26),
    ("FB_1M", "m3", 75.5, 32.10),
    ("CFG[0]", "m3", 22.28, 39.94), ("CFG[3]", "m3", 22.28, 46.66), ("CFG[4]", "m3", 22.28, 38.82),
    ("CFG[5]", "m3", 73.56, 41.06), ("CFG[1]", "m2", 38.84, 68.82), ("CFG[2]", "m2", 37.72, 68.82),
]


def main():
    order = ["UPB", "DN", "CP_IBIAS", "VCTRL", "PRESCALED", "TAIL_BIAS", "RST_N", "VSS", "VDD"]
    if BT.PFD_TS:
        order = ["FB_1M"] + order
    if BT.PINS8:
        order = (["FB_1M", "UPB", "DN", "CP_IBIAS", "VCTRL", "PRESCALED", "PRESCALED_N", "TAIL_BIAS", "RST_N",
                  "REF_1M", "CLK_8M", "DAC_M"] + [f"FINE_CODE[{i}]" for i in range(8)] +
                 [f"DAC_D{i}" for i in range(8)] + ["DAC_DT"] + [f"CFG[{i}]" for i in range(6)] + ["VSS", "VDD"])
    for attempt in range(12):
        ly, top, cells = BT.assemble()
        d = Draw(ly, top)
        hand_routes(d)
        if BT.PINS8:
            pins8_routes(d)
        land = escapes(ly, top, d) if attempt == 0 else escapes_quiet(ly, top, d)
        if BT.PFD_TS:
            land = land + [tuple(t) for t in TS_LAND]
        if BT.PINS8:
            land = land + [tuple(t) for t in P8_LAND]
        try:
            grid_route(ly, top, d, land, order)
            break
        except RouteFail as e:
            order.remove(e.net)
            order.insert(0, e.net)
            print("retry with order", order, flush=True)
    else:
        raise SystemExit("routing failed")
    if BT.C2 and os.environ.get("PA_VSS_STACKS", "1") != "0":
        pa_vss_stacks(ly, top, d)
    for name, l, x, y in PORTS:
        if BT.PFD_TS and name == "REF_1M":
            name, l, x, y = "REF_1M", "mt", *BT.ts_pt("R")
        elif BT.C2 and name == "MC":
            x, y = HR["MC"]
        elif BT.C2 and (name == "FB_1M" or name.startswith("CFG")):
            x, y = BT.mv("divider", x, y)
        d.label(l, name, x, y)
    for net, blk, x, y in land:
        d.label("mt", net, x, y)
    if BT.PINS8:
        seen_ = set()
        for name, l, x, y in P8_LABELS:
            if name not in seen_:
                d.label(l, name, x, y); seen_.add(name)
    ly.write(os.path.join(HERE, BT.TOP + ".gds"))
    json.dump({"land": land, "order": order, "hr": HR, "p8_labels": P8_LABELS},
              open(os.path.join(HERE, BT.PINS_JSON), "w"), indent=1)
    b = top.dbbox()
    print(f"wrote {BT.TOP}.gds  bbox {b.left:.2f},{b.bottom:.2f} .. {b.right:.2f},{b.top:.2f}")


def pa_vss_stacks(ly, top, d):
    """Chain fix (2026-11-28): the PA ground segment of RF_CHAIN_PA (split from the chain rail) reaches the VSS grid
    through the single escape stack at chain-local x 60 only (via4 + via5, ~8 ohm of the PA's 9.4 ohm return).  Add
    M4 -> MT stacks every 1 um along the PA's M4 strap (local x 54.5 .. 64.5, clear of the escape stack), each under
    VSS MetalTop that the grid router already put over the landing (the E03 vss pin).  A stack is skipped if any
    MT / M5 / M4 shape of another net could be in reach (only checked against this routing's own-net list)."""
    mt = db.Region(top.begin_shapes_rec(ly.layer(*LAY["mt"]))).merged()
    m5 = db.Region(top.begin_shapes_rec(ly.layer(*LAY["m5"])))
    lx, ly_ = chain_pt(60.0, 0.1)
    landing = [p for p in mt.each() if p.inside(db.Point(round(lx * U), round(ly_ * U)))]
    if not landing:
        print("pa_vss_stacks: no MetalTop at the PA VSS landing -> skipped", flush=True)
        return
    vss_mt = db.Region(landing[0])
    n = 0
    for xl in (54.5, 55.5, 56.5, 57.5, 58.5, 61.5, 62.5, 63.5, 64.5):
        x, y = chain_pt(xl, 0.1)
        pad_mt = db.Box(round((x - 0.4) * U), round((y - 0.4) * U), round((x + 0.4) * U), round((y + 0.4) * U))
        keep5 = db.Box(round((x - 0.3 - 0.3) * U), round((y - 0.3 - 0.3) * U), round((x + 0.3 + 0.3) * U),
                       round((y + 0.3 + 0.3) * U))
        if not (db.Region(pad_mt) - vss_mt).is_empty() or not (m5 & db.Region(keep5)).is_empty():
            print(f"pa_vss_stacks: local x {xl} skipped (MetalTop not VSS-covered or M5 nearby)", flush=True)
            continue
        d.stack(x, y, "m4", "mt", "VSS")
        n += 1
    print(f"pa_vss_stacks: {n} extra M4->MT stacks on the PA ground strap", flush=True)


def escapes_quiet(ly, top, d):
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        return escapes(ly, top, d)


if __name__ == "__main__":
    main()
