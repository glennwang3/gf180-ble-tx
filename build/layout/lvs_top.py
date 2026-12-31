#!/usr/bin/env python3
"""
Top-level LVS of PLL_COMPACT (or PLL_TSPFD with PFD_VARIANT=ts).

Reference = one instance per macro, each macro's schematic netlist, wired by the intended top-level net map below.
            Final chip (since 2026-12-31): the blocks listed in SCHEM use the netlists of build/spice/macros.  Before,
            seven of them used an extraction of their own layout, so LVS could not find an error inside them.
Layout    = the top cell flattened, ALL labels removed, then exactly one label per top-level net
            (so magic cannot join nets through same-name labels).
"""
import json
import os
import re
import subprocess
import klayout.db as db
import build_top as BT

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, ("lvs_top_ts" if BT.PFD_TS else "lvs_top") + ("_c1" if BT.LF10 else ""))
if BT.C2:
    OUT = os.path.join(HERE, "lvs_top_c2")
if BT.PINS8:
    OUT = os.path.join(HERE, "lvs_top_c3")
import lm  # noqa: E402
# 5LM (lm.LM5, default): PLL_C5 in layout/lm5 (gf180mcuD + Schottky-fix magic tech, M5 = top metal: labels on 81/10)
DIRJ = lm.OUT if (lm.LM5 and BT.PINS8) else HERE         # where the top GDS / pins json live
if lm.LM5 and BT.PINS8:
    OUT = os.path.join(lm.OUT, "lvs_top_c5")
    os.environ["EXT_TECH"] = lm.TECH
TL = (81, 10) if lm.LM5 else (53, 10)                     # top-metal label layer
TOPN = BT.TOP
VCO_REF = os.path.join(HERE, "vco_lc", "ref_lc.spice")      # vco_lc/make_ref.py
if os.environ.get("VCO_CC") != "0":
    VCO_REF = os.path.join(HERE, "vco_cc", "ref_cc.spice")  # CORE_CLK fix (vco_cc/build_vco_cc.py)
if lm.LM5:
    VCO_REF = os.path.join(lm.OUT, "vco", "ref_5lm.spice")  # vco_cc/build_vco_5lm.py
from route_top import chain_label  # noqa: E402
PA_PIN = chain_label("PA_DRAIN")
CODES = {f"fine_code[{i}]": f"FINE_CODE[{i}]" for i in range(8)}
MAP = {
    "prescaler": {"VDD": "VDD", "VSS": "VSS", "CLK_IN": "CORE_CLK", "MC": "MC", "CLK_OUT": "PRESCALED"},
    "divider": {"VDD": "VDD", "VSS": "VSS", "rst_n": "RST_N", "clk_prescaled": "PRESCALED", "clk_feedback": "FB_1M",
                "modulus_33": "MC", **{f"cfg_divider[{i}]": f"CFG[{i}]" for i in range(6)}},
    "pfd": {"VDD": "VDD", "VSS": "VSS", "F_REF": "REF_1M", "F_VCO": "FB_1M", "UPb": "UPB", "DN": "DN"},
    "pump": {"VDD": "VDD", "VSS": "VSS", "UPb": "UPB", "DN": "DN", "IBIAS": "CP_IBIAS", "OUT": "VCTRL"},
    "tx": {"VDD": "VDD", "VSS": "VSS", "clk": "CLK_8M", "rst_n": "RST_N", "uart_rx": "UART_RX", "code_valid": "CODE_VALID",
           "air_bit": "AIR_BIT", "sym_strobe": "SYM_STROBE", **CODES},
    "vco": {"VDD": "VDD_VCO", "VSS": "VSS", "VTUNE": "VTUNE", "TAIL_BIAS": "TAIL_BIAS", "CORE_CLK": "CORE_CLK",
            "RF_DRV1": "RF_DRV1", "VBUF_DOUBLER": "VDD", "VBUF_DIFF": "VDD"},
    "reg": {"VIN": "VDD", "VCTRL": "VCTRL", "VOUT": "VDD_VCO", "VSS": "VSS"},
    "lf": {"VCTRL": "VCTRL", "VSS": "VSS"},
    "chain": {"RF_DRV1": "RF_DRV1", "VDD": "VDD", "VSS": "VSS", "PA_DRAIN": "PA_DRAIN"},
    "bias": {"VDD": "VDD", "VSS": "VSS", "IBIAS": "CP_IBIAS", "TAIL_BIAS": "TAIL_BIAS"},
}
MAP["tspfd"] = {"R": "REF_1M", "V": "FB_1M", "UPB": "UPB", "DN": "DN", "3v3": "VDD", "vss": "VSS"}
# PINS8: 8-pin final integration (glue macros, VTUNE DAC, v_ctrl isolation); E03 pin names for the pad-control ties
P8_TIES_A = {"clk_pu": "clk_PU", "clk_pd": "clk_PD", "tx_pu": "Tx_PU", "tx_pd": "Tx_PD", "rst_pu": "reset_n_PU",
             "rst_pd": "reset_n_PD"}
