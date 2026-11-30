#!/usr/bin/env python3
"""RF partition with the board attached at the block's pads: what the vss / vdd bars and the ANT strap do to the RF
output and to the on-chip ground / supply (layout of main 4ca4131, extraction layout/lm5/pex_rf6_*).

    python3 bars.py TAG CASE CORNER DACM V1 [V2 ...]      static VCTRL steps (first 1.0 us, then 0.5 us each)

CASE   int    board attached inside the block (VSS at the PA, VDD at the regulator, ANT before its via4 array):
              the method of every earlier RF run, on the current layout
       pads   board attached at the vss / vdd / ANT pins (extracted R and C only)
       padsL  pads + the inductance of the on-chip metal (estimates, straight flat-conductor formula, no mutuals):
              vss path 0.54 nH (500 x 20 um bar 0.44 + risers 0.10), vdd path 0.12 nH, ANT strap 0.15 nH
       bond   padsL + 1.2 nH bond wires on vss and vdd (every earlier run had the 1.2 nH bond on ANT only)
env NET_INT / NET_PADS: the extracted netlists; REUSE=1: analyse an existing wave.raw; DECAP: pF (+ RDECAP, 0.5 ohm) added
between the local vdd and vss at the PA driver chain (a trial, not in the layout).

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
LN = {"int": (0, 0, 0, 0), "pads": (0, 0, 0, 0), "padsL": (0.54, 0.12, 0.15, 0), "bond": (0.54, 0.12, 0.15, 1.2)}[case]
CORN = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt125": ("typical", 125), "ss85": ("ss", 85)}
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
node = {q: k for k, (_, q) in reversed(list(REF.items()))}              # sub-node -> testbench node (first name wins)
name = {k: node[q] for k, (_, q) in REF.items()}
conn = {"VSS": "vssp", "VDD": "vddp", "D1": "d1", "PA_DRAIN": "antp", **node}

# ---------------------------------------------------------------- deck
TFIRST, TSTEP = 1.0e-6, 0.5e-6
ends = TFIRST + TSTEP * np.arange(len(vs))
pts = [f"0 {vs[0]}"]
for i in range(1, len(vs)):
    pts += [f"{ends[i - 1]:.4e} {vs[i - 1]}", f"{ends[i - 1] + 10e-9:.4e} {vs[i]}"]
T = ends[-1]
libs = NL.join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
               (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))


def ser(n, a, b, nh):
    """inductor (nH) with 20 mohm, or a 0 V source"""
    return f"L{n} {a} x{n} {nh}n{NL}R{n} x{n} {b} 0.02" if nh else f"V{n} {a} {b} 0"


sv = ("v(out) v(antp) v(vssp) v(vddp) v(vdd_vco) v(vtune) v(core_clk) v(prescaled) i(vmain) i(vpa) "
      + " ".join(f"v({n})" for n in sorted(set(name.values()))))
DECAP = float(os.environ.get("DECAP", "0"))
decap = (f"RDEC {name['vchain']} xdec {os.environ.get('RDECAP', '0.5')}{NL}CDEC xdec {name['gpa']} {DECAP}p" if DECAP
         else "* no decoupling capacitor")
deck = f"""RF_PART {tag}: {case}, {corner}, static VCTRL {' '.join(map(str, vs))}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "rf.spice"
.temp {temp}
.options method=gear reltol=0.0002 abstol=1e-12 vntol=1e-6 itl4=80 rshunt=1e12
Vmain vb 0 3.3
{ser("bondd", "vb", "dvdd", LN[3])}
{ser("bard", "dvdd", "vddp", LN[1])}
{ser("bars", "vssp", "dvss", LN[0])}
{ser("bonds", "dvss", "0", LN[3])}
Xdut {' '.join(conn.get(p, p) for p in ports + extra)} RF_PART
Vct VCTRL {name['greg']} PWL({' '.join(pts)})
Vdacm DACMS {name['gvtn']} {dacm}
Rdacm DACMS DAC_M 1k
Cdigital PRESCALED {name['gpre']} 6f
Vmode MC {name['gpre']} 3.3
XCPD CP_IBIAS CP_IBIAS {name['gbias']} {name['gbias']} nfet_03v3 w=1.12u l=1u
{ser("ant", "antp", "drain", LN[2])}
{decap}
CPAD drain dvss 1.5p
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
set filetype=binary
save {sv}
tran 4p {T * 1e9:.1f}n 0 4p
write wave.raw {sv}
quit
.endc
.end
"""
open(f"{tag}/t.sp", "w", newline=NL).write(deck)
open(f"{tag}/.spiceinit", "w", newline=NL).write("set ngbehavior=hsa\n")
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
    a, b = e - 0.3e-6, e - 5e-9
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
    r = {"VCTRL": v, "f_RF_GHz": f / 1e9, "P_out_dBm": 10 * np.log10(a1 ** 2 / 2 / 100 / 1e-3),
         "H2_dBc": 20 * np.log10(a2 / a1), "H3_dBc": 20 * np.log10(a3 / a1), "presc": ratio,
         "f_wanted_GHz": fw / 1e9, "P_wanted_dBm": 10 * np.log10(amp(tg, x, fw) ** 2 / 2 / 100 / 1e-3),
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
