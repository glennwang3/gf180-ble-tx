#!/usr/bin/env python3
"""bars_tank.py (2026-12-06): copy of bars.py with the off-chip tank as env: TANK_L (shunt inductor to VPA, 1.70n), TANK_CS
(capacitor from the board node to the load, 20p), TANK_RL (load ohm, 100; P_out is computed into it).  Defaults = bars.py.
TANK_FILT (optional): file with SPICE lines of a filter from node fin (after the series capacitor) to node out (the load).
RF partition with the board attached at the block's pads: what the vss / vdd bars and the ANT strap do to the RF
output and to the on-chip ground / supply (layout of main 4ca4131, extraction layout/lm5/pex_rf6_*).

    python3 bars.py TAG CASE CORNER DACM V1 [V2 ...]      static VCTRL steps (first 1.0 us, then 0.5 us each)

CASE   int    board attached inside the block (VSS at the PA, VDD at the regulator, ANT before its via4 array):
              the method of every earlier RF run, on the current layout
       pads   board attached at the vss / vdd / ANT pins (extracted R and C only)
       padsL  pads + the inductance of the on-chip metal (estimates, straight flat-conductor formula, no mutuals):
              vss path 0.54 nH (500 x 20 um bar 0.44 + risers 0.10), vdd path 0.12 nH, ANT strap 0.15 nH
       bond   padsL + 1.2 nH bond wires on vss and vdd (every earlier run had the 1.2 nH bond on ANT only)
env NET_INT / NET_PADS: the extracted netlists; REUSE=1: analyse an existing wave.raw; DECAP: pF (+ RDECAP, 0.5 ohm) added
between the local vdd and vss at the PA driver chain (a trial, not in the layout).  BOARD=1: instead of an ideal 3.3 V at
the board end of the vdd bond wire, 3.3 V through 50 nH + 0.1 ohm, 10 uF (5 mohm + 1.5 nH) and 0.1 uF (20 mohm + 0.9 nH),
ESL including mounting, then 0.5 nH of trace (typical values, assumed).  Each capacitor is a 3.3 V source in series with
its ESR and ESL, i.e. it does not droop (14 mA for 1 us would take 14 mA us / 10 uF = 1.4 mV); real 10 uF / 0.1 uF
capacitors make ngspice stop at t = 0 (their C / dt at the first steps swamps the 1 pA current tolerance).  LBOND: nH of each vdd / vss bond wire (1.2; 0.6 =
two in parallel).  VCOCLAMP: V, feeds VDD_VCO from
the regulator's VDD only while it is below this value (0.5 ohm; never sinks current, unlike an ideal source, which drew
31 mA from the regulator), so that short runs do not wait for the regulator.  VCOOFF=1: O1P and O1N tied together (5 ohm)
from 0.3 .. 0.5 ns on, so the VCO starts as usual and then stops: does the chain settle without a signal?  **VCOOFF=1 / 2 do NOT stop the VCO** (the
other three stages go on at 0.72 GHz, doubled to 1.45 GHz, and CORE_CLK, which comes from O1, looks quiet): 3 / 4 tie all four
pairs, but then each pair oscillates in common mode (0.27 .. 0.34 GHz, 2 Vpp): use 5, which holds all eight outputs at
0.75 V against the regulator ground (6: the same, released at 10 ns with a kick, for a real restart) (always check the O* nodes with SAVE= and offchk.py / nodes.py).  VCOOFF=2 / 4:
released again at 10 ns with a 2 mA x 0.2 ns kick that restarts the VCO: does the chain lock to it?  LBONDS: nH of the vss
bond wire alone (default LBOND).  ABSTOL: ngspice abstol (1e-12; 1e-9 for runs without the start-up condition).  NOIC=1: no VCO start-up
condition, LINCAP=1: every cap_nmos_03v3 as a fixed capacitor at its inversion value (power-up runs: the PDK's
voltage-dependent model stops at t = 0 when everything starts at 0 V; below threshold the real capacitance is lower).  ICS: scale of the VCO start-up voltages (1; made for VDD_VCO about 3.1 V: at FF/-40, with VDD_VCO 1.8 V, they
hold VDD_VCO up at t = 0, the regulator starts switched off and VDD_VCO collapses in short runs: ICS=0.58 there).  TMAX: largest time step (4p).  DACPWL=file: DAC_M driven by the time / voltage pairs in this file instead of
the DACM level through 1 kOhm (data transmission, sim/signoff/tx_so.py).  MC_SEED=N: device mismatch (PDK statistical switches, no
global variation) on the corner's models.  PUP=TR,T1,T2 (ns): power-up, no start-up condition: the board supply, VPA, MC and the DAC
level ramp from 0 (1 ns .. TR, abstol 1e-9: 1e-12 stops at t = 0); VCTRL stays 0 until T1 and reaches its value at T2 (BOARD must be 0: its capacitors are charged sources).
RRED=0: keep every extracted resistor (default: nodes that only join resistors are eliminated exactly, rreduce.py).
KLU=0: ngspice's default solver instead of KLU (2.4x slower on this netlist, same results: k_ref / k_klu).  IPRE: mA, extra load
on VDD_VCO at t = 0, taken off from 0.3 to 1.5 ns while the VCO starts: the regulator's pass device then starts at the running VCO's
current (without it VDD_VCO falls by ~0.3 V at the start and comes back with a ~130 ns time constant).  KICK=1: 5 mA x 0.1 ns into the chain supply at 0.5 ns (VCO-off stability tests with VCTRL 0).  TFIRST: us of the first step (1.0; the result uses its last 0.3 us, or 60 % if shorter).

On-chip quantities are referenced to the chip's own ground: VCTRL to the regulator's VSS landing, DAC_M to VTN's, the
CP_IBIAS load to the bias block's, PRESCALED's load and MC to the prescaler's.  Those VSS / VDD sub-nodes are made ports
of a private copy of the netlist (found by position in RF_PART.res.ext, 5 nm units).
Per step, over its last 0.3 us: f_RF (band-pass analytic signal, phase slope), P_out / H2 / H3 (projection, 100 ohm
load), prescaler ratio, VDD_VCO, and - all against the local ground - the supply at the regulator / chain / prescaler,
VTUNE; plus the local ground against the board (mean and peak-to-peak) and the currents.
"""
import json
import os
import re
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