P8_TIES_B = {"fdbk_out": "clk_fdbk_OUT", "fdbk_oe": "clk_fdbk_OE", "fdbk_ie": "clk_fdbk_IE", "fdbk_pu": "clk_fdbk_PU",
             "fdbk_pd": "clk_fdbk_PD", "fdbk_cs": "clk_fdbk_CS", "fdbk_sl": "clk_fdbk_SL",
             "fdbk_pdrv0": "clk_fdbk_PDRV0", "fdbk_pdrv1": "clk_fdbk_PDRV1"}
if BT.PINS8:
    MAP["divider"]["clk_prescaled"] = "PRESCALED_N"
    MAP["glue_a"] = {"VDD": "VDD", "VSS": "VSS", "clk": "CLK_8M", "rst_n": "RST_N", "ref_1m": "REF_1M",
                     "dac_dt": "DAC_DT", **{f"fine_code[{i}]": f"FINE_CODE[{i}]" for i in range(8)},
                     **{f"dac_d[{i}]": f"DAC_D{i}" for i in range(8)}, **P8_TIES_A}
    MAP["glue_b"] = {"VDD": "VDD", "VSS": "VSS", "prescaled": "PRESCALED", "prescaled_n": "PRESCALED_N",
                     "fb_1m": "FB_1M", **{f"cfg[{i}]": f"CFG[{i}]" for i in range(6)}, **P8_TIES_B}
    MAP["dacr"] = {"DT": "DAC_DT", **{f"D{i}": f"DAC_D{i}" for i in range(8)}, "M": "DAC_M", "VSS": "VSS"}
    MAP["vtn"] = {"M": "DAC_M", "VDD": "VDD", "VSS": "VSS", "VTUNE": "VTUNE"}
    MAP["vcr"] = {"VCTRL": "VCTRL", "V_CTRL_PAD": "V_CTRL_PAD", "VSS": "VSS"}
    if lm.LM5:
        MAP["vcr"]["VCTRL"] = "VTUNE"        # final chip: the v_ctrl pad exposes VTUNE through VCR's 100 kOhm
    if "r1" not in BT.PLACE["glue_b"][0]:   # glue_b r2: PFD feedback mux (divider / clk_fdbk pin, strapped at reset)
        MAP["glue_b"].update({"rst_n": "RST_N", "pfd_fb": "PFD_FB", "fdbk_in": "clk_fdbk_IN"})
        MAP["tspfd"]["V"] = "PFD_FB"
# E03 pin name -> top-level (PLL_C3) net name
P8_NET = {"ANT": "PA_DRAIN", "vss": "VSS", "vdd": "VDD", "clk": "CLK_8M", "reset_n": "RST_N", "v_ctrl": "V_CTRL_PAD",
          "Tx": "UART_RX"}
OWN_REF = {"reg": ("VCO_REG_L.spice", "VCO_REG_L"), "lf": ("PLL_LF_L.spice", "PLL_LF_L"),
           "chain": ("RF_CHAIN_PA.spice", "RF_CHAIN_PA"), "bias": ("PLL_BIAS.spice", "PLL_BIAS")}
if BT.LF10:
    OWN_REF["lf"] = ("PLL_LF_L10.spice", "PLL_LF_L10")
if BT.C2:
    OWN_REF["reg"] = ("VCO_REG_L_r270.spice", "VCO_REG_L")       # rotated regulator: MIM W / L as extracted
if BT.PINS8:
    OWN_REF.update({"dacr": ("dac/dac_cells.spice", "DACR"), "vtn": ("dac/dac_cells.spice", "VTN"),
                    "vcr": ("dac/dac_cells.spice", "VCR")})
