#!/usr/bin/env python3
"""
Tapeout export for the Chipathon 2026 shuttle, team E03.

  layout/PLL_COMPACT.gds  ->  tapeout_e03/gds/E03.gds        top cell E03
                          ->  tapeout_e03/spice/E03_lvs.spice + spice/macros/E03_*.spice
                          ->  tapeout_e03/lvs_config.json

Naming:
  * top cell and GDS file: E03 (team code); lvs_config TOP_SOURCE / TOP_LAYOUT = E03.
  * every other cell gets the E03_ prefix (generic PDK cell names such as pfet, nfet$2, via_dev or TAP_SUB would
    otherwise collide with other projects' cells when the shuttle merges the GDS files); the standard cells
    (gf180mcu_fd_sc_*) keep their library names.
  * top-level pins use the info.yaml names and case: vdd, vss, reset_n, clk, Tx, ANT (PAD map below). Each pin
    label gets a small top-cell pad on the same layer, so it attaches in a hierarchical extraction too.
  * a PR_bndry (0/0) rectangle on the top-level bounding box.
The other top-level labels (internal nets, e.g. VCTRL, VTUNE, REF_1M, CFG[*]) are kept as in lvs_top.py.
Checks: python3 export_e03.py check  -> flat extraction of E03.gds vs the reference (netgen).
"""
import os
import re
import shutil
import subprocess
import sys
import json
import klayout.db as db

HERE = os.path.dirname(os.path.abspath(__file__))
TEAM = "E03"
STD = "gf180mcu_fd_sc_"
PAD = {"VDD": "vdd", "VSS": "vss", "RST_N": "reset_n", "CLK_8M": "clk", "UART_RX": "Tx", "PA_DRAIN": "ANT"}
sys.path.insert(0, HERE)
import lvs_top as LT  # noqa: E402  (TOP_LABELS, macro reference files)
BT = LT.BT
# source top: PLL_COMPACT by default; PFD_VARIANT=ts (+ LF_VARIANT=c10) exports PLL_TSPFD(_C1) into tapeout_e03_ts(c1)
SRC_TOP = BT.TOP
OUT = os.path.join(HERE, "..", "tapeout_e03" + ("_ts" if BT.PFD_TS else "") + ("c1" if BT.LF10 else ""))
if BT.C2:
    OUT = os.path.join(HERE, "..", "tapeout_e03_c2")
# PINS8 (8-pin final integration): E03 carries ONLY its pins (the 8 info.yaml pad nets + the pad-control ties);
# internal nets are unlabelled.  Pin names follow info.yaml (<name>, <name>_PU / _PD, clk_fdbk_OUT / _OE / ...).
if BT.PINS8:
    OUT = os.path.join(HERE, "..", "tapeout_e03_c3")
    PAD["V_CTRL_PAD"] = "v_ctrl"
LM5 = LT.lm.LM5 and BT.PINS8           # 5LM (Chipathon 2026 stack): PLL_C5 from layout/lm5 -> tapeout_e03_c5
if LM5:
    OUT = os.path.join(HERE, "..", "tapeout_e03_c5")
SRC_REF = os.path.join(LT.OUT, f"{SRC_TOP}_ref.spice")       # lvs_top.py output for this variant

L = HERE
# reference file, subckt name in it, GDS cell name in PLL_COMPACT.gds
REFS = [
    (f"{L}/lvs_top/ref_prescaler/M_prescaler.spice", "M_prescaler", "32_33_Complete_Prescaler"),
    (f"{L}/lvs_top/ref_divider/M_divider.spice", "M_divider", "ble_feedback_divider"),
    (f"{L}/lvs_top/ref_pfd/M_pfd.spice", "M_pfd", "Phase_Detector_FE"),
    (f"{L}/lvs_top/ref_pump/M_pump.spice", "M_pump", "Charge_Pump_FE"),
    (f"{L}/lvs_top/ref_tx/M_tx.spice", "M_tx", "ble_tx_uart"),
    (f"{L}/vco_lc/ref_lc.spice", "Differential_VCO_LC", "Differential_VCO_LC"),
    (f"{L}/RF_CHAIN_PA.spice", "RF_CHAIN_PA", "RF_CHAIN_PA"),
    (f"{L}/VCO_REG_L.spice", "VCO_REG_L", "VCO_REG_L"),
    (f"{L}/PLL_LF_L.spice", "PLL_LF_L", "PLL_LF_L"),
    (f"{L}/PLL_BIAS.spice", "PLL_BIAS", "PLL_BIAS"),
]


def cname(name):
    return name if name.startswith(STD) else f"{TEAM}_{name}"


