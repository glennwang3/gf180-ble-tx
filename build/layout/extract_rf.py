#!/usr/bin/env python3
"""RC extraction of the PLL_COMPACT RF / supply partition: low-cap Schottky VCO, RF_CHAIN_PA, prescaler,
VCO_REG_L, PLL_BIAS and ALL top-level routing.  Writes pex_rf/RF_PART_rcpex.spice (subckt RF_PART)."""
import os
import subprocess
import klayout.db as db
import json
import build_top as BT
from route_top import chain_label

HERE = os.path.dirname(os.path.abspath(__file__))
import lm  # noqa: E402
# 5LM (lm.LM5 + PINS8, default): PLL_C5 from layout/lm5, labels on Metal5 (81/10), the 5LM Schottky-fix tech;
# MT-labelled ports below move to their route5 positions (CORE_CLK / VDD_VCO hand routes on M5).
L5 = lm.LM5 and BT.PINS8
DIRJ = lm.OUT if L5 else HERE
GDS_IN = os.environ.get("PEX_GDS") or os.path.join(DIRJ, BT.TOP + ".gds")      # PEX_GDS: another build of the same layout
OUT = os.path.join(DIRJ, os.environ.get("PEX_OUT", "pex_rf"))
KEEP = tuple(os.environ.get("PEX_KEEP", "vco,chain,prescaler,reg,bias" + (",vtn" if L5 else "")).split(","))
_land = json.load(open(os.path.join(DIRJ, BT.PINS_JSON)))["land"]
# VSS port: c2 = the PA ground landing (chain local x 60), where the E03 vss pin now is (lvs_top.py VSS_PIN);
# PEX_VSS=chain puts it on the first chain landing (x 10) as in pex_rf_c2 and older extractions
_vss_chain = [(x, y) for n, b, x, y in _land if n == "VSS" and b == "chain"]
VSS_CHAIN = _vss_chain[-1] if os.environ.get("PEX_VSS", "pa" if BT.C2 else "chain") == "pa" else _vss_chain[0]
CPI_BIAS = next((x, y) for n, b, x, y in _land if n == "CP_IBIAS" and b == "bias")      # MT escape landings
TB_BIAS = next((x, y) for n, b, x, y in _land if n == "TAIL_BIAS" and b == "bias")
PORTS = [  # name, (layer, dt), x, y
    ("VDD", (53, 10), 146.12, -75.07), ("VSS", (53, 10), *VSS_CHAIN), ("VCTRL", (46, 10), 150.9, -89.47),
    ("VDD_VCO", (53, 10), 5.0, -1.75), ("CORE_CLK", (53, 10), -8.0, 20.0), ("PRESCALED", (53, 10), 4.33, 30.58),
    ("MC", (46, 10), 10.0, 24.26), ("PA_DRAIN", (46, 10), *chain_label("PA_DRAIN")), ("D1", (34, 10), *chain_label("D1")),
    ("RF_DRV1", (42, 10), -25.0, 5.5), ("TAIL_BIAS", (53, 10), *TB_BIAS),
    ("CP_IBIAS", (53, 10), *CPI_BIAS), ("VTUNE", (34, 10), -11.70, 14.18),
    ("DOUBLER_K", (34, 10), -8.98, 3.975), ("MIM_TOP", (34, 10), -15.85, 4.25),
    ("O1P", (34, 10), -3.47, 6.31), ("O1N", (34, 10), -3.79, 4.84), ("O2N", (34, 10), 3.33, -5.31),
    ("O2P", (36, 10), 0.3, 6.85), ("O3N", (34, 10), 3.33, 4.69), ("O3P", (36, 10), -0.44, -5.85),
    ("O4N", (34, 10), -3.47, -3.69), ("O4P", (34, 10), -3.79, -5.16),
]

LOOP_PORTS = [("VDD", (53, 10), 146.12, -75.07), ("VSS", (53, 10), 108.2, 15.0), ("VCTRL", (46, 10), 150.9, -89.47),
              ("VDD_VCO", (53, 10), 5.0, -1.75), ("REF_1M", (36, 10), 89.11, 32.10), ("FB_1M", (42, 10), 75.5, 32.10),
              ("UPB", (53, 10), 80.80, 30.47), ("DN", (53, 10), 83.45, 29.52), ("CP_IBIAS", (53, 10), *CPI_BIAS),
              ("TAIL_BIAS", (53, 10), *TB_BIAS)]
if BT.PFD_TS:      # TS_PFD: REF_1M / UPB / DN ports on its pin landings (MetalTop)
    LOOP_PORTS = [((n, (53, 10), *BT.ts_pt({"REF_1M": "R", "UPB": "UPB", "DN": "DN"}[n]))
                   if n in ("REF_1M", "UPB", "DN") else (n, ld, x, y)) for n, ld, x, y in LOOP_PORTS]