if lm.LM5 and BT.PINS8:                                     # 5LM cells (absolute paths: os.path.join keeps them)
    OWN_REF.update({"reg": (f"{lm.OUT}/VCO_REG_L_r270.spice", "VCO_REG_L"), "lf": (f"{lm.OUT}/PLL_LF_L10.spice", "PLL_LF_L10"),
                    "chain": (f"{lm.OUT}/RF_CHAIN_PA.spice", "RF_CHAIN_PA"),
                    "dacr": (f"{lm.OUT}/dac/dac_cells.spice", "DACR"), "vtn": (f"{lm.OUT}/dac/dac_cells.spice", "VTN"),
                    "vcr": (f"{lm.OUT}/dac/dac_cells.spice", "VCR")})
# DECAP_100P (build_decap.py), added after routing by decap_fix5.py; DECAP=0: layout without it
DECAP_ON = lm.LM5 and BT.PINS8 and os.environ.get("DECAP_CELL", "1") != "0" and os.path.exists(f"{lm.OUT}/DECAP_100P.spice")
if DECAP_ON:
    OWN_REF["decap"] = (f"{lm.OUT}/DECAP_100P.spice", "DECAP_100P")
    MAP["decap"] = {"VDD": "VDD", "VSS": "VSS"}
# final chip only: blocks with a schematic netlist in the repository's build/spice/macros.  They were drawn outside these scripts, except the
# RF chain and VTN4, whose sizes calfix/eco_cal.py changes after build_chain_c.py and build_res4.py have written their netlists
SCH = os.path.normpath(os.path.join(HERE, "..", "spice", "macros"))
SCHEM = {"prescaler": "32_33_Complete_Prescaler", "divider": "ble_feedback_divider", "pump": "Charge_Pump_FE",
         "tx": "ble_tx_uart", "glue_a": "e03_glue_a", "glue_b": "e03_glue_b", "vco": "Differential_VCO_LC",
         "tspfd": "TS_PFD", "chain": "RF_CHAIN_PA", "vtn": "VTN4"} if lm.LM5 and BT.PINS8 else {}
STDLIB = "/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice"
TX0 = (-340.0, -95.0)
TOP_LABELS = [  # net, layer(l, d), x, y  -- one per net
    ("CORE_CLK", (53, 10), -8.0, 20.0), ("MC", (46, 10), 10.0, 24.26), ("FB_1M", (42, 10), 75.5, 32.10),
    ("VDD_VCO", (53, 10), 5.0, -1.75),
    ("VTUNE", (34, 10), -11.70, 14.18), ("RF_DRV1", (42, 10), -25.0, 5.5), ("REF_1M", (36, 10), 89.11, 32.10),
    ("PA_DRAIN", (46, 10), *PA_PIN),
    ("CFG[0]", (42, 10), 22.28, 39.94), ("CFG[3]", (42, 10), 22.28, 46.66), ("CFG[4]", (42, 10), 22.28, 38.82),
    ("CFG[5]", (42, 10), 73.56, 41.06), ("CFG[1]", (36, 10), 38.84, 68.82), ("CFG[2]", (36, 10), 37.72, 68.82),
    ("CLK_8M", (42, 10), TX0[0] + 0.28, TX0[1] + 283.64), ("UART_RX", (36, 10), TX0[0] + 20.44, TX0[1] + 299.72),
    ("CODE_VALID", (42, 10), TX0[0] + 269.72, TX0[1] + 226.52), ("AIR_BIT", (42, 10), TX0[0] + 269.72, TX0[1] + 167.16),
    ("SYM_STROBE", (42, 10), TX0[0] + 269.72, TX0[1] + 225.40),
] + [(f"FINE_CODE[{i}]", (36, 10), TX0[0] + x, TX0[1] + 0.28) for i, x in
     enumerate((251.16, 262.36, 226.52, 225.40, 227.64, 264.60, 263.48, 239.96))]


if BT.PFD_TS:
    TOP_LABELS = [((n, (53, 10), *BT.ts_pt("R")) if n == "REF_1M" else (n, ld, x, y)) for n, ld, x, y in TOP_LABELS]
