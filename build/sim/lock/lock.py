#!/usr/bin/env python3
"""Closed-loop PLL lock after PEX, SS/125 C.
Post-PEX (RC) from the integrated layout: PFD + charge pump + PLL_BIAS + VCO_REG_L + PLL_LF_L + all top routing
(layout/pex_loop/LOOP_PART_rcpex.spice).  Behavioral: the v3 VCO and the /N divider (phase integrator).
VCO model, anchored on the integrated post-layout SS/125 run (README: 2.3981 GHz RF at VDD_VCO 3.1258 V) with the
v3 supply-pushing slope (0.352 GHz/V at the ring, 0.704 GHz/V at RF); 1.58 kOhm supply load (~2 mA).
python3 lock.py CASE T_us [VCTRL0] [N0] [N1 T_HOP_us]   (env PFD_SWAP=1: PFD inputs swapped)     f_RF = 2 N x 1 MHz (N 1201 = ch 0 = 2.402 GHz)
env overrides (defaults = the SS/125 v3 setup above): CORNER=tt27|ss125|ff-40, VCO=F0_ring_Hz,V0,KV_ring_Hz_per_V,
RVCO=ohm.  Low-cap VCO at TT (extracted RF partition, sim/tx/w_tt_*, VTUNE 1.2 V):
CORNER=tt27 VCO=1.199765e9,2.3276,0.664e9 RVCO=2700"""
import os
import re
import subprocess
import sys

case, T = sys.argv[1], float(sys.argv[2])
if case.startswith("lock3_"):                # 2026-12-01: VCTRL preset and a divider that runs during reset
    sys.exit(f"{case}: not run, replaced by the cold-start runs (cold3_*, cold.sh)")
v0 = sys.argv[3] if len(sys.argv) > 3 else "1.30"
N0 = int(sys.argv[4]) if len(sys.argv) > 4 else 1201
N1 = int(sys.argv[5]) if len(sys.argv) > 5 else N0
THOP = float(sys.argv[6]) if len(sys.argv) > 6 else 1e9
SWAP = os.environ.get("PFD_SWAP") == "1"     # reference -> PFD F_VCO pin, feedback -> F_REF pin
PFD_IN = "FB REF" if SWAP else "REF FB"
F0, V0, KV = (float(x) for x in os.environ.get("VCO", "1.19905e9,3.1258,0.352e9").split(","))  # ring Hz @ V0, ring Hz/V
RVCO = os.environ.get("RVCO", "1580")
LIB, TEMP = {"ss125": ("ss", 125), "tt27": ("typical", 27), "ff-40": ("ff", -40), "tt125": ("typical", 125),
             "ss85": ("ss", 85), "ss50": ("ss", 50), "tt50": ("typical", 50)}[os.environ.get("CORNER", "ss125")]
# VCOTAB=file (VCTRL_V f_RF_GHz per line, from the transistor-level RF partition sweep at the same corner): the
# behavioral VCO follows that table as a function of VCTRL (regulator + real VCO load included in the table) instead of
# F0 + KV * (VDD_VCO - V0); RVCO still loads the extracted regulator
# NOTE (2026-11-30): a VCTRL table from a 1.4 V/us sweep carries the regulator's lag (VDD_VCO ~0.1 V low at the same
# VCTRL); the f(VDD_VCO) relation from the same sweep matches static runs.  Prefer VCOVDD.
# VCOVDD=file (VDD_VCO_V f_RF_GHz per line, transistor-level RF partition at the same corner): the behavioral VCO
# follows that table as a function of VDD_VCO, which the extracted regulator in the loop partition produces
VCOTAB = os.environ.get("VCOTAB")
VCOVDD = os.environ.get("VCOVDD")
if VCOTAB or VCOVDD:
    import numpy as _np
    _t = _np.loadtxt(VCOTAB or VCOVDD, ndmin=2)
    VCOEXPR = (f"pwl(v({'vctrl' if VCOTAB else 'vdd_vco'}), "
               + ", ".join(f"{a:.4f}, {b * 0.5e9:.6e}" for a, b in _t) + ")")
else:
    VCOEXPR = None