tag, case, corner, dacm = sys.argv[1:5]
vs = [float(v) for v in sys.argv[5:]]
L5 = "/foss/designs/pll_compact/layout/lm5"
DIR = os.environ.get("NET_INT", f"{L5}/pex_rf6_int") if case == "int" else os.environ.get("NET_PADS", f"{L5}/pex_rf6_pads")
LN = {"int": (0, 0, 0, 0), "pads": (0, 0, 0, 0), "padsL": (0.54, 0.12, 0.15, 0), "bond": (float(os.environ.get("LVSS", "0.54")), 0.12, 0.15, float(os.environ.get("LBOND", "1.2")))}[case]      # LVSS: 0.59 in the EV2 frame
CORN = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt125": ("typical", 125), "ss85": ("ss", 85),
        "ss50": ("ss", 50), "tt50": ("typical", 50)}      # 2026-11-30 (user): SS / 50 C instead of SS / 85, TT / 50 C instead of TT / 125
lib, temp = CORN[corner]
NL = chr(10)

# ---------------------------------------------------------------- local ground / supply sub-nodes -> extra ports
xy = {}
for ln in open(f"{DIR}/RF_PART.res.ext"):
    m = re.match(r'rnode "([^"]+)" \S+ \S+ (-?\d+) (-?\d+)', ln)
    if m:
        xy[m.group(1)] = (int(m.group(2)) * 0.005, int(m.group(3)) * 0.005)
txt = open(f"{DIR}/RF_PART_rcpex.spice").read()
used = set(re.findall(r"\bV(?:SS|DD)\.n\d+\b", txt))
land = json.load(open(f"{L5}/pins_c5.json"))["land"]


def sub(net, blk, pick=0):
    """the resistor-network sub-node of `net` nearest to the block's landing"""
    pts = [(x, y) for n, b, x, y in land if n == net and b == blk]
    x, y = pts[pick]
    return min((np.hypot(xy[q][0] - x, xy[q][1] - y), q) for q in used if q in xy and q.startswith(net + "."))


