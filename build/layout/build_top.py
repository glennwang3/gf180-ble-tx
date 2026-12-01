#!/usr/bin/env python3
"""
PLL_COMPACT: compact BLE PLL / TX integration (GF180MCU, 6-metal E stack).

  low-cap Schottky VCO (Differential_VCO_LC: delivered cell minus the doubler's 2nd / 3rd inverters)  origin
  RF_CHAIN_PA (graded self-biased chain + 50u class-C PA), rotated     west of the VCO, RF_DRV1 link ~14 um
  32/33 prescaler (mirrored)                                          on top of the VCO, CORE_CLK ~12 um
  integer-N divider (mirrored in x)                                   right of the prescaler, MC ~2.5 um
  PFD (mirrored) + charge pump                                        right of the divider, FB_1M ~4 um
  VCO_REG_L (3.3 V tracking regulator)                                right of the VCO, VDD_VCO M5 strap
  PLL_LF_L (stacked MIM + MOS loop filter)                            right of the regulator
  ble_tx_uart (digital)                                               left, away from the VCO

Stage 1 (this file): placement + pin table.  Routing is added by route_top.py.
"""
import json
import os
import klayout.db as db

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "/foss/designs/pll_integration_repo"
TOP = "PLL_COMPACT"
U = 1000
import lm  # noqa: E402  (5LM default: the converted cells in layout/lm5, top PLL_C5)
L5 = lm.OUT

# name: (gds, cell, rot, mirror, dx, dy)   (klayout Trans: mirror at x axis first, then rotate)
PLACE = {
    # VCO_CC (default on, 2026-11-28): CORE_CLK fix (vco_cc/build_vco_cc.py: AC-coupled self-biased CORE_CLK
    # inverter, 6x6 MIM + ~38 kOhm); VCO_CC=0 = the previous cell
    "vco": ((f"{HERE}/vco_lc/Differential_VCO_LC.gds" if os.environ.get("VCO_CC") == "0" else
             f"{HERE}/vco_cc/Differential_VCO_LC.gds"), "Differential_VCO_LC", 0, False, 0.0, 0.0),
    "prescaler": (f"{REPO}/analog/pll_blocks/prescaler/32_33_Prescaler_fixed.gds", "32_33_Complete_Prescaler", 0, True, -27.28, 41.76),
    "divider": (f"{REPO}/analog/pll_blocks/integer_n_divider/ble_feedback_divider.gds", "ble_feedback_divider", 2, True, 73.84, 6.06),
    "pfd": (f"{REPO}/analog/team_designs/Phase_detector/Phase_Detector_FE_fixed.gds", "Phase_Detector_FE", 2, True, 85.0, 30.27),
    "pump": (f"{REPO}/analog/pll_blocks/charge_pump/Charge_Pump_FE_fixed.gds", "Charge_Pump_FE", 0, False, 99.3, 30.27),
    "reg": (f"{HERE}/VCO_REG_L.gds", "VCO_REG_L", 0, False, 13.32, -101.27),
    "lf": (f"{HERE}/PLL_LF_L.gds", "PLL_LF_L", 0, False, 176.7, -100.67),
    "chain": (f"{HERE}/RF_CHAIN_PA.gds", "RF_CHAIN_PA", 3, True, -28.6, 6.43),     # (x, y) -> (-y - 28.6, -x + 6.43)
    "bias": (f"{HERE}/PLL_BIAS.gds", "PLL_BIAS", 0, False, 108.0, 3.2),
    "tx": (f"{REPO}/tapeout/ble_tx_uart/gds/ble_tx_uart.gds", "ble_tx_uart", 0, False, -340.0, -95.0),
}

# PFD_VARIANT=ts: the three-state PFD (TS_PFD, Centurelli et al. Fig. 4, from the user's TSPC cells) replaces the A01
# Phase_Detector_FE; it sits above the divider / bias (x 76 .. 156, y 72 .. 98).  Writes PLL_TSPFD.
PFD_TS = os.environ.get("PFD_VARIANT") == "ts"
TS0 = (76.0, 98.5)
TS_PIN = {"R": (4.0, -26.0), "V": (10.0, -26.0), "DN": (16.0, -26.0), "UPB": (22.0, -26.0),
          "vss": (30.0, -26.0), "3v3": (38.0, -26.0)}         # TS_PFD boundary ports (M5, below its bottom row)