L = "/foss/designs/pll_compact/layout"
# C2 (LF_RZ) node of the extracted loop: the DC operating point does not set it (the cap_nmos model leaves it near
# 0.47 V, an .ic on the internal node is ignored, and Rz*C2 ~ 63 us >> the 10 us precharge).  So each run gets a
# private copy of LOOP_PART with a precharge source on the C2 net, active for the same 10 us (env C2IC=0: off).
LOOP = os.environ.get("LOOPNET", f"{L}/pex_loop/LOOP_PART_rcpex.spice")   # LOOPNET: e.g. pex_loop_ts (TS_PFD)
C2NODE = next(l.split()[1] for l in open(LOOP) if "cap_nmos" in l and "c_width=20.4u" in l)
assert not re.match(r"(VDD|VSS|VCTRL)\b", C2NODE), ("not the loop filter's C2 node", C2NODE)   # e.g. the decap's gate
COLD = os.environ.get("COLD") == "1"
UIC = COLD or os.environ.get("UIC") == "1"   # skip the DC op (all nodes 0 V); the 10 us precharge then sets VCTRL / C2          # cold start: VDD ramps 0 -> 3.3 V in 10 us, no precharge at all
C2PRE = os.environ.get("C2IC", "1") == "1" and not COLD
# REFCHIP=1 (5LM pins-only runs, layout/lm5/pex_loop5: LOOP_PART + glue_a): no ideal 1 MHz source - the chip's clk / 8
# counter (glue_a) makes REF_1M from the 8 MHz clk pin; reset_n (RST_N) is released TRST us after t = 0
REFCHIP = os.environ.get("REFCHIP") == "1"
# RSTDIV=1 (needs REFCHIP=1): the divider is held in reset by reset_n like the real one (ble_feedback_divider.v: FB low,
# two synchronizer edges, reload, then FB rises after P - 1 - half more): the first FB edge is prescaler edge 22 after the
# release for N = 1201, i.e. 22 x 32 = 704 CORE_CLK periods.  FBTAB=file (VDD_VCO_V factor per line): PRESCALED rate divided by
# the ideal CORE_CLK / 33, from the transistor-level prescaler at the same corner (1 = divides correctly, 0 = no output)
RSTDIV = os.environ.get("RSTDIV") == "1"
assert REFCHIP or not RSTDIV, "RSTDIV needs REFCHIP"
FBTAB = os.environ.get("FBTAB")
if FBTAB:
    import numpy as _np2
    FBX = "*pwl(v(vdd_vco), " + ", ".join(f"{a:.4f}, {b:.4f}" for a, b in _np2.loadtxt(FBTAB, ndmin=2)) + ")"
else:
    FBX = ""
TRST = float(os.environ.get("TRST", "12" if COLD else "2"))
if REFCHIP:
    REF_SRC = ("Vclk CLKP 0 PULSE(0 3.3 31n 1n 1n 61.5n 125n)" + chr(10) +
               f"Vrstn RSTP 0 PWL(0 0 {TRST}u 0 {TRST + 0.002}u 3.3)")
    LOOP_EXTRA = " CLKP RSTP"
else:
    REF_SRC = f"Vref REF 0 PULSE(0 3.3 0 {os.environ.get('REFTR', '1n')} {os.environ.get('REFTR', '1n')} 499n 1u)"
    LOOP_EXTRA = ""
# FDBK=1 (loop partition with glue_b r2, PEX_FDBK ports): model of the clk_fdbk pad (gf180mcu_fd_io__bi_t, PDK verilog:
# PAD = A when OE, else the board's pin; Y = PAD & IE, IE tied 1).  The board's pin: FDHOLD (us, 0 = never) = held at
# 3.3 V until then; FDCLK (us) = 1 MHz clock from then on (rising edges at FDCLK + k us); neither = 0 V (open: pull-down)
FDBK = os.environ.get("FDBK") == "1"
if FDBK:
    LOOP_EXTRA += " FDIN FDOE FDOUT PFDFB"
    _h, _c = float(os.environ.get("FDHOLD", "0")), os.environ.get("FDCLK")
    REF_SRC = REF_SRC + chr(10) + chr(10).join([
        "* clk_fdbk pad model: IE = not OE (glue_b r3), so Y = pin while OE is 0 and 0 while the pad drives (smooth select), 500 ohm / 20 fF out",
        f"VPH FDH 0 {'PWL(0 3.3 ' + str(_h) + 'u 3.3 ' + str(_h + 0.001) + 'u 0)' if _h > 0 else '0'}",
        f"VPC FDC 0 {'PULSE(0 3.3 ' + _c + 'u 1n 1n 499n 1u)' if _c else '0'}",
        "BPIN FDPIN 0 V = max(v(fdh), v(fdc))",
        "BPADY FDY 0 V = 0.5*(1-tanh(20*(v(fdoe)-1.65)))*v(fdpin)",
        "RPADY FDY FDIN 500", "CPADY FDIN 0 20f", "CPADA FDOUT 0 10f", "CPADE FDOE 0 10f"])
