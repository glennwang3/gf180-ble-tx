#!/usr/bin/env python3
"""DAC mismatch Monte Carlo (tracking-DAC layout, extracted partition layout/trk/out/pex_dac, as trkpex.py).
The PDK has NO local (mismatch) model for ppolyf_u_1k (docs table: Local Statistical = N; res_statistical sets mis_r = 0).
MOS mismatch: the corner libs load fets_mm (nfet/pfet_03v3 wrapped with delvto / mulu0 x sw_stat_mismatch); here the
extracted X..nfet_03v3 lines become M lines on the model with the same terms drawn by hand, so one seed sets everything:
  every ppolyf_u_1k: r_length x (1 + d), d ~ N(0, AR / sqrt(W L))           AR in %.um (env AR, default 6)
  every MOS: delvto ~ N(0, 0.7071 par_vth / sqrt(W L)), mulu0 = 1 - N(0, 0.7071 par_k / sqrt(W L))  (PDK *_dss values)
Static transfer per sample: DC operating point at every code -125 .. 125 (two's complement on FINE_CODE, VDD_VCO at the
corner's channel-37 value), v(dac_m) and v(vtune).
    python3 dacmm.py CORNER SEED [SEED ...]      -> dacmm/<AR>/<corner>/s<seed>.npz   (seed 0 = no mismatch)"""
import os
import re
import subprocess
import sys
import json
import numpy as np