ts_pt = lambda name: (round(TS0[0] + TS_PIN[name][0], 3), round(TS0[1] + TS_PIN[name][1], 3))
PINS_JSON = "pins_tspfd.json" if PFD_TS else "pins.json"
if PFD_TS:
    TOP = "PLL_TSPFD"
    del PLACE["pfd"]
    PLACE["tspfd"] = ("/foss/designs/Tri_State_Phase_Detector/TS_PFD.gds", "TS_PFD", 0, False, *TS0)
# LF_VARIANT=c10: PLL_LF_L10 (C1 10 pF: + 8.7 pF MIM row above the filter, build_lf10.py).  Writes <TOP>_C1.
LF10 = os.environ.get("LF_VARIANT") == "c10"
if LF10:
    TOP = TOP + "_C1"
    PINS_JSON = PINS_JSON.replace(".json", "_c1.json")
    PLACE["lf"] = (f"{HERE}/PLL_LF_L10.gds", "PLL_LF_L10", 0, False, 176.7, -100.67)


# FLOOR=c2: compact floorplan (floor_c2.py) of PLL_TSPFD_C1 (forces PFD_VARIANT=ts + LF_VARIANT=c10).  Writes PLL_C2.
# mv(block, x, y) maps an old-frame (PLL_TSPFD_C1) pin coordinate of 'block' to the current frame (identity unless c2).
C2 = os.environ.get("FLOOR") == "c2"
mv = lambda block, x, y: (x, y)          # noqa: E731
if C2:
    import floor_c2 as FC
    if not (PFD_TS and LF10):
        raise SystemExit("FLOOR=c2 needs PFD_VARIANT=ts LF_VARIANT=c10")
    TOP = "PLL_C2"
    PINS_JSON = "pins_c2.json"
    for _k in list(PLACE):
        PLACE[_k] = PLACE[_k][:2] + FC.place_tuple(_k)
    mv = FC.mv
    _ts_old = ts_pt
    ts_pt = lambda name: FC.mv("tspfd", *_ts_old(name))      # noqa: E731

