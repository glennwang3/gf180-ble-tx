#!/usr/bin/env python3
"""RF partition sweep: extracted RF_PART (low-cap VCO + doubler, prescaler, RF_CHAIN_PA, VCO_REG_L, PLL_BIAS + routing,
layout/pex_rf) with the class-C PA network (pad 1.5 pF, bond wire 1.2 nH, tank 1.7 nH / 0.1 pF to VPA 1.5 V, 100 ohm),
real regulator and bias, VTUNE 1.2 V, prescaler held at /33.  VCTRL is flat for 400 ns, then ramps V0 -> V1 over
TRAMP; per 40 ns window: f_RF, P_out, H2 / H3, VDD_VCO, TAIL_BIAS, 3.3 V and PA currents, prescaler ratio.
    python3 rframp.py TAG CORNER V0 V1 TRAMP_ns [VDD]
"""
import os
import re
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

NET = os.environ.get("RFNET", "/foss/designs/pll_compact/layout/pex_rf/RF_PART_rcpex.spice")   # RFNET: e.g. pex_rf_c2
CORN = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "ss125": ("ss", 125), "ss27": ("ss", 27),
        "ff125": ("ff", 125), "tt125": ("typical", 125), "ss-40": ("ss", -40), "tt-40": ("typical", -40), "ss85": ("ss", 85)}
tag, corner, v0, v1, tramp = sys.argv[1:6]
vdd = sys.argv[6] if len(sys.argv) > 6 else "3.3"
lib, temp = CORN[corner]
ports = re.search(r"^\.subckt RF_PART (.*?)\n(?!\+)", re.sub(r"\n\+", " ", open(NET).read()), re.M | re.S).group(1).split()
conn = {"VSS": "0", "XP": "xp", "XN": "xn", "D1": "d1", "PA_DRAIN": "drain"}
# Monte Carlo: MC_SEED=N (ngspice rndseed).  MC_MODE=gm (default): global process + mismatch, the PDK's 'statistical'
# FET library in place of 'typical' (tt* corners only); MC_MODE=m: mismatch only, on the corner's own FET library.
MC_SEED = os.environ.get("MC_SEED")
MC_MODE = os.environ.get("MC_MODE", "gm")
fetlib = lib
if MC_SEED and MC_MODE == "gm":
    if lib != "typical":
        raise SystemExit("MC_MODE=gm (global + mismatch) is centred on typical: use a tt corner, or MC_MODE=m")
    fetlib = "statistical"