def ts_pfd_ref():
    """TS_PFD reference in one file: the user's TSPC / gate cells (tspc_check refs) with their subckts renamed to the
    E03_ GDS cell names (magic's x2_* -> the GDS 2_* names), plus the TS_PFD subckt (renamed later by export_spice)"""
    P = "/foss/designs/pll_compact"
    rref = "ref_R_l028.spice" if BT.C2 else "ref_R_lbl.spice"        # c2: R_FlipFlop as drawn (L 0.28)
    parts = [f"{P}/tspc_check/ref_l028.spice", f"{P}/tspc_check/{rref}", f"{P}/tspc_check/ref_and2_x.spice",
             f"{P}/tspc_check/ref_and_x.spice", f"{P}/tspc_check/ref_or_x.spice", f"{P}/pfd/ref_pfd.spice"]
    txt = "\n".join(re.sub(r"^\.(include|lib)\b.*$", "", open(f).read(), flags=re.M | re.I) for f in parts)
    ren = [("x2_Input_And_Inv_Input", "2_Input_And_Inv_Input"), ("x2_Input_And", "2_Input_And"),
           ("x2_Input_Or", "2_Input_Or"), ("SR_FlipFlop", "SR_FlipFlop"), ("R_FlipFlop", "R_FlipFlop")]
    for old, gds in ren:
        txt = re.sub(rf"(?<![\w$]){re.escape(old)}(?![\w$])", cname(gds), txt)
    os.makedirs(LT.OUT, exist_ok=True)
    f = os.path.join(LT.OUT, "ts_pfd_all.spice")
    open(f, "w").write(txt)
    return f


if BT.PFD_TS:
    REFS = [r for r in REFS if r[2] != "Phase_Detector_FE"] + [(ts_pfd_ref(), "TS_PFD", "TS_PFD")]
if BT.LF10:
    REFS = [r for r in REFS if r[2] != "PLL_LF_L"] + [(f"{L}/PLL_LF_L10.spice", "PLL_LF_L10", "PLL_LF_L10")]
if BT.C2:
    REFS = [(f"{L}/VCO_REG_L_r270.spice", n, c) if c == "VCO_REG_L" else (f, n, c) for f, n, c in REFS]
if os.environ.get("VCO_CC") != "0":
    REFS = [(f"{L}/vco_cc/ref_cc.spice", n, c) if c == "Differential_VCO_LC" else (f, n, c) for f, n, c in REFS]
if BT.PINS8:
    REFS += [(f"{LT.OUT}/ref_glue_a/M_glue_a.spice", "M_glue_a", "e03_glue_a"),
             (f"{LT.OUT}/ref_glue_b/M_glue_b.spice", "M_glue_b", "e03_glue_b")]
    _dc = f"{L}/dac/dac_cells.spice"
    for _n in ("DACR", "VTN", "VCR"):
        _t = open(_dc).read()
        _m = __import__("re").search(rf"^\.subckt {_n} .*?^\.ends {_n}\s*$", _t, flags=__import__("re").M | __import__("re").S)
        os.makedirs(LT.OUT, exist_ok=True)
        open(f"{LT.OUT}/ref_{_n}.spice", "w").write(_m.group(0) + "\n")
        REFS.append((f"{LT.OUT}/ref_{_n}.spice", _n, _n))


if LM5:
    # 5LM references: the schematic netlists of LT.SCHEM (written by hand or by spice/digital.sh), the converted analog cells
    L5 = LT.lm.OUT
    _sub = {**{c: (f"{LT.SCH}/E03_{c}.spice", f"E03_{c}") for c in LT.SCHEM.values()},
            "VCO_REG_L": (f"{L5}/VCO_REG_L_r270.spice", "VCO_REG_L"),
            "PLL_LF_L10": (f"{L5}/PLL_LF_L10.spice", "PLL_LF_L10")}
    REFS = [(_sub[c][0], _sub[c][1], c) if c in _sub else (f, n, c) for f, n, c in REFS]
    _dc = f"{L5}/dac/dac_cells.spice"
    for _n in ("DACR", "VTN", "VCR"):
        _t = open(_dc).read()
        _m = re.search(rf"^\.subckt {_n} .*?^\.ends {_n}\s*$", _t, flags=re.M | re.S)
        open(f"{LT.OUT}/ref_{_n}.spice", "w").write(_m.group(0) + "\n")


if LT.DECAP_ON:
    REFS.append((f"{LT.lm.OUT}/DECAP_100P.spice", "DECAP_100P", "DECAP_100P"))


def pnet(net):
    return PAD.get(net, net)