REF = {"greg": sub("VSS", "reg"), "gvtn": sub("VSS", "vtn"), "gbias": sub("VSS", "bias"), "gpre": sub("VSS", "prescaler"),
       "gpa": sub("VSS", "chain", -1), "vreg": sub("VDD", "reg"), "vchain": sub("VDD", "chain", -1),
       "vpre": sub("VDD", "prescaler")}
for k, (dist, q) in REF.items():
    assert dist < 16.0, (k, q, dist)
print("local nodes: " + ", ".join(f"{k} {q} ({dist:.1f} um)" for k, (dist, q) in REF.items()), flush=True)
flat = re.sub(r"\n\+", " ", txt)
m = re.search(r"^\.subckt RF_PART (.*)$", flat, re.M)
ports = m.group(1).split()
extra = []
for _, q in REF.values():
    if q not in extra and q not in ports:
        extra.append(q)
os.makedirs(tag, exist_ok=True)
open(f"{tag}/rf.spice", "w", newline=NL).write(flat.replace(m.group(0), m.group(0) + " " + " ".join(extra), 1))
if os.environ.get("RRED", "1") == "1":           # exact reduction of the resistor network (rreduce.py), for speed
    os.rename(f"{tag}/rf.spice", f"{tag}/rf_full.spice")
    print(subprocess.run(["python3", "/foss/designs/pll_compact/sim/signoff/rreduce.py", f"{tag}/rf_full.spice", f"{tag}/rf.spice",
                          "RF_PART"], capture_output=True, text=True, check=True).stdout.strip(), flush=True)
if os.environ.get("LINCAP") == "1":
    s_ = open(f"{tag}/rf.spice").read()
    n_ = s_.count(" cap_nmos_03v3 ")
    print(f"LINCAP: {n_} MOS capacitors replaced by fixed ones", flush=True)
    open(f"{tag}/rf.spice", "w", newline=NL).write(
        "* MOS capacitors as fixed capacitors (LINCAP)" + NL + ".subckt cap_nmos_lin 1 2 c_length=1u c_width=1u" + NL +
        "C1 1 2 {cap_nmos_03v3_corner*c_length*c_width*0.003983}" + NL + ".ends cap_nmos_lin" + NL +
        s_.replace(" cap_nmos_03v3 ", " cap_nmos_lin "))
node = {q: k for k, (_, q) in reversed(list(REF.items()))}              # sub-node -> testbench node (first name wins)
name = {k: node[q] for k, (_, q) in REF.items()}
conn = {"VSS": "vssp", "VDD": "vddp", "D1": "d1", "PA_DRAIN": "antp", **node}

# ---------------------------------------------------------------- deck
TFIRST, TSTEP = float(os.environ.get("TFIRST", "1.0")) * 1e-6, 0.5e-6
ends = TFIRST + TSTEP * np.arange(len(vs))
pts = [f"0 {vs[0]}"]
for i in range(1, len(vs)):
    pts += [f"{ends[i - 1]:.4e} {vs[i - 1]}", f"{ends[i - 1] + 10e-9:.4e} {vs[i]}"]
T = ends[-1]
PUP = [float(x) for x in os.environ["PUP"].split(",")] if os.environ.get("PUP") else None
if PUP:
    assert os.environ.get("BOARD") != "1" and len(vs) == 1, "PUP needs BOARD=0 and one VCTRL value"
    pts = [f"0 0 {PUP[1]}n 0 {PUP[2]}n {vs[0]}"]
up = lambda v: f"PWL(0 0 1n 0 {PUP[0]}n {v})" if PUP else f"{v}"   # noqa: E731
TMAX = os.environ.get("TMAX", "4p")
MC_SEED = os.environ.get("MC_SEED")
if MC_SEED:
    open(f"{tag}/design_mc.ngspice", "w", newline=NL).write(
        ".param sw_stat_global=0 sw_stat_mismatch=1 mc_skew=3 res_mc_skew=3 cap_mc_skew=3 fnoicor=0" + NL)
DESIGN = "design_mc.ngspice" if MC_SEED else "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
ICS = float(os.environ.get("ICS") or 1)
libs = NL.join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
               (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))