if BT.C2:
    # c2 frame: regulator / bias / divider ports move with their block; VCTRL and MC sit on the new hand routes
    _hr = json.load(open(os.path.join(DIRJ, BT.PINS_JSON)))["hr"]

    def _c2(n, ld, x, y):
        if n in ("VCTRL", "MC"):
            return (n, ld, *_hr[n])
        if n == "VDD":
            return (n, ld, *BT.mv("reg", x, y))
        if n == "VSS" and (x, y) == (108.2, 15.0):
            return (n, ld, *BT.mv("bias", x, y))
        if n == "FB_1M":
            return (n, ld, *BT.mv("divider", x, y))
        return (n, ld, x, y)
    PORTS = [_c2(*p) for p in PORTS]
    LOOP_PORTS = [_c2(*p) for p in LOOP_PORTS]
if L5:
    # 5LM loop partition: + glue_a (the on-chip 1 MHz reference = clk / 8, reset by reset_n): ports CLK_8M / RST_N on
    # glue_a's clk / rst_n landings; REF_1M is then driven by the chip (its label stays as a probe port)
    if os.environ.get("PEX_LOOP"):
        LOOP_PORTS = LOOP_PORTS + [(n, (81, 10), *next((x, y) for nn, b, x, y in _land if nn == n and b == "glue_a"))
                                   for n in ("CLK_8M", "RST_N")]
    _p5 = {"CORE_CLK": (-8.1, 20.0), "VDD_VCO": tuple(_hr["VDD_VCO"])}
    PORTS = [(n, (81, 10) if ld == (53, 10) else ld, *(_p5.get(n, (x, y)))) for n, ld, x, y in PORTS]
    LOOP_PORTS = [(n, (81, 10) if ld == (53, 10) else ld, *(_p5.get(n, (x, y)))) for n, ld, x, y in LOOP_PORTS]
    PORTS.append(("DAC_M", (81, 10), *next((x, y) for n, b, x, y in _land if n == "DAC_M" and b == "vtn")))
# PEX_FDBK=1 (glue_b r2 in PEX_KEEP): the clk_fdbk pad's core-side pins (Metal2 at the frame edge) + the PFD feedback
# net as ports, so a testbench can model the bidirectional pad (Y = PAD & IE, PAD = A when OE) and probe PFD_FB
FDBK = L5 and os.environ.get("PEX_FDBK") == "1"
if FDBK:
    _p8 = {n: (x, y) for n, l, x, y in json.load(open(os.path.join(DIRJ, BT.PINS_JSON)))["p8_labels"]}
    LOOP_PORTS = LOOP_PORTS + [(n, (36, 10), *_p8[p]) for n, p in (("FDBK_IN", "clk_fdbk" if "clk_fdbk" in _p8 else "clk_fdbk_IN"), ("FDBK_OE", "clk_fdbk_OE"),
                                                                    ("FDBK_OUT", "clk_fdbk_OUT"))]
    LOOP_PORTS.append(("PFD_FB", (81, 10), *next((x, y) for n, b, x, y in _land if n == "PFD_FB" and b == "tspfd")))
if os.environ.get("PEX_LOOP"):
    PORTS = LOOP_PORTS
# PEX_TX=1 (data-transmission partition, PEX_KEEP=vco,chain,prescaler,reg,bias,vtn,dacr,glue_a): the RF partition plus
# the VTUNE DAC (glue_a's drivers + DACR); ports FINE_CODE[0..7] on glue_a's fine_code pins (Metal3) and CLK_8M / RST_N
# on glue_a's landings, so the modulator's register outputs can drive the DAC
if L5 and os.environ.get("PEX_TX") == "1":
    import route_top as _RT
    _ga = _RT.GL["glue_a"]
    PORTS = PORTS + [(f"FINE_CODE[{i}]", (42, 10), _ga[f"fine_code[{i}]"][1], _ga[f"fine_code[{i}]"][2]) for i in range(8)]
    PORTS = PORTS + [(n, (81, 10), *next((x, y) for nn, b, x, y in _land if nn == n and b == "glue_a"))
                     for n in ("CLK_8M", "RST_N")]
# PEX_DAC=1 (PEX_KEEP=glue_a,dacr,vtn): the VTUNE DAC alone - glue_a's drivers, the R-2R ladder DACR, VTN and the
# routing between them.  Supplies: one port per cell landing (VDD_* / VSS_*, the testbench ties them to ideal rails),
# FINE_CODE[0..7] / CLK_8M / RST_N on glue_a, DAC_M and VTUNE on VTN's landings
if L5 and os.environ.get("PEX_DAC") == "1":
    import route_top as _RT
    _ga = _RT.GL["glue_a"]
    _lm = [(n, b, x, y) for n, b, x, y in _land if b in ("glue_a", "dacr", "vtn")]
    PORTS = ([(f"FINE_CODE[{i}]", (42, 10), _ga[f"fine_code[{i}]"][1], _ga[f"fine_code[{i}]"][2]) for i in range(8)] +
             [(n, (81, 10), x, y) for n, b, x, y in _lm if b == "glue_a" and n in ("CLK_8M", "RST_N")] +
             [(n, (81, 10), x, y) for n, b, x, y in _lm if b == "glue_a" and n in ("VDD", "VSS")] +
             [(n, (81, 10), x, y) for n, b, x, y in _lm if b == "vtn" and n in ("DAC_M", "VTUNE")])