S = "/foss/designs/pll_compact/sim"
AR = float(os.environ.get("AR", "6"))
MOS_ON = os.environ.get("MOS", "1") == "1"
PAR = {"nfet_03v3": (0.007148, 0.007008), "pfet_03v3": (0.00666, 0.002833)}   # par_vth (V.um), par_k (um), sm141064 *_dss
CODES = np.arange(-125, 126)
GRAY = os.environ.get("GRAY", "0") == "1"
GC = [i ^ (i >> 1) for i in range(256)]
GCODE = np.array([g if g < 128 else g - 256 for g in GC])
NL = chr(10)
c = sys.argv[1]
seeds = [int(x) for x in sys.argv[2:]]
lib, temp = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt50": ("typical", 50), "ss50": ("ss", 50)}[c]
vco = json.load(open(f"{S}/signoff/tune_{c}.json"))["VDD_VCO"]
TPX = os.environ.get("TRKPEX_DIR", f"{S}/signoff/trkpex")             # TRKPEX_DIR: another layout (2026-12-04)
base = open(f"{TPX}/{c}/dac_part_s.spice").read()        # trkpex's netlist (cap_nmos_s capacitors)
ports = re.search(r"^\.subckt DAC_PART (.*)$", base, re.M).group(1).split()
conn = {"VSS": "0", "CLK_8M": "clk8", "RST_N": "rstn", "VDD_VCO": "vco", **{f"FINE_CODE[{i}]": f"fc{i}" for i in range(8)}}
d = f"{S}/signoff/dacmm/ar{AR:g}{'' if MOS_ON else '_nomos'}{os.environ.get("TAG", "")}/{c}"
os.makedirs(d, exist_ok=True)
libs = NL.join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
               (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
um = lambda s: float(s[:-1]) if s.endswith("u") else float(s) * 1e6   # noqa: E731
RES = re.compile(r"^(X\S+ \S+ \S+ \S+ ppolyf_u_1k r_width=)(\S+) r_length=(\S+)(.*)$")
MOS = re.compile(r"^X(\S+ \S+ \S+ \S+ \S+ ([np]fet_03v3) .*)$")


def netlist(seed):
    rng = np.random.default_rng(seed)
    out, log = [], {"res": [], "mos": []}
    for ln in base.split(NL):
        m = RES.match(ln)
        if m:
            w, l = um(m.group(2)), um(m.group(3))
            dd = rng.normal(0, AR / 100 / np.sqrt(w * l)) if seed else 0.0
            log["res"].append(dd)
            ln = f"{m.group(1)}{m.group(2)} r_length={l * (1 + dd):.6g}u{m.group(4)}"
        else:
            m = MOS.match(ln)
            if m:
                w = um(re.search(r" w=(\S+)", ln).group(1))
                l = um(re.search(r" l=(\S+)", ln).group(1))
                pv, pk = PAR[m.group(2)]
                a = np.sqrt(w * l)
                dv = rng.normal(0, 0.7071 * pv / a) if (seed and MOS_ON) else 0.0
                dk = rng.normal(0, 0.7071 * pk / a) if (seed and MOS_ON) else 0.0
                log["mos"].append(dv)
                ln = f"M{m.group(1)} delvto={dv:.6g} mulu0={1 - dk:.6g}"
        out.append(ln)
    return NL.join(out), log


def bit(v, b):
    return ((int(v) + 256) >> b) & 1


for seed in seeds:
    f = f"{d}/s{seed}.npz"
    if os.path.exists(f):
        continue
    net, log = netlist(seed)
    open(f"{d}/net_s{seed}.spice", "w", newline=NL).write(net)
    # one DC sweep of a code source; each FINE_CODE bit is a B source = 3.3 V x bit b of (code + 256), so every point
    # starts from the previous solution (an op per code restarts from scratch: ~2.7 s each)
    if GRAY:
        # GRAY=1: sweep index i = 0 .. 255, FINE_CODE = reflected Gray code of i (one bit changes per point)
        src = ["Vclk clk8 0 0", "Vrst rstn 0 0", f"Vvco vco 0 {vco:.6f}", "Vcode cn 0 dc 0"]
        for b in range(8):
            pts = []
            for i in range(256):
                v = 3.3 * ((GC[i] >> b) & 1)
                pts += [f"{i - 0.45:g},{v:g}", f"{i + 0.45:g},{v:g}"]
            src.append(f"Bfc{b} fc{b} 0 V=pwl(v(cn)," + ",".join(pts) + ")")
        ctl = ["dc Vcode 0 255 1", f"wrdata sw_s{seed}.txt v(dac_m) v(vtune)"]
    else:
        src = ["Vclk clk8 0 0", "Vrst rstn 0 0", f"Vvco vco 0 {vco:.6f}", "Vcode cn 0 dc 0"] + [
            f"Bfc{b} fc{b} 0 V=3.3*(floor((v(cn)+256.5)/{2 ** b})-2*floor((v(cn)+256.5)/{2 ** (b + 1)}))" for b in range(8)]
        ctl = [f"dc Vcode {CODES[0]} {CODES[-1]} 1", f"wrdata sw_s{seed}.txt v(dac_m) v(vtune)"]
    open(f"{d}/sw_s{seed}.sp", "w", newline=NL).write(f"""DAC static transfer, mismatch seed {seed}, AR {AR} %.um, {c}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "net_s{seed}.spice"
.temp {temp}
.options klu reltol=1e-5 abstol=1e-13 vntol=1e-8 rshunt=1e12 {os.environ.get("OPTS", "")}
Vmain VDD 0 3.3
Xdut {' '.join(conn.get(p, p) for p in ports)} DAC_PART
{NL.join(src)}
.control
set noaskquit
set num_threads=1
{NL.join(ctl)}
quit
.endc
.end
""")
    open(f"{d}/.spiceinit", "w", newline=NL).write("set ngbehavior=hsa" + NL)
    subprocess.run(f"ngspice -b sw_s{seed}.sp > logsw_s{seed}.txt 2>&1", shell=True, cwd=d)
    x = np.loadtxt(f"{d}/sw_s{seed}.txt")
    if GRAY:
        assert np.allclose(x[:, 0], np.arange(256)), "sweep points"
        x = x[np.argsort(GCODE)][3:254]                        # codes -128 .. 127 -> keep -125 .. 125
    assert np.allclose(x[:, 0] if not GRAY else CODES, CODES), "sweep points"
    dm, vt = x[:, 1], x[:, 3]
    assert len(dm) == len(CODES) == len(vt), (seed, len(dm), len(vt))
    np.savez(f, codes=CODES, dac_m=np.array(dm), vtune=np.array(vt), dres=np.array(log["res"]), dmos=np.array(log["mos"]))
    if os.environ.get("KEEPNET") != "1":
        os.remove(f"{d}/net_s{seed}.spice")
    print(f"{c} s{seed}: DAC_M {dm[0]:.5f} .. {dm[-1]:.5f} V, VTUNE {vt[0]:.5f} .. {vt[-1]:.5f} V", flush=True)