def ser(n, a, b, nh):
    """inductor (nH) with 20 mohm, or a 0 V source"""
    return f"L{n} {a} x{n} {nh}n{NL}R{n} x{n} {b} 0.02" if nh else f"V{n} {a} {b} 0"


sv = ("v(out) v(antp) v(vssp) v(vddp) v(vdd_vco) v(vtune) v(core_clk) v(prescaled) i(vmain) i(vpa) "
      + " ".join(f"v({n})" for n in sorted(set(name.values()))))
sv += " " + os.environ.get("SAVE", "").replace("/", " ")               # e.g. SAVE=v(rf_drv1)/v(o1p)
DECAP = float(os.environ.get("DECAP", "0"))
decap = (f"RDEC {name['vchain']} xdec {os.environ.get('RDECAP', '0.5')}{NL}CDEC xdec {name['gpa']} {DECAP}p" if DECAP
         else "* no decoupling capacitor")
board = """Vsup vs0 0 3.3
Lsup vs0 vs1 50n
Rsup vs1 nb 0.1
R10u nb c10a 5m
L10u c10a c10b 1.5n
V10u c10b 0 3.3
R100n nb c1a 20m
L100n c1a c1b 0.9n
V100n c1b 0 3.3
Ltrace nb nt 0.5n
Vmain vb nt 0""" if os.environ.get("BOARD") == "1" else f"Vmain vb 0 {up(3.3)}"
force = (f"BCLAMP {name['vreg']} VDD_VCO I=uramp({os.environ['VCOCLAMP']}-V(VDD_VCO,{name['greg']}))/0.5"
         if os.environ.get("VCOCLAMP") else "* VDD_VCO from the regulator only")
_w = {"1": "0,0,0.3n,0,0.5n,0.2,1,0.2", "2": "0,0,0.3n,0,0.5n,0.2,10n,0.2,10.2n,0,1,0"}
_w["3"], _w["4"] = _w["1"], _w["2"]
_off = os.environ.get("VCOOFF", "")
if _off in ("5", "6"):                           # every VCO output held at 0.75 V (5 ohm): no mode can oscillate
    force += NL + NL.join(f"BVCOOFF{n}{p} O{n}{p.upper()} {name['greg']} I=(V(O{n}{p.upper()},{name['greg']})-0.75)*pwl(time,{_w['1' if _off == '5' else '2']})"
                          for n in range(1, 5) for p in "pn")
    if _off == "6":                              # released at 10 ns, then a kick
        force += NL + "IVCOKICK O1N O1P PULSE(0 2m 10.3n 50p 50p 200p 1)"
elif _off in _w:
    _n = range(1, 5) if _off in "34" else (1,)
    force += NL + NL.join(f"BVCOOFF{n} O{n}P O{n}N I=V(O{n}P,O{n}N)*pwl(time,{_w[_off]})" for n in _n)
    if _off in "24":
        force += NL + "IVCOKICK O1N O1P PULSE(0 2m 10.3n 50p 50p 200p 1)"
else:
    force += NL + "* VCO free to run"
force += (f"{NL}IPRE VDD_VCO {name['greg']} PWL(0 {os.environ['IPRE']}m 0.3n {os.environ['IPRE']}m 1.5n 0)" if os.environ.get("IPRE") else "")
kick = (f"IKICK {name['vchain']} {name['gpa']} PULSE(0 5m 0.5n 20p 20p 100p 1)" if os.environ.get("KICK") == "1" else "* no kick")
ic = "* no start-up condition" if os.environ.get("NOIC") == "1" or PUP else """.ic V(O1P)=1.65181346 V(O1N)=1.07347852 V(O2P)=2.96487776 V(O2N)=0.78705923
.ic V(O3P)=0.171662657 V(O3N)=3.0913842 V(O4P)=2.85100618 V(O4N)=0.0936726558"""
dac = f"Vdacm DACMS {name['gvtn']} {up(dacm)}{NL}Rdacm DACMS DAC_M 1k"
if os.environ.get("DACPWL"):
    dac = f"Vdacm DAC_M {name['gvtn']} PWL({' '.join(open(os.environ['DACPWL']).read().split())})"
if ICS != 1:
    ic = re.sub(r"=([0-9.]+)", lambda q: f"={float(q.group(1)) * ICS:.6g}", ic)
