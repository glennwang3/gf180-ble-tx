#!/usr/bin/env python3
"""Transmit-time supply current of the blocks outside the RF partition, plus the pad cells (user 2026-12-04: "calculate
the total current draw while transmitting data, including the capacitance from driving the pads").
Transistor level (the netlists of build/spice/macros as of main 96789b8, no wiring parasitics) at a corner, each block on its own
3.3 V source so its current can be read alone:
    divider (ble_feedback_divider, clocked by PRESCALED_N at 37 MHz = 1 MHz x P 37, cfg 17), glue_b (prescaler-output
    inverter, ties, clk_fdbk buffer, PFD feedback mux), TS_PFD (REF 1 MHz from glue_a, FB from glue_b), charge pump
    (CP_IBIAS from PLL_BIAS, output held at the corner's VCTRL), glue_a (clk / 8 reference, pad ties; also in the
    pad-to-pad run), PLL_BIAS (also in the RF partition: measured, not added)
    pads, PDK gf180mcu_fd_io cells, DVDD = VDD = 3.3 V:  clk = in_s (8 MHz on PAD, 1 ns edges), reset_n = in_c (low until
    1 us), Tx = in_c (UART idle: high), clk_fdbk = bi_t in divider mode (A = the 1 MHz divider clock, OE 1, 4 mA, slow
    slew, Schmitt) driving CEXT pF on the pin (bond wire, package, board trace, probe / next input)
The RF partition (VCO, regulator, bias, prescaler, driver chain, PA, VTN) and the digital + DAC side come from their own
runs (sim/bars rfT_*, sim/signoff/p2p).
    python3 rest.py CORNER CEXT_pF          -> budget/<corner>_c<CEXT>/result.json"""
import json
import os
import re
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