def pin_labels():
    """PINS8: E03 pins only: the boundary labels (route_top P8_LABELS, E03 names) + Tx on the tx uart_rx pin"""
    pj = json.load(open(os.path.join(LT.DIRJ, BT.PINS_JSON)))
    out, seen = [], set()
    LD = {"m2": (36, 10), "mt": (53, 10), "m5": (81, 10)}
    for n, l, x, y in pj["p8_labels"]:
        if n not in seen:
            out.append((n, LD[l], x, y)); seen.add(n)
    for net, ld, x, y in LT.TOP_LABELS:
        if net == "UART_RX" and "Tx" not in seen:
            out.append(("Tx", ld, x, y))
    return out


def top_labels():
    """the lvs_top.py label set (named top-level nets), pad nets renamed"""
    if BT.PINS8:
        return pin_labels()
    land = json.load(open(os.path.join(L, BT.PINS_JSON)))["land"]
    labels, done = [], set()
    for net, ld, x, y in LT.TOP_LABELS:
        labels.append((pnet(net), ld, x, y)); done.add(net)
    for net, blk, x, y in land:
        if net not in done:
            labels.append((pnet(net), (53, 10), x, y)); done.add(net)
    return labels


def export_gds():
    ly = db.Layout(); ly.read(os.path.join(LT.DIRJ, f"{SRC_TOP}.gds"))
    top = ly.cell(SRC_TOP)
    bb = top.bbox()
    for li in ly.layer_indexes():                       # top-cell labels -> the lvs_top set
        sh = top.shapes(li)
        for s in [s for s in sh.each() if s.is_text()]:
            sh.erase(s)
    for net, (l, d), x, y in top_labels():
        top.shapes(ly.layer(l, d)).insert(db.Text(net, db.Trans(round(x * 1000), round(y * 1000))))
        if net in PAD.values() or BT.PINS8:             # attach: small pad of the label's metal in the top cell
            top.shapes(ly.layer(l, 0)).insert(db.Box(round(x * 1000) - 140, round(y * 1000) - 140,
                                                     round(x * 1000) + 140, round(y * 1000) + 140))
    frame = json.load(open(os.path.join(LT.DIRJ, BT.PINS_JSON))).get("frame") if LM5 else None
    if frame:
        # final chip: the block frame (705 x 1110 um, block type CV7) is the PR boundary; the origin moves to its
        # lower-left corner (route5 already drew the frame on 0/0: replace it, then shift everything)
        top.shapes(ly.layer(0, 0)).clear()
        fb = db.Box(*[round(v * 1000) for v in frame])
        top.shapes(ly.layer(0, 0)).insert(fb)
        top.transform(db.Trans(-fb.left, -fb.bottom))
        bb = top.bbox()
    else:
        top.shapes(ly.layer(0, 0)).insert(bb)          # PR_bndry
    for c in list(ly.each_cell()):
        c.name = TEAM if c.cell_index() == top.cell_index() else cname(c.name)
    os.makedirs(os.path.join(OUT, "gds"), exist_ok=True)
    f = os.path.join(OUT, "gds", f"{TEAM}.gds")
    ly.write(f)
    n = sum(1 for _ in ly.each_cell())
    print(f"wrote {f}: top {TEAM}, {n} cells, bbox {bb.left/1e3:.2f},{bb.bottom/1e3:.2f} .. {bb.right/1e3:.2f},{bb.top/1e3:.2f}")


def rename_subckt(txt, old, new):
    """every .ends gets the name of its own .subckt (until 2026-12-30 a bare .ends always got the new name)"""
    out, cur = [], None
    for l in txt.split("\n"):
        k = l.split()
        if k and k[0].lower() == ".subckt":
            cur = new if k[1].lower() == old.lower() else k[1]
            l = re.sub(rf"^(\.subckt\s+){re.escape(k[1])}(\s)", rf"\g<1>{cur}\2", l, flags=re.I)
        elif k and k[0].lower() == ".ends":
            l = f".ends {cur}"
        out.append(l)
    return "\n".join(out)