# PINS8 (default on with FLOOR=c2; 2026-11-28 "fully functional with the 8 info.yaml pins"): blocks that make every
# bias / control on-chip, placed directly in the c2 frame (DIRECT: their pin coordinates are c2 coordinates).
#   glue_a  e03_glue_a (LibreLane): 1 MHz reference (clk / 8), VTUNE DAC drivers, clk / Tx / reset_n pad ties
#   glue_b  e03_glue_b (LibreLane): divider clock inverter (MC race fix), cfg = 17 (ch 37), clk_fdbk buffer + ties,
#           PFD feedback mux (divider / clk_fdbk pin, strapped at reset_n release)
#   dacr    R-2R ladder + attenuator stage 1 (dac/build_dac.py)
#   vtn     attenuator stage 2 + VTUNE bias + decap, east of the VCO (drawn in c2 coordinates, at the origin)
#   vcr     100 kOhm isolation resistor VCTRL -> v_ctrl pad
PINS8 = C2 and os.environ.get("PINS8", "1") != "0"
DIRECT = set()
TOP_Y = 150.82                       # top edge of the c2 bounding box (the tx macro's top)
if PINS8:
    G = "/foss/designs/pll_compact/glue"
    PLACE["glue_a"] = (f"{G}/glue_a/runs/r1/final/gds/e03_glue_a.gds", "e03_glue_a", 0, False, -279.0, TOP_Y - 34.0)
    # glue_b r2 (2026-11-29): + PFD feedback select strapped at reset (clk_fdbk pin -> PFD V); GLUE_B_RUN=r1: old macro
    # glue_b r3 (2026-11-30): pad input enable IE = not OE (was tied to 1; the pad's IE = OE = 1 is not allowed), same pins
    PLACE["glue_b"] = (f"{G}/glue_b/runs/{os.environ.get('GLUE_B_RUN', 'r3')}/final/gds/e03_glue_b.gds", "e03_glue_b", 0,
                       False, -10.0, TOP_Y - 28.0)
    PLACE["dacr"] = (f"{HERE}/dac/dacr.gds", "DACR", 0, False, -270.2, 62.4)
    PLACE["vtn"] = (f"{HERE}/dac/vtn.gds", "VTN", 0, False, 0.0, 0.0)
    PLACE["vcr"] = (f"{HERE}/dac/vcr.gds", "VCR", 0, False, -124.8, TOP_Y - 15.2)
    DIRECT = {"glue_a", "glue_b", "dacr", "vtn", "vcr"}
    TOP = "PLL_C3"
    PINS_JSON = "pins_c3.json"
    if lm.LM5:
        # 5LM cells (layout/lm5); glue_a + DACR next to the widened tx - filter channel (glue_a west edge = filter
        # west edge + 2 um: its fine_code pins face the channel)
        PLACE["vco"] = (f"{L5}/vco/Differential_VCO_LC.gds",) + PLACE["vco"][1:]
        PLACE["reg"] = (f"{L5}/VCO_REG_L.gds",) + PLACE["reg"][1:]
        PLACE["lf"] = (f"{L5}/PLL_LF_L10.gds",) + PLACE["lf"][1:]
        PLACE["chain"] = (f"{L5}/RF_CHAIN_PA.gds",) + PLACE["chain"][1:]
        PLACE["tspfd"] = (f"{L5}/TS_PFD.gds",) + PLACE["tspfd"][1:]
        GA_X = round(FC.box("lf").left + 2.0, 3)
        PLACE["glue_a"] = (PLACE["glue_a"][0], "e03_glue_a", 0, False, GA_X, TOP_Y - 34.0)
        PLACE["dacr"] = (f"{L5}/dac/dacr.gds", "DACR", 0, False, round(GA_X + 8.8, 3), 62.4)
        PLACE["vtn"] = (f"{L5}/dac/vtn.gds",) + PLACE["vtn"][1:]
        # final chip (padring v9): v_ctrl exposes VTUNE -> the 100 kOhm isolation cell sits east of VTN / the divider
        # (VTUNE input next to VTN's VTUNE pad), its pad side runs to the block's top-left corner (pad N06)
        PLACE["vcr"] = (f"{L5}/dac/vcr.gds", "VCR", 0, False, 42.0, 0.0)
        TOP = "PLL_C5"
        PINS_JSON = "pins_c5.json"
    _mv2 = mv
    mv = lambda block, x, y: (x, y) if block in DIRECT else _mv2(block, x, y)      # noqa: E731


def trans(rot, mirror, dx, dy):
    return db.Trans(rot, mirror, round(dx * U), round(dy * U))


def assemble():
    ly = db.Layout(); ly.dbu = 0.001
    opt = db.LoadLayoutOptions()
    opt.cell_conflict_resolution = db.LoadLayoutOptions.RenameCell
    top = ly.create_cell(TOP)
    cells = {}
    for key, (gds, cname, rot, mir, dx, dy) in PLACE.items():
        before = {c.cell_index() for c in ly.each_cell()}
        ly.read(gds, opt)
        new = [c for c in ly.each_cell() if c.cell_index() not in before]
        cell = next(c for c in new if c.name.split("$")[0] == cname)
        top.insert(db.CellInstArray(cell.cell_index(), trans(rot, mir, dx, dy)))
        cells[key] = cell
    for c in list(ly.top_cells()):
        if c.cell_index() != top.cell_index():
            ly.delete_cell_rec(c.cell_index())
    return ly, top, cells


if __name__ == "__main__":
    ly, top, cells = assemble()
    boxes = {}
    for key, cell in cells.items():
        inst = next(i for i in top.each_inst() if i.cell_index == cell.cell_index())
        b = inst.dbbox()
        boxes[key] = b
        print(f"{key:10s} {cell.name:28s} bbox {b.left:8.2f},{b.bottom:8.2f} .. {b.right:8.2f},{b.top:8.2f}")
    keys = list(boxes)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if boxes[a].overlaps(boxes[b]) or (boxes[a] & boxes[b]).area() > 0:
                print("OVERLAP", a, b)
    ly.write(os.path.join(HERE, "placed.gds"))
    b = top.dbbox()
    print(f"TOP bbox {b.left:.2f},{b.bottom:.2f} .. {b.right:.2f},{b.top:.2f}  ({b.width():.1f} x {b.height():.1f})")