RL = float(os.environ.get("TANK_RL", "100"))   # bars_tank.py: load resistor (P_out is computed into it)
FILT = os.environ.get("TANK_FILT", "")          # bars_tank.py: filter between the series capacitor (node fin) and the load (out)
FILT_LINES = open(FILT).read().strip() if FILT else "* no filter"
deck = f"""RF_PART {tag}: {case}, {corner}, static VCTRL {' '.join(map(str, vs))}
.include "{DESIGN}"
{libs}
.include "rf.spice"
.temp {temp}
.options {"klu " if os.environ.get("KLU", "1") == "1" else ""}method=gear reltol=0.0002 abstol={os.environ.get('ABSTOL', '1e-9' if PUP else '1e-12')} vntol=1e-6 itl4=80 rshunt=1e12
{board}
{ser("bondd", "vb", "dvdd", LN[3])}
{ser("bard", "dvdd", "vddp", LN[1])}
{ser("bars", "vssp", "dvss", LN[0])}
{ser("bonds", "dvss", "0", float(os.environ.get("LBONDS", LN[3])))}
Xdut {' '.join(conn.get(p, p) for p in ports + extra)} RF_PART
Vct VCTRL {name['greg']} PWL({' '.join(pts)})
{dac}
Cdigital PRESCALED {name['gpre']} 6f
Vmode MC {name['gpre']} {up(3.3)}
XCPD CP_IBIAS CP_IBIAS {name['gbias']} {name['gbias']} nfet_03v3 w=1.12u l=1u
{ser("ant", "antp", "drain", LN[2])}
{decap}
CPAD drain dvss 1.5p
LBW drain bw 1.2n
RBW bw board 0.2
LT board vpa_l {os.environ.get("TANK_L", "1.70n")}
RLT vpa_l vpa 0.3
VPA vpa 0 {up(1.5)}
CT board 0 0.10p
CDC board {"fin" if FILT else "out"} {os.environ.get("TANK_CS", "20p")}
{FILT_LINES}
RLOAD out 0 {RL:g}
{force}
{kick}
{ic}
.control
set noaskquit
set num_threads=1
{'setseed ' + MC_SEED + NL + 'reset' + NL if MC_SEED else ''}set filetype=binary
save {sv}
tran {TMAX} {T * 1e9:.1f}n 0 {TMAX}
write wave.raw {sv}
quit
.endc
.end
"""
open(f"{tag}/t.sp", "w", newline=NL).write(deck)
open(f"{tag}/.spiceinit", "w", newline=NL).write("set ngbehavior=hsa\n" + (f"set rndseed={MC_SEED}\n" if MC_SEED else ""))
if os.environ.get("NORUN") == "1":
    sys.exit(0)
if not (os.environ.get("REUSE") == "1" and os.path.exists(f"{tag}/wave.raw")):
    subprocess.run("ngspice -b t.sp > log.txt 2>&1", shell=True, cwd=tag)

# ---------------------------------------------------------------- analysis
w = read_raw(f"{tag}/wave.raw")
t = w["time"]
if t[-1] < T * 0.999:
    print(f"{tag}: INCOMPLETE, stopped at {t[-1] * 1e9:.1f} of {T * 1e9:.1f} ns")
    sys.exit(1)
dt = 4e-12
V = lambda n: w[f"v({n})"]   # noqa: E731