corner, cext = sys.argv[1], float(sys.argv[2])
lib, temp = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt50": ("typical", 50), "ss50": ("ss", 50)}[corner]
vctrl = json.load(open(f"/foss/designs/pll_compact/sim/signoff/tune_{corner}.json"))["VCTRL"]
M = os.environ.get("MACROS", "/foss/designs/pll_compact/sim/power/budget/macros")
P = "/foss/pdks/gf180mcuD"
IO = f"{P}/libs.ref/gf180mcu_fd_io/spice/gf180mcu_fd_io.spice"
D = f"/foss/designs/pll_compact/sim/power/budget/{corner}_c{cext:g}"
os.makedirs(D, exist_ok=True)
open(f"{D}/.spiceinit", "w").write("set ngbehavior=hsa\n")
T, T0 = 7e-6, 3e-6                       # run, start of the averaging window (3 whole 1 MHz periods + 1 us)
TP = 1e-6 / 37                           # PRESCALED period: 37 prescaler cycles per 1 MHz feedback period
libs = "\n".join(f'.lib "{P}/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
                 (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim", "bjt_" + lib))
inc = "\n".join(f'.include "{M}/E03_{c}.spice"' for c in
                ("ble_feedback_divider", "e03_glue_a", "e03_glue_b", "TS_PFD", "Charge_Pump_FE", "PLL_BIAS"))
SUP = ["div", "gb", "ga", "pfd", "cp", "bias", "dvdd", "pvdd"]
deck = f"""rest of chip {corner}, CEXT {cext} pF
.include "{P}/libs.tech/ngspice/design.ngspice"
{libs}
{inc}
.include "{IO}"
.temp {temp}
.options method=gear reltol=5e-4 abstol=1e-12 vntol=1e-6 gmin=1e-13
{chr(10).join(f"V{s} s_{s} 0 PWL(0 0 0.2u 3.3)" for s in SUP)}
Vclk clkpad 0 PULSE(0 3.3 0.531u 1n 1n 61.5n 125n)
Vrst rstpad 0 PWL(0 0 1u 0 1.002u 3.3)
Vtx txpad 0 PWL(0 0 0.2u 3.3)
Vpre prescaled 0 PULSE(0 3.3 0.307u 0.3n 0.3n {TP / 2 - 0.3e-9:.6e} {TP:.6e})
Vvc vctrl 0 {vctrl:.4f}
Cext fbpad 0 {cext}p
* pads: in_s / in_c: DVDD DVSS PAD PD PU VDD VSS Y;  bi_t: A CS DVDD DVSS IE OE PAD PD PDRV0 PDRV1 PU SL VDD VSS Y
Xpclk s_dvdd 0 clkpad clk_pd clk_pu s_pvdd 0 clk gf180mcu_fd_io__in_s
Xprst s_dvdd 0 rstpad rst_pd rst_pu s_pvdd 0 rst_n gf180mcu_fd_io__in_c
Xptx  s_dvdd 0 txpad tx_pd tx_pu s_pvdd 0 tx gf180mcu_fd_io__in_c
Xpfb  fb_out fb_cs s_dvdd 0 fb_ie fb_oe fbpad fb_pd fb_pdrv0 fb_pdrv1 fb_pu fb_sl s_pvdd 0 fb_in gf180mcu_fd_io__bi_t
* loads of the pad outputs inside the chip (the clock tree of ble_tx_uart, the UART input, the reset fan-out)
Cclk clk 0 60f
Ctx tx 0 10f
Crst rst_n 0 60f
Xga s_ga 0 clk 0 0 0 0 0 0 0 0 ref_1m rst_n clk_pd clk_pu d0 d1 d2 d3 d4 d5 d6 d7 dt rst_pd rst_pu tx_pd tx_pu E03_e03_glue_a
Xgb s_gb 0 cfg0 cfg1 cfg2 cfg3 cfg4 cfg5 fb_1m fb_cs fb_ie fb_in fb_oe fb_out fb_pd fb_pdrv0 fb_pdrv1 fb_pu fb_sl prescaled prescaled_n pfd_fb rst_n E03_e03_glue_b
Xdiv s_div 0 cfg0 cfg3 cfg4 cfg5 fb_1m prescaled_n mc cfg1 cfg2 rst_n E03_ble_feedback_divider
Cmc mc 0 10f
Xpfd ref_1m pfd_fb up upb dn s_pfd 0 E03_TS_PFD
Xcp s_cp 0 upb dn cp_ibias vctrl cp_pbias E03_Charge_Pump_FE
Xbias s_bias 0 cp_ibias tail_bias E03_PLL_BIAS
.control
set noaskquit
set filetype=binary
save {" ".join(f"i(v{s})" for s in SUP)} v(fbpad) v(fb_oe) v(fb_1m) v(ref_1m) v(clk) v(rst_n) v(up) v(dn) i(vvc)
tran 0.1n {T * 1e9:.0f}n 0 0.2n
write rest.raw
quit
.endc
.end
"""
open(f"{D}/rest.sp", "w").write(deck)
if not os.path.exists(f"{D}/rest.raw"):
    subprocess.run("ngspice -b rest.sp > log.txt 2>&1", shell=True, cwd=D)
w = read_raw(f"{D}/rest.raw")
t = w["time"]


def avg(x):
    ig = np.concatenate([[0], np.cumsum(0.5 * (x[1:] + x[:-1]) * np.diff(t))])
    return (ig[-1] - np.interp(T0, t, ig)) / (t[-1] - T0)


res = {"corner": corner, "CEXT_pF": cext, "VCTRL": vctrl, "window_us": [T0 * 1e6, t[-1] * 1e6]}
for s in SUP:
    res[f"I_{s}_uA"] = -avg(w[f"i(v{s})"]) * 1e6
sel = t > T0
fb = w["v(fbpad)"][sel]
res["clk_fdbk_OE_V"] = float(w["v(fb_oe)"][-1])
res["clk_fdbk_pad_swing_V"] = [float(fb.min()), float(fb.max())]
edges = np.nonzero(np.diff((w["v(fbpad)"] > 1.65).astype(int)) > 0)[0]
res["clk_fdbk_pad_rises_in_window"] = int(np.sum(t[edges] > T0))
r1 = np.nonzero(np.diff((w["v(ref_1m)"] > 1.65).astype(int)) > 0)[0]
res["ref_1m_rises_in_window"] = int(np.sum(t[r1] > T0))
res["pads_uA"] = res["I_dvdd_uA"] + res["I_pvdd_uA"]
res["loop_side_uA"] = res["I_div_uA"] + res["I_gb_uA"] + res["I_pfd_uA"] + res["I_cp_uA"]
json.dump(res, open(f"{D}/result.json", "w"), indent=1)
print(json.dumps(res, indent=1))