TX_LBL = ("CLK_8M", "UART_RX", "CODE_VALID", "AIR_BIT", "SYM_STROBE")
if BT.C2:
    # c2 frame: divider / tx labels move with their block, MC is on the new hand route (pins_c2.json "hr");
    # CORE_CLK, VDD_VCO, VTUNE, RF_DRV1 stay (VCO frame), REF_1M via ts_pt, PA_DRAIN via chain_label
    _hr = json.load(open(os.path.join(DIRJ, BT.PINS_JSON)))["hr"] if os.path.exists(os.path.join(DIRJ, BT.PINS_JSON)) else {}

    def _c2(n, ld, x, y):
        if n == "MC":
            return (n, ld, *_hr["MC"])
        if n == "FB_1M" or n.startswith("CFG"):
            return (n, ld, *BT.mv("divider", x, y))
        if n in TX_LBL or n.startswith("FINE_CODE"):
            return (n, ld, *BT.mv("tx", x, y))
        return (n, ld, x, y)
    TOP_LABELS = [_c2(*t) for t in TOP_LABELS]
    if lm.LM5:                                              # route5: CORE_CLK / VDD_VCO / REF_1M on M5
        _p5 = {"CORE_CLK": ((81, 10), -8.1, 20.0), "REF_1M": ((81, 10), *BT.ts_pt("R"))}
        if "VDD_VCO" in _hr:
            _p5["VDD_VCO"] = ((81, 10), *_hr["VDD_VCO"])
        TOP_LABELS = [((n, *_p5[n]) if n in _p5 else (n, ld, x, y)) for n, ld, x, y in TOP_LABELS]
    # VSS pin (-> E03 "vss") on the PA ground landing (RF_CHAIN_PA local x 60, MetalTop) instead of the first VSS
    # landing (VCO).  With the PA ground split from the chain rail (build_chain_c CHAIN_FIX) the PA current then
    # leaves at the pin and no longer crosses the grid between the chain and the VCO / RF_DRV1-driver ground taps:
    # PA -> (S1 - driver) ground coupling 6.3 ohm with the pin at the VCO landing, 0.03 ohm here (rnet3.py).
    # VSS_PIN=vco restores the old position.
    if os.environ.get("VSS_PIN", "pa") == "pa" and os.path.exists(os.path.join(DIRJ, BT.PINS_JSON)):
        _vss = [(x, y) for n, b, x, y in json.load(open(os.path.join(DIRJ, BT.PINS_JSON)))["land"]
                if n == "VSS" and b == "chain"]
        TOP_LABELS.append(("VSS", TL, *_vss[-1]))
    # PINS8: boundary pins / pad ties (pins json "p8_labels", E03 names -> net names); VSS keeps the PA landing label
    if BT.PINS8 and os.path.exists(os.path.join(DIRJ, BT.PINS_JSON)):
        _LD = {"m2": (36, 10), "mt": (53, 10), "m5": (81, 10)}
        _have = {t[0] for t in TOP_LABELS}
        for _n, _l, _x, _y in json.load(open(os.path.join(DIRJ, BT.PINS_JSON))).get("p8_labels", []):
            _net = P8_NET.get(_n, _n)
            if _net not in _have:
                TOP_LABELS.append((_net, _LD[_l], _x, _y)); _have.add(_net)


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout


def subckt_ports(path, name):
    txt = re.sub(r"\n\+", " ", open(path).read())
    m = re.search(rf"^\.subckt\s+{re.escape(name)}\s+(.*)$", txt, re.M | re.I)
    return m.group(1).split()