def carrier(tg, x):
    x = x - x.mean()
    X, fq = np.fft.rfft(x), np.fft.rfftfreq(len(x), dt)
    b = (fq > 0.8e9) & (fq < 4.0e9)
    fc = fq[b][np.argmax(np.abs(X[b]))]
    H = np.where((fq > fc - 60e6) & (fq < fc + 60e6), 2.0, 0.0)
    z = np.fft.irfft(X * H, n=len(x)) + 1j * np.fft.irfft(-1j * X * H, n=len(x))
    ph, n = np.unwrap(np.angle(z)), len(x)
    return np.polyfit(tg[n // 10: -n // 10], ph[n // 10: -n // 10], 1)[0] / (2 * np.pi)


def amp(tg, x, f):
    """amplitude at f (Hann window, so neighbouring lines do not leak in)"""
    h = np.hanning(len(x))
    return 2 * abs(np.sum((x - x.mean()) * h * np.exp(-2j * np.pi * f * tg)) / h.sum())


def rising(x, tt, th, hy=0.0):
    """times of the rising edges through th (re-armed only after the signal has fallen below th - hy; counted above th + hy)"""
    state, out = x[0] > th, []
    up, dn = x > th + hy, x < th - hy
    for i in np.nonzero(up | dn)[0]:
        if up[i] and not state:
            out.append(tt[i])
        state = bool(up[i])
    return np.array(out)


print(f"{tag}: case {case} (L vss {LN[0]} / vdd {LN[1]} / ANT {LN[2]} nH, bonds {LN[3]} nH), {corner}, {DIR.split('/')[-1]}")
rows = []
for v, e in zip(vs, ends):
    a, b = e - min(0.3e-6, 0.6 * (TFIRST if e == ends[0] else TSTEP)), e - 5e-9
    tg = np.arange(a, b, dt)
    G = lambda x: np.interp(tg, t, x)   # noqa: E731
    x = G(V("out"))
    f = carrier(tg, x)
    a1, a2, a3 = (amp(tg, x, k * f) for k in (1, 2, 3))
    g = {k: G(V(n)) for k, n in name.items()}
    cc, pr = G(V("core_clk")) - g["gpre"], G(V("prescaled")) - g["gpre"]          # against the prescaler's own ground
    ec = rising(cc, tg, 0.5 * (cc.min() + cc.max()), 0.12 * np.ptp(cc))
    ep = rising(pr, tg, 0.5 * (pr.min() + pr.max()), 0.12 * np.ptp(pr))
    ratio = np.count_nonzero((ec > ep[0]) & (ec <= ep[-1])) / (len(ep) - 1) if len(ep) > 1 else np.nan
    fw = 2 * (len(ec) - 1) / (ec[-1] - ec[0]) if len(ec) > 2 else np.nan           # wanted carrier = 2 x CORE_CLK
    r = {"VCTRL": v, "f_RF_GHz": f / 1e9, "P_out_dBm": 10 * np.log10(a1 ** 2 / 2 / RL / 1e-3),
         "H2_dBc": 20 * np.log10(a2 / a1), "H3_dBc": 20 * np.log10(a3 / a1), "presc": ratio,
         "f_wanted_GHz": fw / 1e9, "P_wanted_dBm": 10 * np.log10(amp(tg, x, fw) ** 2 / 2 / RL / 1e-3),
         "VDD_VCO": (G(V("vdd_vco")) - g["greg"]).mean(), "VTUNE": (G(V("vtune")) - g["gvtn"]).mean(),
         "I_3V3_mA": -G(w["i(vmain)"]).mean() * 1e3, "I_PA_mA": -G(w["i(vpa)"]).mean() * 1e3,
         "reg_supply_V": (g["vreg"] - g["greg"]).mean(), "reg_supply_pp_mV": np.ptp(g["vreg"] - g["greg"]) * 1e3,
         "chain_supply_V": (g["vchain"] - g["gpa"]).mean(), "chain_supply_pp_mV": np.ptp(g["vchain"] - g["gpa"]) * 1e3,
         "presc_supply_V": (g["vpre"] - g["gpre"]).mean(), "presc_supply_pp_mV": np.ptp(g["vpre"] - g["gpre"]) * 1e3,
         "gnd_PA_mean_mV": g["gpa"].mean() * 1e3, "gnd_PA_pp_mV": np.ptp(g["gpa"]) * 1e3,
         "gnd_reg_mean_mV": g["greg"].mean() * 1e3, "gnd_reg_pp_mV": np.ptp(g["greg"]) * 1e3,
         "gnd_PA_minus_reg_pp_mV": np.ptp(g["gpa"] - g["greg"]) * 1e3,
         "Vd_max_V": (G(V("antp")) - g["gpa"]).max()}
    rows.append(r)
    print(NL.join(f"  {k:24s} {x_:10.4f}" for k, x_ in r.items()) + NL)
json.dump({"tag": tag, "case": case, "corner": corner, "net": DIR, "L_nH": LN, "rows": rows},
          open(f"{tag}/result.json", "w"), indent=1)
