"""Noise of the VCO ring itself (extracted cell, VDD_VCO and VTUNE ideal), as frequency noise at 2.4 GHz.       python3 vconoise.py CORNER
 flicker: frequency change for a DC offset at the gates of each transistor type  x  the PDK's gate-referred flicker noise of one transistor
 thermal: time shift left by a small charge put on a ring node at 20 points of the period (impulse sensitivity)  x  the PDK's channel noise at the bias of that moment"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
c = sys.argv[1]; P = "/foss/designs/pll_compact"; B = P + "/calfix6/blk"; O = f"{P}/sim/psrr/vn_{c}"; os.makedirs(O, exist_ok=True); open(O + "/.spiceinit", "w").write("set ngbehavior=hsa\nset num_threads=1\n")
LIB, TEMP = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt50": ("typical", 50), "ss50": ("ss", 50)}[c]; VV = {"ff-40": 1.8309, "tt27": 2.3512, "tt50": 2.4138, "ss50": 2.9043}[c]; VT = {"ff-40": 1.6947, "tt27": 1.7069, "tt50": 1.7077, "ss50": 1.7134}[c]; AUX = json.load(open(B + "/sim/vco_aux.json"))[c]
libs = "\n".join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in (LIB, "diode_" + LIB, "res_" + LIB, "mimcap_" + LIB, "moscap_" + LIB, "cap_mim")); H = f'.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"\n{libs}\n.temp {TEMP}\n'
net = re.sub(r"\n\+", " ", open(B + "/out/pex_vco/VCO_PART_once_s_nd_red.spice").read()); ring = re.compile(r"^X(\S+) (\S+) (\S+) (\S+) (\S+) ([np])fet_03v3 (.*)$", re.M); TY = {}
for m in ring.finditer(net):
    w = float(re.search(r"\bw=([\d.]+)u", m.group(7)).group(1)); n = {x.split(".")[0] for x in m.groups()[1:4]}
    if any(re.match(r"O[1-4][PN]$", x) for x in (m.group(2).split(".")[0], m.group(4).split(".")[0])) and re.match(r"O[1-4][PN]$", m.group(3).split(".")[0]): TY.setdefault((m.group(6), w), []).append(m.group(0))
print(c, {k: len(v) for k, v in TY.items()}, flush=True)
def deck(net_, extra, T, step="2p"):
    return f"vco\n{H}{net_}\n.options klu method=gear reltol=1e-4 abstol=1e-13 vntol=1e-7 itl4=80 rshunt=1e12\nVdd VDD 0 3.3\nVvco VDD_VCO 0 {VV}\nVtn VTUNE 0 {VT}\nVtb TAIL_BIAS 0 {AUX['TAIL_BIAS']:.5f}\nXV VDD 0 VDD_VCO VTUNE TAIL_BIAS CORE_CLK RF_DRV1 O1P O1N O2P O2N O3P O3N O4P O4N DOUBLER_K MIM_TOP VCO_PART\nCLcore CORE_CLK 0 {AUX['C_CORE'] * 1e15:.2f}f\nCLrf RF_DRV1 0 {AUX['C_RF'] * 1e15:.2f}f\n{extra}\n.ic V(O1P)=1.65181346 V(O1N)=1.07347852 V(O2P)=2.96487776 V(O2N)=0.78705923\n.ic V(O3P)=0.171662657 V(O3N)=3.0913842 V(O4P)=2.85100618 V(O4N)=0.0936726558\n.control\nset noaskquit\nset filetype=binary\nsave v(o1p) v(o1n) v(o2p) v(o2n) v(o3p) v(o3n) v(o4p) v(o4n)\ntran {step} {T}n 0 {step}\nwrite NAME.raw v(o1p) v(o1n) v(o2p) v(o2n) v(o3p) v(o3n) v(o4p) v(o4n)\nquit\n.endc\n.end\n"
def sim(name, net_, extra, T):
    f = f"{O}/{name}"
    if not os.path.exists(f + ".raw"): open(f + ".sp", "w").write(deck(net_, extra, T).replace("NAME", name)); subprocess.run(["nice", "-n", "8", "ngspice", "-b", name + ".sp"], cwd=O, capture_output=True)
    h = open(f + ".raw", "rb").read(4000); i = h.index(b"Binary:\n") + 8; s = h[:i].decode("latin1").splitlines(); nv = int([x for x in s if x.startswith("No. Variables:")][0].split(":")[1]); return np.fromfile(f + ".raw", "<f8", offset=i).reshape(-1, nv)
def cross(W):
    t, d = W[:, 0], W[:, 1] - W[:, 2]; k = np.nonzero((d[:-1] < 0) & (d[1:] >= 0))[0]; return t[k] - d[k] * (t[k + 1] - t[k]) / (d[k + 1] - d[k])
def freq(W):
    x = cross(W); x = x[x > 12e-9]; n = np.arange(len(x)); return 1 / np.polyfit(n, x, 1)[0]
def offset(net_, lines, dv):
    for i, l in enumerate(lines):
        m = ring.match(l); g = m.group(3); net_ = net_.replace(l, l.replace(f"X{m.group(1)} {m.group(2)} {g} ", f"X{m.group(1)} {m.group(2)} gx{i}_{m.group(1)} ", 1) + f"\nVgx{i}_{m.group(1)} gx{i}_{m.group(1)} {g} DC {dv}", 1)
    return net_
# ---- flicker
ex = ThreadPoolExecutor(3); jobs = {}
for k, L in TY.items():
    for dv in (5e-3, -5e-3): jobs[k, dv] = ex.submit(sim, f"fo_{k[0]}{k[1]}_{'p' if dv > 0 else 'm'}", offset(net, L, dv), "", 32)
base = ex.submit(sim, "base", net, "", 32)
W0 = base.result(); f0 = freq(W0); print(f"{c}: ring {f0 / 1e9:.4f} GHz, output {2 * f0 / 1e9:.4f} GHz", flush=True); S = {k: (freq(jobs[k, 5e-3].result()) - freq(jobs[k, -5e-3].result())) / 1e-2 * 2 for k in TY}         # Hz of the output per volt, all transistors of the type together
def dev(ty, w, vg, vd, fs):        # gate-referred noise (V/rtHz) and drain current noise (A/rtHz) of one transistor from the PDK model
    o = []
    for g, d in zip(np.atleast_1d(vg), np.atleast_1d(vd)):
        s = 1 if ty == "n" else -1; nm = f"dv_{ty}{w}_{g:.3f}_{d:.3f}"; f = f"{O}/{nm}"
        open(f + ".sp", "w").write(f"d\n{H}.options sparse\nVg g 0 DC {s * g:.5f} AC 1\nVd d 0 DC {s * max(d, 1e-4):.5f}\nHd o 0 Vd 1\nRo o 0 1e12\nX1 d g 0 0 {ty}fet_03v3 w={w}u l=0.28u as={w * 0.61:.4f}p ad={w * 0.61:.4f}p ps={2 * w + 1.22:.3f}u pd={2 * w + 1.22:.3f}u\n.control\nset noaskquit\nnoise v(o) Vg lin 2 {fs[0]:g} {fs[1]:g}\nsetplot noise1\nwrdata {nm}.txt onoise_spectrum inoise_spectrum\nquit\n.endc\n.end\n"); subprocess.run(["ngspice", "-b", nm + ".sp"], cwd=O, capture_output=True); a = np.loadtxt(f + ".txt"); o.append((a[0, 3], a[0, 1], a[1, 1], a[1, 3]))
    return np.array(o)          # inoise(f1), onoise(f1), onoise(f2), inoise(f2)
q = 1e5; tot = 0; txt = []
for k in TY:
    n = dev(k[0], k[1], VV / 2, VV / 2, (q, 1e9))[0]; vg = np.sqrt(max(n[0] ** 2 - n[3] ** 2, 0)); one = S[k] / len(TY[k]); a = len(TY[k]) * (one * vg) ** 2; tot += a; txt.append(f"{k[0]}MOS {k[1]} um: {S[k] / 1e6:.0f} MHz/V together, {vg * 1e9:.0f} nV/rtHz at 100 kHz each -> {np.sqrt(a):.0f} Hz/rtHz")
print(f"{c}: flicker, output frequency noise at 100 kHz: " + "; ".join(txt) + f"; sum {np.sqrt(tot):.0f} Hz/rtHz", flush=True); Fl = tot
# ---- thermal: impulse sensitivity of node O1P
T = 1 / f0; x = cross(W0); t0 = x[x > 12e-9][0]; M = 20; Q = 0.4e-15; w = 20e-12; R = {}
for i in range(M):
    a = t0 + i * T / M
    for s in (1, -1): R[i, s] = ex.submit(sim, f"is_{i}_{'p' if s > 0 else 'm'}", net, f"Iq 0 O1P PWL(0 0 {a - w / 2 - 1e-12:.6e} 0 {a - w / 2:.6e} {s * Q / w:.4e} {a + w / 2:.6e} {s * Q / w:.4e} {a + w / 2 + 1e-12:.6e} 0)", 26)
def late(W): y = cross(W); y = y[y > t0 + 9 * T]; return y[:4]
wr = lambda d: (d + T / 2) % T - T / 2          # the same crossing in both runs
G = np.array([np.mean([wr(a - b) for a, b in zip(late(R[i, 1].result()), late(R[i, -1].result()))]) / (2 * Q * (1 + 1e-12 / w)) for i in range(M)])     # s per C
ph = t0 + np.arange(M) * T / M; V = lambda n, t: np.interp(t, W0[:, 0], W0[:, n]); idx = {"O1P": 1, "O1N": 2, "O2P": 3, "O2N": 4, "O3P": 5, "O3N": 6, "O4P": 7, "O4N": 8}; Si = np.zeros(M); who = {}
for k, L in TY.items():
    for l in L:
        m = ring.match(l); d, g, s = (m.group(j).split(".")[0] for j in (2, 3, 4)); dr = d if re.match(r"O\d[PN]$", d) else s
        if dr != "O1P": continue
        vo, vg = V(idx["O1P"], ph), V(idx[g], ph); a = dev(k[0], k[1], np.clip(VV - vg if k[0] == "p" else vg, 0, None), np.clip(VV - vo if k[0] == "p" else vo, 0, None), (1e9, 3e9)); Si += a[:, 1] ** 2; who[k] = a[:, 1] ** 2
D = 8 * 0.5 * np.mean(Si * G ** 2); Sw = 2 * D * (2 * f0) ** 2            # s^2/s; one-sided frequency noise of the output (Hz^2/Hz)
print(f"{c}: impulse sensitivity at O1P (ps per fC): " + " ".join(f"{g * 1e-3:+.2f}" for g in G) + "; channel noise (pA/rtHz): " + " ".join(f"{np.sqrt(s) * 1e12:.0f}" for s in Si)); print(f"{c}: thermal, output frequency noise {np.sqrt(Sw):.0f} Hz/rtHz = {10 * np.log10(Sw / 2e12):.1f} dBc/Hz at 1 MHz; flicker {np.sqrt(Fl):.0f} Hz/rtHz at 100 kHz", flush=True)
json.dump(dict(f0=f0, white=Sw, flicker_100k=Fl, sens={f"{k[0]}{k[1]}": v for k, v in S.items()}, G=G.tolist(), Si=Si.tolist()), open(f"{P}/sim/psrr/vconoise_{c}.json", "w"), indent=1)
