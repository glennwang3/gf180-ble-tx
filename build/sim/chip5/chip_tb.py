#!/usr/bin/env python3
"""Pins-only full-chip transient of E03 (PLL_C5, 5LM; ext_chip.sh: every device, parasitic C, no R).

Only the eight info.yaml pins are driven or loaded - no internal net is forced:
  vdd      3.3 V supply, ramped 0 -> VDD in TRAMP (default 1 us)        vss  0 V
  clk      8 MHz (the input_schmitt pad's Y), 1 ns edges               reset_n  low until TRST, then high
  Tx       UART idle (high)                                             v_ctrl   10 Mohm || 2 pF probe
  ANT      board PA network: pad 1.5 pF, bond 1.2 nH, tank 1.7 nH || 0.1 pF to VPA 1.5 V, 100 ohm load (as rframp.py)
  clk_fdbk clk_fdbk_OUT drives the bidirectional pad's A input: 2 pF
Every bias (TAIL_BIAS, CP_IBIAS, VDD_VCO, VTUNE / DAC), the 1 MHz reference (clk / 8), the divider ratio (cfg = 17) and
the pad controls come from the chip itself.
    python3 chip_tb.py TAG CORNER TSTOP_us [VDD]
Per 0.5 us window: REF_1M / FB_1M / CORE_CLK / PRESCALED frequencies, VDD_VCO, VCTRL, TAIL_BIAS, CP_IBIAS, VTUNE,
DAC_M, V_CTRL_PAD, I(vdd), I(VPA), P_out.
"""
import os
import re
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

NET = os.environ.get("CHIPNET", "/foss/designs/pll_compact/sim/chip5/chip_cpex.spice")
CORN = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "ss125": ("ss", 125), "ss85": ("ss", 85), "ff125": ("ff", 125),
        "tt125": ("typical", 125), "ss-40": ("ss", -40), "tt-40": ("typical", -40), "ss27": ("ss", 27),
        "ss50": ("ss", 50), "tt50": ("typical", 50)}
tag, corner, tstop = sys.argv[1], sys.argv[2], float(sys.argv[3])
vdd = float(sys.argv[4]) if len(sys.argv) > 4 else 3.3
lib, temp = CORN[corner]
TRAMP = float(os.environ.get("TRAMP", "1.0"))       # us
TRST = float(os.environ.get("TRST", "2.0"))         # us
TMAX = os.environ.get("TMAX", "25p")
ports = re.search(r"^\.subckt PLL_C5 (.*?)\n(?!\+)", re.sub(r"\n\+", " ", open(NET).read()), re.M | re.S).group(1).split()
PIN = {"VDD": "vdd", "VSS": "0", "CLK_8M": "clk", "RST_N": "rst", "UART_RX": "tx", "PA_DRAIN": "ant",
       "V_CTRL_PAD": "vctl_pad", "clk_fdbk_OUT": "fdbk"}
# glue_b r2: clk_fdbk_IN is the pad's Y (it feeds the PFD feedback mux / strap latch) -> pad model below; the board's
# clk_fdbk pin level FDPIN (V, default 0 = open, the pad's weak pull-down)
FDIN = "clk_fdbk" if "clk_fdbk" in ports else "clk_fdbk_IN"          # pad Y of the clk_fdbk pad (renamed 2026-11-30)
FDMUX = FDIN in ports and "PFD_FB" in ports
if FDMUX:
    PIN[FDIN] = "fdin"