def export_spice():
    os.makedirs(os.path.join(OUT, "spice", "macros"), exist_ok=True)
    files, model = [], {}
    for path, old, cell in REFS:
        txt = open(path).read()
        assert re.search(rf"^\.subckt\s+{re.escape(old)}\s", txt, re.M | re.I), (path, old)
        assert not re.search(r"^\.(include|lib)\b", txt, re.M | re.I), path
        new = cname(cell)
        model[old] = new
        f = os.path.join(OUT, "spice", "macros", new + ".spice")
        head = "" if old == new else f"* {new}: LVS reference of GDS cell {new} (from {os.path.basename(path)}, subckt {old})\n"
        open(f, "w", newline="\n").write((head + rename_subckt(txt, old, new)).rstrip() + "\n")     # LT.SCHEM files: copied as they are
        files.append(f)
    top = open(SRC_REF).read()
    lines = [l for l in top.splitlines() if not l.lower().startswith(".include")]    # macros and cells: lvs_config.json
    out = []
    for l in lines:
        if l.startswith(f".subckt {SRC_TOP} ") or l.startswith("X") or l.startswith("+"):
            for a, b in PAD.items():
                l = re.sub(rf"(?<![\w\[\]]){re.escape(a)}(?![\w\[\]])", b, l)
            if l.startswith("X"):
                t = l.split()
                t[-1] = model.get(t[-1], t[-1])
                l = " ".join(t)
            l = l.replace(f".subckt {SRC_TOP} ", f".subckt {TEAM} ")
        if l.startswith(".ends"):
            l = f".ends {TEAM}"
        out.append(l)
    if BT.PINS8:
        pins = [n for n, _, _, _ in pin_labels()]
        for i, l in enumerate(out):
            if l.startswith(f".subckt {TEAM} "):
                out[i] = f".subckt {TEAM} " + " ".join(pins)
    out[0] = (f"* {TEAM} top-level LVS reference ({SRC_TOP} renamed for the tapeout; pads: "
              + ", ".join(f"{a}->{b}" for a, b in PAD.items()) + ").\n* Macro subckts: macros/*.spice, "
              "all listed in lvs_config.json LVS_SPICE_FILES.")
    ftop = os.path.join(OUT, "spice", f"{TEAM}_lvs.spice")
    open(ftop, "w").write("\n".join(out) + "\n")
    cfg = {
        "STD_CELL_LIBRARY": "gf180mcu_fd_sc_mcu7t5v0",
        "INCLUDE_CONFIGS": ["$LVS_ROOT/tech/$PDK/lvs_config.base.json"],
        "TOP_SOURCE": TEAM,
        "TOP_LAYOUT": "$TOP_SOURCE",
        "EXTRACT_FLATGLOB": [""], "EXTRACT_ABSTRACT": [""], "LVS_FLATTEN": [""], "LVS_NOFLATTEN": [""], "LVS_IGNORE": [""],
        "LVS_SPICE_FILES": [f"$UPRJ_ROOT/build/spice/macros/{os.path.basename(f)}" for f in sorted(files)]
                           + [f"$UPRJ_ROOT/build/spice/{TEAM}_lvs.spice"],
        "LVS_VERILOG_FILES": [""],
        "LAYOUT_FILE": "$UPRJ_ROOT/build/gds/$TOP_LAYOUT.gds",
    }
    open(os.path.join(OUT, "lvs_config.json"), "w", newline="\n").write(json.dumps(cfg, indent="\t") + "\n")
    print(f"wrote {len(files)} macro references, {ftop}, lvs_config.json")
    return files, ftop


def check(files, ftop):
    """flat extraction of E03.gds (top-cell labels only, as lvs_top.py does) vs the reference"""
    chk = os.path.join(OUT, "check")
    os.makedirs(chk, exist_ok=True)
    ly = db.Layout(); ly.read(os.path.join(OUT, "gds", f"{TEAM}.gds"))
    top = ly.cell(TEAM)
    keep = [(li, s.text.dup()) for li in ly.layer_indexes() for s in top.shapes(li).each() if s.is_text()]
    top.flatten(True)
    for li in ly.layer_indexes():
        sh = top.shapes(li)
        for s in [s for s in sh.each() if s.is_text()]:
            sh.erase(s)
    for li, t in keep:
        top.shapes(li).insert(t)
    ly.cleanup()
    flat = os.path.join(chk, f"{TEAM}_flat.gds")
    ly.write(flat)
    n = subprocess.run(f"bash {L}/ext.sh {flat} {TEAM} {chk}", shell=True, capture_output=True, text=True).stdout
    print("layout devices:", n.strip())
    deck = os.path.join(chk, "ref_all.spice")
    with open(deck, "w") as d:
        for f in ([LT.STDLIB] if LT.SCHEM else []) + files + [ftop]:
            d.write(open(f).read() + "\n")
    setup = "/foss/pdks/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl"
    subprocess.run(f"cd {chk} && netgen -batch lvs '{TEAM}.spice {TEAM}' '{deck} {TEAM}' {setup} lvs.report "
                   f"> netgen.log 2>&1", shell=True)
    print(subprocess.run(f"grep -E 'Final result|do not match|Number of devices|Number of nets|Cell pin lists' "
                         f"{chk}/lvs.report | tail -6", shell=True, capture_output=True, text=True).stdout)


if __name__ == "__main__":
    export_gds()
    files, ftop = export_spice()
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        check(files, ftop)
