"""The regulator as extracted from the layout (loop partition with all wiring, resistances and REG_CAPS): noise, supply rejection, response to VCTRL, output impedance, load and supply steps.
Poly resistors are replaced by plain resistors of the same value for the noise (the PDK's make none in ngspice).      python3 regpex.py CORNER[,..] [new|old]      -> sim/psrr/regpex/"""
import json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/calfix7"); import regn3 as R, ber
P = "/foss/designs/pll_compact"; S = P + "/sim"; O = S + "/psrr/regpex"; os.makedirs(O, exist_ok=True); os.chdir(O); open(".spiceinit", "w").write("set ngbehavior=hsa\nset num_threads=1\n")
v = sys.argv[2] if len(sys.argv) > 2 else "new"; NET = {"new": P + "/calfix8/wire/new_loop/LOOP_lock.spice", "old": P + "/calfix7/wire/new_loop/LOOP_lock.spice"}[v]; RING = {"ff-40": (22.0, 85.0), "tt27": (18.0, 68.0), "tt50": (18.0, 66.0), "ss50": (17.0, 62.0)}
for c in RING:
    if os.path.exists(f"{S}/psrr/vconoise_{c}.json"): j = json.load(open(f"{S}/psrr/vconoise_{c}.json")); RING[c] = (j["white"] ** .5, j["flicker_100k"] ** .5)
t0 = re.sub(r"\n\+", " ", open(NET).read()); ports = re.search(r"^\.subckt LOOP_PART (.*)$", t0, re.M).group(1); out = {}
def plain(c):
    k, e, _ = R.rpoly(c); n = 0
    def f(m):
        L, w = float(m.group(6)), float(m.group(5)); return f"R{m.group(1)} {m.group(2)} {m.group(3)} {(k * L * (1 - 2 * 0.0148) / (w - 2 * 0.0148) + e / w):.6g}"
    return re.subn(r"^X(\S+) (\S+) (\S+) (\S+) ppolyf_u_1k r_width=([\d.]+)u r_length=([\d.]+)u.*$", f, t0, flags=re.M)