DESIGN = "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice" if not MC_SEED else "design_mc.ngspice"
libs = "\n".join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
                 (fetlib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
T = 400 + float(tramp)                     # 400 ns flat: the regulator slews up from its DC point first
# VTUNE: default an ideal VDAC through 50 ohm (older partitions).  DACM=<V> (5LM partitions with the on-chip VTN stage):
# VTUNE comes from VTN; only the DAC stage-1 output DAC_M is set, through the ladder's ~1 kOhm source resistance
# (code 0: ~51 mV TT).  Save v(vtune) as well.
VT_DRIVE = ("Vdacm DACMS 0 " + os.environ["DACM"] + "\nRdacm DACMS DAC_M 1k" if os.environ.get("DACM") else
            "Vdac DAC 0 " + os.environ.get("VDAC", "1.2") + "\nRdac DAC VTUNE 50")
# isolation runs: FORCE_VVCO / FORCE_TAIL tie VDD_VCO / TAIL_BIAS to ideal sources (override the regulator / bias);
# commas become spaces, so a ramp can be passed as one word: FORCE_TAIL=PWL(0,1.5,500n,1.5,1400n,2.7)
FORCE = "".join(f"Vf_{n} {n} 0 {os.environ[k].replace(',', ' ')}\n" for k, n in (("FORCE_VVCO", "VDD_VCO"), ("FORCE_TAIL", "TAIL_BIAS"))
                if os.environ.get(k))
sv = "v(out) v(drain) v(vdd_vco) v(tail_bias) v(core_clk) v(prescaled) v(vctrl) v(vtune) i(vpa) i(vmain)"
sv += "".join(" " + x for x in os.environ.get("EXTRA_SAVE", "").replace(",", " ").split())   # EXTRA_SAVE="v(rf_drv1) v(o1p)": more signals in wave.raw
deck = f"""RF_PART VCTRL sweep {tag}: {corner}, VDD {vdd}, VCTRL {v0} -> {v1} in {tramp} ns{f', MC seed {MC_SEED} ({MC_MODE})' if MC_SEED else ''}
.include "{DESIGN}"
{libs}
.include "{NET}"
.temp {temp}
.options method=gear reltol=0.0002 abstol=1e-12 vntol=1e-6 itl4=80 rshunt=1e12
Vmain VDD 0 {vdd}
Xdut {' '.join(conn.get(p, p) for p in ports)} RF_PART
Vct VCTRL 0 PWL(0 {v0} 400n {v0} {T}n {v1})
{VT_DRIVE}
{FORCE}
Cdigital PRESCALED 0 6f
Vmode MC 0 3.3
XCPD CP_IBIAS CP_IBIAS 0 0 nfet_03v3 w=1.12u l=1u
CPAD drain 0 1.5p
LBW drain bw 1.2n
RBW bw board 0.2
LT board vpa_l 1.70n
RLT vpa_l vpa 0.3
VPA vpa 0 1.5
CT board 0 0.10p
CDC board out 20p
RLOAD out 0 100
.ic V(O1P)=1.65181346 V(O1N)=1.07347852 V(O2P)=2.96487776 V(O2N)=0.78705923
.ic V(O3P)=0.171662657 V(O3N)=3.0913842 V(O4P)=2.85100618 V(O4N)=0.0936726558
.control
set noaskquit
set num_threads=1
{"setseed " + MC_SEED + chr(10) + "reset" + chr(10) if MC_SEED else ""}set filetype=binary
save {sv}
tran 4p {T}n 0 4p
write wave.raw {sv}
quit
.endc
.end
"""
os.makedirs(tag, exist_ok=True)
open(f"{tag}/t.sp", "w", newline="\n").write(deck)
open(f"{tag}/.spiceinit", "w", newline="\n").write("set ngbehavior=hsa\n" + (f"set rndseed={MC_SEED}\n" if MC_SEED else ""))
if MC_SEED:
    open(f"{tag}/design_mc.ngspice", "w", newline="\n").write(
        f".param sw_stat_global={1 if MC_MODE == 'gm' else 0} sw_stat_mismatch=1 mc_skew=3 res_mc_skew=3 cap_mc_skew=3 "
        "fnoicor=0\n")
if not (os.environ.get("REUSE") == "1" and os.path.exists(f"{tag}/wave.raw")):
    subprocess.run("ngspice -b t.sp > log.txt 2>&1", shell=True, cwd=tag)
w = read_raw(f"{tag}/wave.raw")
t = w["time"]
tg = np.arange(0, t[-1], 2e-12)
vo = np.interp(tg, t, w["v(out)"])


def rising(x, tt, th):
    b = x > th
    k = np.nonzero(b[1:] & ~b[:-1])[0]
    return tt[k] + (th - x[k]) / (x[k + 1] - x[k]) * (tt[k + 1] - tt[k])


cc, pre = w["v(core_clk)"], w["v(prescaled)"]
rows = []
print(f"{tag}: {corner}, VDD {vdd} V")
print("  t_ns  VCTRL VDD_VCO  TAIL   f_RF_GHz  Pout_dBm  H2_dBc  H3_dBc  Vd_max  I_3V3_mA  I_PA_mA  presc")
for a in np.arange(160e-9, t[-1] - 39e-9, 40e-9):
    m = (t >= a) & (t < a + 40e-9)
    mg = (tg >= a) & (tg < a + 40e-9)
    x = vo[mg] - vo[mg].mean()
    zc = rising(x, tg[mg], 0.0)
    if len(zc) < 4 or np.ptp(x) < 1e-3:
        f = np.nan
        p1 = h2 = h3 = np.nan
    else:
        f = (len(zc) - 1) / (zc[-1] - zc[0])
        tt = tg[mg]
        ph = lambda k: np.abs(2 * np.mean(x * np.exp(-2j * np.pi * k * f * tt)))   # noqa: E731
        a1, a2, a3 = ph(1), ph(2), ph(3)
        p1 = 10 * np.log10(a1 ** 2 / 2 / 100 / 1e-3)
        h2, h3 = 20 * np.log10(a2 / a1), 20 * np.log10(a3 / a1)
    tm = t[m]
    avg = lambda k: np.trapezoid(w[k][m], tm) / (tm[-1] - tm[0])   # noqa: E731
    m2 = (t >= a - 40e-9) & (t < a + 40e-9)                          # 80 ns: >= 2 prescaler periods
    ec = rising(cc[m2], t[m2], 0.5 * (cc[m2].min() + cc[m2].max()))
    ep = rising(pre[m2], t[m2], 1.65)
    ratio = (np.count_nonzero((ec > ep[0]) & (ec <= ep[-1])) / (len(ep) - 1)) if len(ep) > 1 else np.nan
    print(f"  {a*1e9:5.0f} {avg('v(vctrl)'):6.3f} {avg('v(vdd_vco)'):6.3f} {avg('v(tail_bias)'):6.3f} "
          f"{f/1e9:9.4f} {p1:8.2f} {h2:7.1f} {h3:7.1f} {w['v(drain)'][m].max():6.2f} "
          f"{-avg('i(vmain)')*1e3:8.2f} {-avg('i(vpa)')*1e3:7.2f}  {ratio:5.1f}")