FDSAVE = " v(fdin) v(fdoe) v(fdout) v(pfdfb) v(fdpin) v(upb) v(dn) v(rstp)" if FDBK else ""
libs = "\n".join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}'
                 for x in (LIB, "res_" + LIB, "mimcap_" + LIB, "moscap_" + LIB, "cap_mim", "diode_" + LIB))
deck = f"""PLL lock {case}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "{'loop.spice' if C2PRE else LOOP}"
.temp {TEMP}
.options {"klu " if os.environ.get("KLU") == "1" else ""}method=gear reltol={os.environ.get("RELTOL", "1e-3")} abstol=1e-12 vntol=1e-6 itl4=100{" rshunt=" + os.environ.get("RSHUNT", "1e12") if UIC else ""}
{"Vdd VDD 0 PWL(0 0 10u 3.3)" if COLD else "Vdd VDD 0 3.3"}
{REF_SRC}
XL VDD_VCO VDD 0 UPB DN IB TB {PFD_IN} VCTRL{LOOP_EXTRA} LOOP_PART
{("CC1X VCTRL 0 " + os.environ["C1X"] + "  $ extra C1 (ripple cap), ideal") if os.environ.get("C1X") else "* C1 as laid out"}
* VCO buffer tail gate on TAIL_BIAS
XTAIL TD TB 0 0 nfet_03v3 w=1u l=0.28u
VTD TD 0 1.0
* behavioral v3 VCO (supply load + tuning curve) and /N divider (N steps from N0 to N1 at T_HOP)
RVCO VDD_VCO 0 {RVCO}
CVCO VDD_VCO 0 2p
BN NN 0 V = (time < {THOP}u) ? {N0} : {N1}
BF FF 0 V = max({VCOEXPR if VCOEXPR else f"{F0} + {KV}*(v(vdd_vco)-{V0})"}, 0)/v(nn)
BPH 0 PH I = {"(v(rstp) > 1.65) ? " if RSTDIV else ""}v(ff){FBX}{" : 0" if RSTDIV else ""}
CPH PH 0 1
BFB FB 0 V = {"(v(ph) < 0.3) ? 0 : " if RSTDIV else ""}1.65 + 1.65*tanh({os.environ.get("FBSHARP", "30")}*sin(6.283185307*(v(ph) - {704 / N0 if RSTDIV else 1.0 / 6.283185307:.6f})))
* precharge VCTRL (and C2 through Rz) to VCTRL0, released at 10 us
{"* cold start: no VCTRL precharge" if COLD else f"BPRE VCTRL 0 I = (time < 10u) ? (v(vctrl)-{v0})/1k : 0"}
.ic v(ph)=0
.control
set noaskquit
set num_threads={os.environ.get("NTHREADS", "1")}
save v(vctrl) v(vdd_vco) v(ff) v(nn) v(ib) v(xl.{C2NODE}) v(ref) v(fb){FDSAVE}
tran {os.environ.get("TSTEP", "2n")} {T}u 0 {os.environ.get("TMAX", "4n")}{" uic" if UIC else ""}
let frf = 2*v(nn)*v(ff)
let ftgt = 2e6*v(nn)
wrdata out.txt v(vctrl) v(vdd_vco) frf ftgt v(ib) v(xl.{C2NODE})
wrdata ref.txt v(ref) v(fb){(chr(10) + "wrdata pad.txt" + FDSAVE) if FDBK else ""}
quit
.endc
.end
"""
os.makedirs(case, exist_ok=True)
if C2PRE:
    net = open(LOOP).read().splitlines()
    i = max(k for k, l in enumerate(net) if l.startswith(".ends"))
    net.insert(i, f"BPREC2 {C2NODE} 0 I = (time < 10u) ? (v({C2NODE})-{v0})/10k : 0")   # global ground, 10k: stays smooth when the local VSS bounces
    open(f"{case}/loop.spice", "w").write(chr(10).join(net) + chr(10))
open(f"{case}/t.sp", "w").write(deck)
open(f"{case}/.spiceinit", "w").write("set ngbehavior=hsa\n")
subprocess.run("ngspice -b t.sp > log.txt 2>&1", shell=True, cwd=case)
print(case, "done")
