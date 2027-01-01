"""Noise of a regulator netlist with the poly resistors as plain resistors of the same value (the PDK's behavioural ones make no noise in ngspice).  import regn3; f, n, info = regn3.noise(NET, SUB, corner)"""
import json, os, re, subprocess, sys
import numpy as np
P = "/foss/designs/pll_compact"; O = P + "/sim/psrr/rn3"; os.makedirs(O, exist_ok=True); S = P + "/sim"
LIB = {"ff-40": ("ff", -40), "tt27": ("typical", 27), "tt50": ("typical", 50), "ss50": ("ss", 50)}; RV = {"ff-40": 2655, "tt27": 2641, "tt50": 2626, "ss50": 2638}; LK = {c: json.load(open(f"{P}/calfix6/paper/cold/cold_{c}.json")) for c in LIB}
REG = P + "/calfix7/tree/build/spice/macros/E03_VCO_REG_L.spice"
open(O + "/.spiceinit", "w").write("set ngbehavior=hsa\nset num_threads=1\n")
def libs(c): lib = LIB[c][0]; return "\n".join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
def K_(c):
    V = np.loadtxt(f"{S}/lock/vcovddH_{c}.txt"); v0 = LK[c]["VDD_VCO"]; u = 1e9 if V[0, 1] < 1e3 else 1; K = (np.interp(v0 + 0.03, V[:, 0], V[:, 1]) - np.interp(v0 - 0.03, V[:, 0], V[:, 1])) / 0.06 * u; return K * (2 if np.interp(v0, V[:, 0], V[:, 1]) * u < 2e9 else 1)
_r = {}
def rpoly(c):      # ohm of a 1 um wide strip: (per um, ends)
    if c not in _r:
        sp = f"{O}/r_{c}.sp"; open(sp, "w").write(f'r\n.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"\n{libs(c)}\n.temp {LIB[c][1]}\nV1 a 0 0.1\nX1 a 0 0 ppolyf_u_1k r_width=1u r_length=10u\nV2 b 0 0.1\nX2 b 0 0 ppolyf_u_1k r_width=1u r_length=20u\nV3 d 0 0.1\nX3 d 0 0 ppolyf_u_1k r_width=2u r_length=20u\n.control\nop\nprint i(v1) i(v2) i(v3)\nquit\n.endc\n.end\n'); r = subprocess.run(["ngspice", "-b", sp], capture_output=True, text=True, cwd=O); i = [abs(float(x)) for x in re.findall(r"i\(v\d\) = (\S+)", r.stdout)]; a, b, d = (0.1 / x for x in i); _r[c] = ((b - a) / 10, 2 * a - b, d)
    return _r[c]
def plain(txt, c):
    k, e, _ = rpoly(c)
    def f(m):
        L, w = float(m.group(5)), float(m.group(4)); we = w + 0.0 * w; return f"R{m.group(1)} {m.group(2)} {m.group(3)} {(k * L * (1 - 2 * 0.0148) / (w - 2 * 0.0148) + e / w):.6g}"
    return re.sub(r"^X(\S+) (\S+) (\S+) \S+ ppolyf_u_1k r_width=([\d.]+)u r_length=([\d.]+)u.*$", f, txt, flags=re.M)
def noise(NET, SUB, c, extra="", ports="VIN VCTRL VOUT 0", fmax="1g", vin=3.3, tag=None, contrib=None, ac=False, txt=None):
    tag = tag or SUB; t = plain(txt if txt is not None else open(NET).read(), c); f = f"{O}/{tag}_{c}"; open(f + ".inc", "w").write(t)
    cb = "" if not contrib else "".join(f"noise v(vout) Vin lin 3 {0.95 * q:g} {1.05 * q:g} 1\nsetplot noise{4 + 2 * i}\nprint all > {f}_c{i}.txt\n" for i, q in enumerate(contrib))
    open(f + ".sp", "w").write(f"""regulator noise {c}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs(c)}
.include "{f}.inc"
.temp {LIB[c][1]}
.options sparse reltol=1e-4 abstol=1e-13 vntol=1e-7 itl1=500
Vin VIN 0 DC {vin} AC 1
Vct VCTRL 0 DC {LK[c]['VCTRL']:.4f}
XR {ports} {SUB}
RL VOUT 0 {RV[c]}
CL VOUT 0 2p
{extra}
.nodeset v(vout)={LK[c]['VDD_VCO']:.3f}
.control
set noaskquit
op
print v(vout) i(vin)
noise v(vout) Vin dec 20 100 {fmax}
setplot noise1
wrdata {f}_n.txt onoise_spectrum
{cb}{'ac dec 20 100 1g' + chr(10) + 'wrdata ' + f + '_ac.txt v(vout)' + chr(10) if ac else ''}quit
.endc
.end
"""); r = subprocess.run(["ngspice", "-b", f + ".sp"], capture_output=True, text=True, cwd=O); open(f + ".log", "w").write(r.stdout + r.stderr); m = dict(re.findall(r"^(v\(vout\)|i\(vin\)) = (\S+)", r.stdout, re.M)); a = np.loadtxt(f + "_n.txt"); return a[:, 0], a[:, 1], {"vout": float(m["v(vout)"]), "iin_mA": -1e3 * float(m["i(vin)"])}
def rms(f, n, K, hp, T=1e-6):
    g = np.geomspace(f[0], f[-1], 100001); y = (K * np.interp(g, f, n)) ** 2 * (g / hp) ** 2 / (1 + (g / hp) ** 2) * np.sinc(g * T) ** 2; return float(np.sqrt(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(g))))
if __name__ == "__main__":
    for c in LIB:
        f, n, i = noise(REG, "E03_VCO_REG_L", c); at = lambda x: np.interp(x, f, n) * 1e9; K = K_(c); print(f"{c}: resistor {rpoly(c)[0]:.0f} ohm/um + {rpoly(c)[1]:.0f}; {i}; nV/rtHz " + ", ".join(f"{k} {at(x):.0f}" for k, x in (("10k", 1e4), ("30k", 3e4), ("100k", 1e5), ("300k", 3e5), ("1M", 1e6), ("10M", 1e7))) + f"; K {K / 1e9:.2f} GHz/V; L(1 MHz) {10 * np.log10((K * at(1e6) * 1e-9) ** 2 / 2e12):.0f} dBc/Hz; whole bits {rms(f, n, K, 12e3) / 1e3:.0f} kHz rms (faster than 30 kHz: {rms(f, n, K, 30e3) / 1e3:.0f})", flush=True)