# PEX_PADS=1: the board side of the RF partition is attached at the block's edge pins instead of inside the block:
# VSS / VDD at the vss / vdd pins (so their Metal3+4+5 bars are in the current path) and PA_DRAIN at the ANT pin
# (so the drain via array and the Metal5 strap are).  Default: the old internal points.
if L5 and os.environ.get("PEX_PADS") == "1":
    _e = {n: (l, x, y) for n, l, x, y in json.load(open(os.path.join(DIRJ, BT.PINS_JSON)))["p8_labels"]}
    _ld = {"m2": (36, 10), "m5": (81, 10)}
    _edge = {"VSS": "vss", "VDD": "vdd", "PA_DRAIN": "ANT"}
    PORTS = [((n, _ld[_e[_edge[n]][0]], _e[_edge[n]][1], _e[_edge[n]][2]) if n in _edge else (n, ld, x, y))
             for n, ld, x, y in PORTS]
    print("PEX_PADS ports:", [p_ for p_ in PORTS if p_[0] in _edge], flush=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    ly = db.Layout(); ly.read(GDS_IN)
    top = ly.cell(BT.TOP)
    # + the chain's decoupling capacitor (PEX_DECAP=0 leaves it out: loop / DAC partitions, whose vdd is ideal)
    keep_cells = {BT.PLACE[k][1] for k in KEEP} | ({"DECAP_100P"} if os.environ.get("PEX_DECAP", "1") == "1" else set())
    for inst in list(top.each_inst()):
        if inst.cell.name.split("$")[0] not in keep_cells:
            inst.delete()
    top.flatten(True)
    if os.environ.get("PEX_PWR") == "1":         # + the VDD / VSS metal of the removed macros (pwrmetal.py)
        import pwrmetal
        _e = {n: (l, x, y) for n, l, x, y in json.load(open(os.path.join(DIRJ, BT.PINS_JSON)))["p8_labels"]}
        _keep = pwrmetal.power_metal(GDS_IN, BT.TOP, {"VDD": _e["vdd"], "VSS": _e["vss"]})
        for _net, _lay in _keep[2].items():
            for _ld, _reg in _lay.items():
                top.shapes(ly.layer(*_ld)).insert(_reg)
    for li in ly.layer_indexes():
        if ly.get_info(li).datatype == 10:
            top.shapes(li).clear()
    for name, (l, d), x, y in PORTS:
        top.shapes(ly.layer(l, d)).insert(db.Text(name, db.Trans(round(x * 1000), round(y * 1000))))
    top.name = os.environ.get("PEX_CELL", "RF_PART")
    CELL = top.name
    ly.cleanup()
    gds = os.path.join(OUT, CELL + ".gds")
    ly.write(gds)
    rc = os.path.join(OUT, "magicrc_e")
    open(rc, "w").write(f"crashbackups stop\ntech load {{{lm.TECH}}}\nscalegrid 1 10\ndrc off\n")
    tcl = f"""gds read {gds}
load {CELL}
select top cell
extract do resistance
extract all
ext2sim labels on
ext2sim
extresist tolerance 1
extresist all
ext2spice lvs
ext2spice cthresh 0.01
ext2spice extresist on
ext2spice -o {CELL}_rcpex.spice
quit -noprompt
"""
    open(os.path.join(OUT, "ext.tcl"), "w").write(tcl)
    subprocess.run(f"cd {OUT} && magic -dnull -noconsole -rcfile magicrc_e ext.tcl > magic.log 2>&1", shell=True)
    sp = open(os.path.join(OUT, CELL + "_rcpex.spice")).read()
    if os.environ.get("PEX_LOOP"):
        # sim/lock/*.py and sim/tx/tx_loop.py instantiate LOOP_PART by position: keep the port order fixed
        import re
        hdr = ".subckt LOOP_PART VDD_VCO VDD VSS UPB DN CP_IBIAS TAIL_BIAS REF_1M FB_1M VCTRL" +             (" CLK_8M RST_N" if L5 else "") +             (" FDBK_IN FDBK_OE FDBK_OUT PFD_FB" if FDBK else "")
        m = re.search(r"^\.subckt LOOP_PART [^\n]*(\n\+[^\n]*)*", sp, re.M)        # incl. continuation lines
        assert set(m.group(0).replace("\n+", " ").split()[2:]) == set(hdr.split()[2:]), m.group(0)
        sp = sp.replace(m.group(0), hdr, 1)
        open(os.path.join(OUT, CELL + "_rcpex.spice"), "w").write(sp)
    print("subckt line:", [l for l in sp.splitlines() if l.startswith(".subckt")][:1])
    print("devices X:", sum(1 for l in sp.splitlines() if l.startswith("X")), " R:", sum(1 for l in sp.splitlines() if l.startswith("R")),
          " C:", sum(1 for l in sp.splitlines() if l.startswith("C")))


if __name__ == "__main__":
    main()