for c in sys.argv[1].split(","):
    t, n = plain(c); inc = f"{O}/net_{v}_{c}.inc"; open(inc, "w").write(t); lk = R.LK[c]; base = f"""regulator, extracted ({v}) {c}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{R.libs(c)}
.include "{inc}"
.temp {R.LIB[c][1]}
OPTS
Vdd VDD 0 VDDSRC
Vclk CLKP 0 0
Vrst RSTP 0 3.3
Vfd FDIN 0 0
Vfb FB 0 0
CPADA FDOUT 0 10f
CPADE FDOE 0 10f
XL VDD_VCO VDD 0 UPB DN IB TB REF FB VCTRL CLKP RSTP FDIN FDOE FDOUT PFDFB LOOP_PART
Vct VCTRL 0 VCSRC
RVCO VDD_VCO 0 {R.RV[c]}
CVCO VDD_VCO 0 2p
ILOAD
.nodeset v(vdd_vco)={lk['VDD_VCO']:.3f} v(tb)=2.306
"""
    assert ports.split() == "VDD_VCO VDD VSS UPB DN CP_IBIAS TAIL_BIAS REF_1M FB_1M VCTRL CLK_8M RST_N FDBK_IN FDBK_OE FDBK_OUT PFD_FB".split(), ports
    sp = ".options sparse reltol=1e-3 abstol=1e-12 vntol=1e-6 itl1=500 rshunt=1e15"; kl = sp.replace("sparse", "klu")
    fill = lambda opt, vdd, vct, il: base.replace("OPTS", opt).replace("VDDSRC", vdd).replace("VCSRC", vct).replace("ILOAD", il)
    f1 = f"n_{v}_{c}"; open(f1 + ".sp", "w").write(fill(sp, "DC 3.3 AC 1", f"DC {lk['VCTRL']:.4f}", "") + f".control\nset noaskquit\nop\nprint v(vdd_vco) v(vctrl)\nnoise v(vdd_vco) Vdd dec 8 1k 100meg\nsetplot noise1\nwrdata {f1}.txt onoise_spectrum\nquit\n.endc\n.end\n")
    f2 = f"a_{v}_{c}"; a = [fill(kl, "DC 3.3 AC 1", f"DC {lk['VCTRL']:.4f}", ""), fill(kl, "DC 3.3", f"DC {lk['VCTRL']:.4f} AC 1", ""), fill(kl, "DC 3.3", f"DC {lk['VCTRL']:.4f}", "ILO 0 VDD_VCO DC 0 AC 1")]
    for i, d in enumerate(a): open(f"{f2}_{i}.sp", "w").write(d + f".control\nset noaskquit\nac dec 20 100 1g\nwrdata {f2}_{i}.txt v(vdd_vco)\nquit\n.endc\n.end\n")
    f3 = f"t_{v}_{c}"; open(f3 + ".sp", "w").write(fill(kl, "PWL(0 3.3 6u 3.3 6.01u 3.35)", f"PWL(0 {lk['VCTRL']:.4f} 9u {lk['VCTRL']:.4f} 9.01u {lk['VCTRL'] + 0.02:.4f})", "ILO VDD_VCO 0 PWL(0 0 3u 0 3.001u 200u)") + f".control\nset noaskquit\nsave v(vdd_vco)\ntran 1n 16u 0 2n\nwrdata {f3}.txt v(vdd_vco)\nquit\n.endc\n.end\n")
    pr = [subprocess.Popen(["nice", "-n", "3", "ngspice", "-b", x + ".sp"], stdout=open(x + ".log", "w"), stderr=subprocess.STDOUT) for x in [f1, f3] + [f"{f2}_{i}" for i in range(3)]]; [p.wait() for p in pr]
    op = dict(re.findall(r"^v\((\w+)\) = (\S+)", open(f1 + ".log").read(), re.M)); q = np.loadtxt(f1 + ".txt"); f, nn = q[:, 0], q[:, 1]; K = R.K_(c); w, fl = RING[c]; tot = np.sqrt((K * nn) ** 2 + w ** 2 + fl ** 2 * (1e5 / f) ** .95); at = lambda x: np.interp(x, f, nn) * 1e9
    H = []
    for i in range(3): h = np.loadtxt(f"{f2}_{i}.txt"); H.append((h[:, 0], h[:, 1] + 1j * h[:, 2]))
    g = lambda i, x: abs(np.interp(x, H[i][0], H[i][1].real) + 1j * np.interp(x, H[i][0], H[i][1].imag)); pk = lambda i: (abs(H[i][1]).max(), H[i][0][np.argmax(abs(H[i][1]))] / 1e6); bw = H[1][0][np.nonzero(abs(H[1][1]) < abs(H[1][1][0]) / 2 ** .5)[0][0]]; ph = np.degrees(np.angle(np.interp(12e3, H[1][0], H[1][1].real) + 1j * np.interp(12e3, H[1][0], H[1][1].imag)))
    T = np.loadtxt(f3 + ".txt"); tt, vv = T[:, 0], T[:, 1]; seg = lambda a, b: vv[(tt > a) & (tt < b)]; st = []
    for a, b in ((3e-6, 6e-6), (6e-6, 9e-6), (9e-6, 16e-6)): y = seg(a, b - 1e-8); e = y[-50:].mean(); s0 = seg(a - 0.3e-6, a).mean(); d = y - e; z = np.nonzero(np.diff(np.sign(d)) != 0)[0]; st.append((1e3 * (e - s0), 1e3 * d.min(), 1e3 * d.max(), int(sum(abs(d[z[i]:z[i + 1]]).max() > 2e-4 for i in range(len(z) - 1)))))
    b = ber.run(f, tot ** 2, nb=1 << 19); out[c] = dict(vdd_vco=float(op["vdd_vco"]), noise={x: float(at(x)) for x in (1e4, 3e4, 1e5, 3e5, 1e6, 1e7)}, bits_reg=R.rms(f, K * nn, 1.0, 12e3) / 1e3, bits_all=R.rms(f, tot, 1.0, 12e3) / 1e3, ber=b["ber"], per=b["per"], psrr={x: float(g(0, x)) for x in (1e2, 1e5, 1e6, 1e7)}, psrr_peak=pk(0), vctrl_bw=float(bw), vctrl_phase_12k=float(ph), zout_peak=pk(2), steps=st)
    o = out[c]; print(f"{v} {c}: {n} poly resistors; VDD_VCO {o['vdd_vco']:.4f} V; noise (nV/rtHz) " + ", ".join(f"{k} {at(x):.0f}" for k, x in (("10k", 1e4), ("30k", 3e4), ("100k", 1e5), ("300k", 3e5), ("1M", 1e6), ("10M", 1e7))) + f"; per bit: regulator {o['bits_reg']:.0f}, with the ring {o['bits_all']:.0f} kHz rms; wrong bits {b['ber'] * 100:.3f} %, packets {b['per'] * 100:.1f} %\n     vdd -> VDD_VCO: DC {g(0, 100):.2f}, 1M {g(0, 1e6):.2f}, 10M {g(0, 1e7):.2f}, peak {pk(0)[0]:.2f} at {pk(0)[1]:.0f} MHz; VCTRL bandwidth {bw / 1e3:.0f} kHz, phase at 12 kHz {ph:.0f}; output impedance peak {pk(2)[0]:.0f} ohm at {pk(2)[1]:.0f} MHz\n     steps (final change, lowest, highest mV, swings over 0.2 mV): load 0.2 mA {tuple(round(float(x), 2) for x in st[0])}, vdd +50 mV {tuple(round(float(x), 2) for x in st[1])}, VCTRL +20 mV {tuple(round(float(x), 2) for x in st[2])}", flush=True)
    json.dump(out, open(f"regpex_{v}_{sys.argv[1].replace(',', '_')}.json", "w"), default=float, indent=1)
