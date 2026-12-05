#!/usr/bin/env python3
"""Pad-to-pad simulation, part 1 (user 2026-12-04: "make sure this circuit is simulated from pad to pad and ensure it
can actually output data"): the extracted path from the block's input pins to the DAC output, of the DAC-fix layout
(TRK_OUT, default layout/trk/out_res3/PLL_C5.gds):
    Tx / clk / reset_n pins -> top-level wires -> ble_tx_uart (UART receiver, packet buffer, modulator) -> FINE_CODE
    -> glue_a's drivers -> TRKDAC (VREF drivers + buffer) -> DACR3 (R-2R + RM) -> DAC_M -> VTN3 -> VTUNE
    + TRKSEN (the buffer's input filter on VDD_VCO)
Ports: UART_RX / CLK_8M / RST_N / VDD / VSS on the block's edge pins (Tx / clk / reset_n / vdd / vss, Metal2), VDD_VCO
where TRKSEN's sense link leaves the strap, and probes FINE_CODE[0..7] (glue_a's inputs), DAC_M and VTUNE (VTN3's
landings).  VDD / VSS metal of the removed macros is kept (pwrmetal.py), so every kept block reaches the pins.
Extraction: every device + parasitic capacitance (cthresh 0.5 fF), no resistance - as sim/chip5/ext_chip.sh does for
the pins-only chip netlist (an RC extraction of the 23k-device digital block is too slow to simulate for 300 us).
Part 2 is the RF partition (extract_trk.py rf, ANT / vdd / vss at the pins) driven by part 1's DAC_M.
    python3 extract_p2p.py          -> TRK_OUT/pex_p2p/P2P_PART_cpex.spice   (subckt P2P_PART)"""
import json
import os
import subprocess
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.dirname(HERE)
OUTD = os.environ.get("TRK_OUT", os.path.join(HERE, "out_res3"))
RES3 = os.environ.get("TRK_RES3", "1") == "1"
DNAME = os.environ.get("TRK_DNAME", "DACR3") if RES3 else "DACR2"   # TRK_DNAME / TRK_VNAME: DACR4 / VTN4 (build_res4.py)
VNAME = os.environ.get("TRK_VNAME", "VTN3")
sys.path.insert(0, L)
for _k, _v in {"FLOOR": "c2", "PFD_VARIANT": "ts", "LF_VARIANT": "c10", "PADFRAME": "ev2", "PEX_DECAP": "0",
               "PEX_PWR": "1", "PEX_CELL": "P2P_PART", "PEX_KEEP": "tx,glue_a,dacr,vtn,trk,trs"}.items():
    os.environ[_k] = _v
os.environ["PEX_GDS"] = os.path.join(OUTD, "PLL_C5.gds")
os.environ["PEX_OUT"] = os.path.join(OUTD, "pex_p2p")
os.chdir(L)
import build_top as BT  # noqa: E402
BT.PLACE["dacr"] = (os.path.join(OUTD, f"{DNAME}.gds"), DNAME) + tuple(BT.PLACE["dacr"][2:])
if RES3:
    BT.PLACE["vtn"] = (os.path.join(OUTD, f"{VNAME}.gds"), VNAME) + tuple(BT.PLACE["vtn"][2:])
BT.PLACE["trk"] = (os.path.join(OUTD, "TRKDAC.gds"), "TRKDAC", 0, False, -242.0, 110.5)
BT.PLACE["trs"] = (os.path.join(OUTD, "TRKSEN.gds"), "TRKSEN", 0, False, 39.6, 14.6)
import extract_rf as X  # noqa: E402
import route_top as RT  # noqa: E402
import klayout.db as db  # noqa: E402

pins = json.load(open(os.path.join(X.DIRJ, BT.PINS_JSON)))
edge = {n: (x, y) for n, l, x, y in pins["p8_labels"]}
land = pins["land"]
ga = RT.GL["glue_a"]
PORTS = ([(n, (36, 10), *edge[p]) for n, p in (("UART_RX", "Tx"), ("CLK_8M", "clk"), ("RST_N", "reset_n"),
                                                 ("VDD", "vdd"), ("VSS", "vss"))] +
         [("VDD_VCO", (81, 10), 35.0, 2.0)] +
         [(f"FINE_CODE[{i}]", (42, 10), ga[f"fine_code[{i}]"][1], ga[f"fine_code[{i}]"][2]) for i in range(8)] +
         [(n, (81, 10), x, y) for n, b, x, y in land if b == "vtn" and n in ("DAC_M", "VTUNE")])


def main():
    out = X.OUT
    os.makedirs(out, exist_ok=True)
    ly = db.Layout(); ly.read(X.GDS_IN)
    top = ly.cell(BT.TOP)
    keep_cells = {BT.PLACE[k][1] for k in X.KEEP}
    for inst in list(top.each_inst()):
        if inst.cell.name.split("$")[0] not in keep_cells:
            inst.delete()
    top.flatten(True)
    import pwrmetal
    kept = pwrmetal.power_metal(X.GDS_IN, BT.TOP, {"VDD": ("m2", *edge["vdd"]), "VSS": ("m2", *edge["vss"])})
    for _net, _lay in kept[2].items():
        for _ld, _reg in _lay.items():
            top.shapes(ly.layer(*_ld)).insert(_reg)
    for li in ly.layer_indexes():
        if ly.get_info(li).datatype == 10:
            top.shapes(li).clear()
    for name, (l, d), x, y in PORTS:
        top.shapes(ly.layer(l, d)).insert(db.Text(name, db.Trans(round(x * 1000), round(y * 1000))))
    top.name = "P2P_PART"
    ly.cleanup()
    gds = os.path.join(out, "P2P_PART.gds")
    ly.write(gds)
    open(os.path.join(out, "magicrc_e"), "w").write(
        f"crashbackups stop\ntech load {{{X.lm.TECH}}}\nscalegrid 1 10\ndrc off\n")
    open(os.path.join(out, "ext.tcl"), "w").write(f"""gds read {gds}
load P2P_PART
select top cell
extract all
ext2spice lvs
ext2spice cthresh 0.5
ext2spice -o P2P_PART_cpex.spice
quit -noprompt
""")
    subprocess.run(f"cd {out} && magic -dnull -noconsole -rcfile magicrc_e ext.tcl > magic.log 2>&1", shell=True)
    sp = open(os.path.join(out, "P2P_PART_cpex.spice")).read()
    hdr = [ln for ln in sp.replace("\n+", " ").splitlines() if ln.startswith(".subckt")][:1]
    print("subckt line:", hdr)
    print("devices X:", sum(1 for ln in sp.splitlines() if ln.startswith("X")),
          " C:", sum(1 for ln in sp.splitlines() if ln.startswith("C")))
    missing = [p[0] for p in PORTS if p[0] not in hdr[0].split()]
    print("ports missing from the subckt:", missing)


if __name__ == "__main__":
    print("keep", X.KEEP, "ports", [p[0] for p in PORTS], flush=True)
    main()