def macro_refs():
    """schematic netlists (SCHEM); older variants: self-extract the A01 macros (flattened, own labels kept)"""
    refs = {}
    for key in ("prescaler", "divider", "pfd", "pump", "tx", "glue_a", "glue_b"):
        if key not in BT.PLACE:
            continue
        if key in SCHEM:
            refs[key] = (os.path.join(SCH, f"E03_{SCHEM[key]}.spice"), f"E03_{SCHEM[key]}")
            continue
        gds, cell = BT.PLACE[key][0], BT.PLACE[key][1]
        d = os.path.join(OUT, "ref_" + key)
        os.makedirs(d, exist_ok=True)
        ly = db.Layout(); ly.read(gds); c = ly.cell(cell)
        keep = []                                   # the macro's own (top-cell) labels only
        for li in ly.layer_indexes():
            for s_ in c.shapes(li).each():
                if s_.is_text():
                    keep.append((li, s_.text.dup()))
        c.flatten(True)
        for li in ly.layer_indexes():
            for s_ in list(c.shapes(li).each()):
                if s_.is_text():
                    c.shapes(li).erase(s_)
        for li, t in keep:
            c.shapes(li).insert(t)
        name = "M_" + key
        c.name = name
        for cc in list(ly.top_cells()):
            if cc.cell_index() != c.cell_index():
                ly.delete_cell_rec(cc.cell_index())
        ly.write(os.path.join(d, name + ".gds"))
        n = sh(f"bash {HERE}/ext.sh {d}/{name}.gds {name} {d}")
        print(f"ref {key}: {n.strip()} devices")
        refs[key] = (os.path.join(d, name + ".spice"), name)
    refs["vco"] = (VCO_REF, "Differential_VCO_LC")
    if BT.PFD_TS:
        refs["tspfd"] = ("/foss/designs/pll_compact/pfd/" + ("ref_pfd_l028.spice" if BT.C2 else "ref_pfd.spice"),
                         "TS_PFD")
    for k, (f, n) in OWN_REF.items():
        refs[k] = (os.path.join(HERE, f), n)
    for key in [k for k in refs if k in SCHEM]:
        refs[key] = (os.path.join(SCH, f"E03_{SCHEM[key]}.spice"), f"E03_{SCHEM[key]}")
    return refs


def reference(refs):
    lines = [f"* {TOPN} top-level LVS reference"] + ([f".include {STDLIB}"] if SCHEM else [])
    seen = set()
    for key, (f, n) in refs.items():
        if f not in seen:
            lines.append(f".include {f}")
            seen.add(f)
    nets = sorted({l[0] for l in TOP_LABELS} | {"VDD", "VSS", "VCTRL", "PRESCALED", "UPB", "DN", "CP_IBIAS",
                                                 "TAIL_BIAS", "RST_N"})
    if BT.PINS8:                                    # every grid-routed net gets a layout label -> port here too
        nets = sorted(set(nets) | {l[0] for l in json.load(open(os.path.join(DIRJ, BT.PINS_JSON)))["land"]})
    lines.append(f".subckt {TOPN} " + " ".join(nets))
    for key, (f, n) in refs.items():
        ports = subckt_ports(f, n)
        conn = [MAP[key].get(p, f"{key}_{re.sub(r'[^A-Za-z0-9_]', '_', p)}") for p in ports]
        lines.append(f"X{key} " + " ".join(conn) + f" {n}")
    lines.append(f".ends {TOPN}")
    return "\n".join(lines) + "\n", nets


def layout():
    ly = db.Layout(); ly.read(os.path.join(DIRJ, f"{TOPN}.gds"))
    top = ly.cell(TOPN)
    top.flatten(True)
    for li in ly.layer_indexes():
        if ly.get_info(li).datatype == 10:
            top.shapes(li).clear()
    land = json.load(open(os.path.join(DIRJ, BT.PINS_JSON)))["land"]
    done = set(l[0] for l in TOP_LABELS)
    labels = list(TOP_LABELS)
    for net, blk, x, y in land:
        if net not in done:
            labels.append((net, TL, x, y))
            done.add(net)
    for net, (l, d), x, y in labels:
        top.shapes(ly.layer(l, d)).insert(db.Text(net, db.Trans(round(x * 1000), round(y * 1000))))
    ly.cleanup()
    f = os.path.join(OUT, f"{TOPN}_flat.gds")
    ly.write(f)
    return f


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    refs = macro_refs()
    ref, nets = reference(refs)
    open(os.path.join(OUT, f"{TOPN}_ref.spice"), "w").write(ref)
    f = layout()
    n = sh(f"bash {HERE}/ext.sh {f} {TOPN} {OUT}")
    print(f"layout: {n.strip()} devices")
    setup = "/foss/pdks/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl"
    sh(f"cd {OUT} && netgen -batch lvs '{TOPN}.spice {TOPN}' '{TOPN}_ref.spice {TOPN}' {setup} lvs.report > netgen.log 2>&1")
    print(sh(f"grep -E 'Final result|Circuits match|do not match|Netlists match|Number of devices|Number of nets' {OUT}/lvs.report | tail -6"))