FDPIN = float(os.environ.get("FDPIN", "0"))
RSTOP = float(os.environ.get("RSTOP", vdd))          # MODE=op: reset_n level (0: in reset, the strap latch transparent)
missing = [p for p in PIN if p not in ports]
assert not missing, ("pins not in the extracted subckt", missing)
conn = [PIN.get(p, p.lower().replace("[", "_").replace("]", "")) for p in ports]
libs = "\n".join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
                 (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
probe = ["vdd_vco", "vctrl", "tail_bias", "cp_ibias", "vtune", "dac_m", "ref_1m", "fb_1m", "core_clk", "prescaled",
         "prescaled_n", "rst", "clk", "upb", "dn", "ant", "out", "vctl_pad", "fdbk", "mc"]
probe = [p for p in probe if p in conn or p in ("rst", "clk", "ant", "out", "vctl_pad", "fdbk")]
sv = " ".join(f"v({p})" for p in probe) + " i(vmain) i(vpa)"
# DIAG=us (2026-12-07): save every node and branch current, but store points only from DIAG us on (tran tstart), to see
# which node fails when a run stops with "timestep too small"; the solver's time steps are the same as without DIAG
TSTART = os.environ.get("DIAG", "0")
if os.environ.get("DIAG"):
    sv = "all"
# MODE=op: pins-only DC operating point (vdd static, clk low, reset_n high, Tx high) -> every node voltage + I(vdd)
OP = os.environ.get("MODE") == "op"
NL = chr(10)
CTRL = (NL.join(["save all", "op", "print all > op.txt", "print i(vmain) i(vpa) >> op.txt"]) if OP else
        NL.join([f"save {sv}", f"tran 50p {tstop}u {TSTART}u {TMAX} uic", f"write wave.raw {sv}"]))
# SEG=us (2026-12-06): write wave.raw every SEG us of simulated time (stop / delete / resume), so a long run can be read
# before it ends; the waveform is the same as one tran
SEG = float(os.environ.get("SEG", "0"))
if SEG and not OP:
    _k = [SEG * (i + 1) for i in range(int(tstop / SEG)) if SEG * (i + 1) < tstop - 1e-9]
    _c = [f"save {sv}"] + ([f"stop when time > {_k[0]}u"] if _k else []) + [f"tran 50p {tstop}u {TSTART}u {TMAX} uic",
                                                                          f"write wave.raw {sv}"]
    for _t in _k[1:] + [None]:
        _c += ["delete all"] + ([f"stop when time > {_t}u"] if _t else []) + ["resume", f"write wave.raw {sv}"]
    CTRL = NL.join(_c)
SRC = (NL.join([f"Vmain vdd 0 {vdd}", "Vclk clk 0 0", f"Vrst rst 0 {RSTOP}", f"Vtx tx 0 {vdd}"]) if OP else
       NL.join([f"Vmain vdd 0 PWL(0 0 {TRAMP}u {vdd})", f"Vclk clk 0 PULSE(0 {vdd} 31n 1n 1n 61.5n 125n)",
                f"Vrst rst 0 PWL(0 0 {TRST}u 0 {TRST + 0.002}u {vdd})", f"Vtx tx 0 PWL(0 0 {TRAMP}u {vdd})"]))
# CLKTRK=1 (2026-12-07): the 8 MHz clock's high level follows vdd during the ramp (a board oscillator on the same supply);
# without it the CLK pin sits at 3.3 V above the ramping vdd in every high phase (pinsR_tt27: 0.25 V above at its 924 ns stop)
if os.environ.get("CLKTRK") == "1" and not OP:
    SRC = SRC.replace(f"Vclk clk 0 PULSE(0 {vdd} 31n 1n 1n 61.5n 125n)",
                      "Vclkp clkp 0 PULSE(0 1 31n 1n 1n 61.5n 125n)" + NL + "Bclk clk 0 V = v(clkp) * v(vdd)")
    assert "Bclk" in SRC
# LINCAP=2 (2026-12-07): every cap_nmos_03v3 with the PDK's C(V) as a fixed capacitor in series with a voltage source
# (sim/lock/moscap_series.py, as in bars3.py); the PDK's own C= form stopped pinsR_tt27 at 924 ns ("timestep too small",
# the 22 x 22 um MOS capacitor on TRK_INF)
INC = NET
if os.environ.get("LINCAP") == "2":
    sys.path.insert(0, "/foss/designs/pll_compact/sim/lock")
    from moscap_series import NAME as MOSNAME, SUBCKT as MOSSUB  # noqa: E402
    os.makedirs(tag, exist_ok=True)
    _s = open(NET).read()
    print(f"LINCAP=2: {_s.count(' cap_nmos_03v3 ')} MOS capacitors with the PDK's C(V) (moscap_series.py)", flush=True)
    INC = os.path.abspath(f"{tag}/chip_mos.spice")
    open(INC, "w", newline=NL).write(MOSSUB.replace("\n", NL) + _s.replace(" cap_nmos_03v3 ", f" {MOSNAME} "))
deck = f"""E03 pins-only full chip {tag}: {corner} VDD {vdd} ramp {TRAMP} us, reset_n at {TRST} us
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "{INC}"
.temp {temp}
.options {"klu " if os.environ.get("KLU") == "1" else ""}{os.environ.get("OPTS", "method=gear reltol=1e-3 abstol=1e-11 vntol=1e-5 itl4=100 rshunt=1e15")}
{SRC}
Rprobe vctl_pad 0 10Meg
Cprobe vctl_pad 0 2p
Cfdbk fdbk 0 2p
{"* clk_fdbk pad (bi_t): PAD = OE ? A : board pin; Y = PAD while IE is 1, else 0" + NL + f"VFDP fdpin 0 {FDPIN}" + NL +
 "BPADY fdy 0 V = 0.5*(1+tanh(20*(v(clk_fdbk_ie)-1.65)))*(0.5*(1+tanh(20*(v(clk_fdbk_oe)-1.65)))*v(fdbk) + "
 "0.5*(1-tanh(20*(v(clk_fdbk_oe)-1.65)))*v(fdpin))" + NL +
 "RPADY fdy fdin 500" + NL + "CPADY fdin 0 20f" if FDMUX else "* clk_fdbk_IN unconnected (glue_b r1)"}
CPAD ant 0 1.5p
LBW ant bw 1.2n
RBW bw board 0.2
LT board vpa_l 1.70n
CT board 0 0.1p
Vpa vpa_l 0 1.5
CDC board out 10n
RL out 0 100
Xchip {' '.join(conn)} PLL_C5
.control
set noaskquit
set filetype=binary
{CTRL}
quit
.endc
.end
"""
os.makedirs(tag, exist_ok=True)
open(f"{tag}/t.sp", "w", newline="\n").write(deck)
open(f"{tag}/.spiceinit", "w", newline="\n").write("set ngbehavior=hsa\nset num_threads=4\n")
if os.environ.get("REUSE") != "1":
    subprocess.run("ngspice -b t.sp > log.txt 2>&1", shell=True, cwd=tag)
if OP:
    vals = {}
    for line in open(f"{tag}/op.txt"):
        t_ = line.replace("=", " ").split()
        if len(t_) >= 2:
            try:
                vals[t_[0].lower()] = float(t_[-1])
            except ValueError:
                pass
    keys = ["vdd_vco", "vctrl", "tail_bias", "cp_ibias", "vtune", "dac_m", "ref_1m", "fb_1m", "core_clk",
            "prescaled", "prescaled_n", "rst", "upb", "dn", "vctl_pad", "fdbk", "mc", "fdin", "pfd_fb"] +            [f"dac_d{i}" for i in range(8)] + ["dac_dt"] + [f"fine_code_{i}_" for i in range(8)] +            [f"cfg_{i}_" for i in range(6)] + ["clk_pu", "clk_pd", "tx_pu", "tx_pd", "reset_n_pu", "reset_n_pd",
           "clk_fdbk_oe", "clk_fdbk_ie", "clk_fdbk_pu", "clk_fdbk_pd", "clk_fdbk_cs", "clk_fdbk_sl",
           "clk_fdbk_pdrv0", "clk_fdbk_pdrv1"]
    out = []
    for k in keys:
        for cand in (f"v({k})", k, f"xchip.{k}"):
            if cand in vals:
                out.append(f"{k:16s} {vals[cand]:9.4f}")
                break
    for k, v in vals.items():
        if k.startswith("i(") or k.endswith("#branch"):
            out.append(f"{k:16s} {v * 1e3:9.4f} mA")
    open(f"{tag}/summary.txt", "w").write(NL.join(out) + NL)
    print(f"{tag}: {corner} VDD {vdd} DC operating point (pins only)")
    print(NL.join(out))
    sys.exit(0)
w = read_raw(f"{tag}/wave.raw")
t = w["time"]


def freq(sig, a, b, th):
    m = (t >= a) & (t < b)
    x, tt = sig[m], t[m]
    up = np.nonzero((x[:-1] < th) & (x[1:] >= th))[0]
    if len(up) < 2:
        return 0.0
    tc = tt[up] + (th - x[up]) / (x[up + 1] - x[up]) * (tt[up + 1] - tt[up])
    return (len(tc) - 1) / (tc[-1] - tc[0])


rows = []
W = 0.5e-6
for a in np.arange(0, tstop * 1e-6 - 1e-12, W):
    b = a + W
    m = (t >= a) & (t < b)
    if not m.any():
        continue
    g = lambda n: (w[f"v({n})"][m].mean() if f"v({n})" in w else float("nan"))   # noqa: E731
    f = lambda n, th: (freq(w[f"v({n})"], a, b, th) if f"v({n})" in w else float("nan"))   # noqa: E731
    pout = np.mean(w["v(out)"][m] ** 2) / 100 if "v(out)" in w else float("nan")
    rows.append((a * 1e6, f("ref_1m", vdd / 2) / 1e6, f("fb_1m", vdd / 2) / 1e6, f("core_clk", 1.65) / 1e9,
                 f("prescaled", vdd / 2) / 1e6, g("vdd_vco"), g("vctrl"), g("tail_bias"), g("vtune"), g("dac_m") * 1e3,
                 g("vctl_pad"), -w["i(vmain)"][m].mean() * 1e3, -w["i(vpa)"][m].mean() * 1e3,
                 10 * np.log10(pout / 1e-3) if pout > 0 else -99))
hdr = ("t_us  REF_MHz  FB_MHz  CORECLK_GHz  PRESC_MHz  VDD_VCO  VCTRL  TAIL  VTUNE  DAC_M_mV  v_ctrl  I_vdd_mA  "
       "I_vpa_mA  Pout_dBm")
out = [hdr] + ["  ".join(f"{v:8.4f}" for v in r) for r in rows]
open(f"{tag}/summary.txt", "w").write("\n".join(out) + "\n")
print(f"{tag}: {corner} VDD {vdd}")
print("\n".join(out))
