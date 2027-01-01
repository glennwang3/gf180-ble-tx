"""noise7.py with VCTRL held where the loop filter holds it: against the ground of its 10 pF capacitor (node lfg), not against the regulator's ground.
   python3 noise9.py new CORNER        (starts from the operating point: the new regulator follows VCTRL with about 1.5 us)

Supply noise of the DAC and the logic on the VCO supply, time domain, for a layout whose loop partition was extracted by prep7.sh (wiring-only ground).  The DAC's current is drawn at the
bias block (TRKDAC hangs there), the logic's at the UART / glue_a, both from a real packet (dacsplit.py).      python3 noise7.py old|new CORNER"""
import json, math, os, re, subprocess, sys
import numpy as np
P = "/foss/designs/pll_compact"; S = P + "/sim"; F = P + "/calfix8"; O = S + "/psrr"; v, c = sys.argv[1:3]; D = f"{F}/wire/{v}_loop"
N = {"VDD": [], "VSS": []}; net = open(D + "/c.spice").read(); used = set(re.findall(r"\bV(?:SS|DD)\.[nt]\d+\b", net))
for l in open(D + "/LOOP_PART.res.ext"):
    if l.startswith("rnode "):
        p = l.split(); nm = p[1].strip('"'); r = nm.split(".")[0]
        if r in N and nm in used: N[r].append((nm, int(p[4]) * 0.005, int(p[5]) * 0.005))
def near(r, x, y): return min((math.hypot(a[1] - x, a[2] - y), a[0]) for a in N[r])
W = {"regv": ("VDD", -62.34, -145.78), "regg": ("VSS", -74.34, -148.78), "vcog": ("VSS", -3.74, -5.94), "dacv": ("VDD", -75.10, 107.30), "dacg": ("VSS", -75.10, 87.30)}
W.update({"txv": ("VDD", -279.38, 123.74), "txg": ("VSS", -279.38, 127.04)})      # glue_a: same wires as the UART
K = {k: near(*q) for k, q in W.items()}; lg = sorted(re.findall(r"^X\S+ (VSS\.t\d+) VCTRL\.t\d+ cap_mim", net, re.M))[0]; K["lfg"] = (0.0, lg); print(v, {k: f"{n} {d:.1f} um" for k, (d, n) in K.items()}, flush=True); keep = [n for _, n in K.values()]; assert len(set(keep)) == len(keep), keep; assert all(d < 6.5 for d, _ in K.values()), K
NET = f"{D}/LOOP_m.spice"
if not os.path.exists(NET):
    for cmd in (["python3", S + "/signoff/rreduce.py", D + "/c.spice", D + "/rm.spice", "LOOP_PART"] + keep, ["python3", S + "/lock/mosq.py", D + "/rm.spice", D + "/sm.spice"]):
        r = subprocess.run(cmd, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-500:]
    t = open(D + "/sm.spice").read(); m = re.search(r"^\.subckt LOOP_PART .*$", t, re.M); t = t.replace(m.group(0), m.group(0) + " " + " ".join(keep), 1)
    for k in keep: assert len(re.findall(r"(?<=\s)" + re.escape(k) + r"(?=\s)", t)) > 1, k
    open(NET + f".{c}", "w").write(t); os.replace(NET + f".{c}", NET)
os.chdir(O); s = open(f"dn_{c}_board.sp").read(); z = np.load("split.npz"); TS, TL = 2.2e-6, 5e-6; k = z["t"] < TL; t, idac, iu = z["t"][k], z["idac"][k], (z["itot"] - z["idac"])[k]
def pwl(y):
    q = np.ones(len(y), bool); q[1:-1] = (np.abs(y[1:-1] - y[:-2]) > 1e-6) | (np.abs(y[2:] - y[1:-1]) > 1e-6); w = [f"0 {y.mean():.4e}", f"{TS - 1e-9:.6e} {y.mean():.4e}"] + [f"{a + TS:.6e} {b:.4e}" for a, b in zip(t[q], y[q])]
    return "PWL(" + "".join(("\n+ " if i % 12 == 0 else " ") + x for i, x in enumerate(w)) + ")"
tag = f"n9_{v}_{c}"; d = re.sub(r'\.include ".*LOOP_tx\.spice"', f'.include "{NET}"', s); PN = {"VDD_VCO": "VDD_VCO", "VDD": "vddp", "VSS": "vssp", "UPB": "UPB", "DN": "DN", "CP_IBIAS": "IB", "TAIL_BIAS": "TB", "REF_1M": "REF", "FB_1M": "FB", "VCTRL": "VCTRL", "CLK_8M": "CLKP", "RST_N": "RSTP", "FDBK_IN": "FDIN", "FDBK_OE": "FDOE", "FDBK_OUT": "FDOUT", "PFD_FB": "PFDFB", **{n: k for k, (_, n) in K.items()}}
ports = re.search(r"^\.subckt LOOP_PART (.*)$", open(NET).read(), re.M).group(1).split(); assert set(ports) == set(PN), set(ports) ^ set(PN)       # by name: the port order differs between extractions
d = re.sub(r"^XL .*$", "XL " + " ".join(PN[q] for q in ports) + " LOOP_PART", d, flags=re.M)
d = re.sub(r"^Itx .*$", lambda m: f"Idac dacv dacg {pwl(idac)}\nIlog txv txg {pwl(iu)}", d, flags=re.M)
d = re.sub(r"\.control.*?\.endc", f".control\nset noaskquit\nsave v(vdd_vco) v(vcog) v(regv) v(regg) v(dacv) v(dacg) v(txv) v(txg) v(lfg)\ntran 0.5n {(TS + TL) * 1e9:.0f}n 0 0.5n\nwrdata {tag}.txt v(vdd_vco) v(vcog) v(regv) v(regg) v(dacv) v(dacg) v(txv) v(txg) v(lfg)\nquit\n.endc", d, flags=re.S); d = re.sub(r"^Vct VCTRL regg DC (\S+)", r"Vct VCTRL lfg DC \1", d, flags=re.M); assert "Vct VCTRL lfg DC" in d; lk = json.load(open(f"{P}/calfix6/paper/cold/cold_{c}.json")); d = d.replace(".control\n", f".nodeset v(vdd_vco)={lk['VDD_VCO']:.3f} v(vctrl)={lk['VCTRL']:.3f}\n.control\n", 1); open(tag + ".sp", "w").write(d)
r = subprocess.run(["ngspice", "-b", tag + ".sp"], capture_output=True, text=True); open(tag + ".log", "w").write(r.stdout + r.stderr); a = np.loadtxt(tag + ".txt"); tt = a[:, 0]; V = lambda i: a[:, 2 * i + 1]; vv = V(0) - V(1)
vt = np.loadtxt(f"{S}/lock/vcovddH_{c}.txt"); g = np.arange(TS + 0.5e-6, TS + TL - 1e-9, 0.25e-9); I = lambda y: np.interp(g, tt, y); fr = np.interp(I(vv), vt[:, 0], vt[:, 1]) * (1e9 if vt[0, 1] < 1e3 else 1); fr *= 2 if fr.mean() < 2e9 else 1; fr -= fr.mean()
n = len(g) // 500 * 500; sl = fr[:n].reshape(-1, 500).mean(1); bit = sl[:len(sl) // 8 * 8].reshape(-1, 8).mean(1); ph = 2 * np.pi * np.cumsum(fr) * 0.25e-9; w = np.hanning(len(ph)); X = np.abs(np.fft.fft(np.exp(1j * ph) * w)) / w.sum(); qf = np.fft.fftfreq(len(ph), 0.25e-9); lev = lambda fo, b=0.3e6: 20 * np.log10(max(X[np.abs(qf - fo) < b].max(), X[np.abs(qf + fo) < b].max()) / X[np.abs(qf) < b].max())
res = dict(slot_rms=sl.std() / 1e3, slot_max=np.abs(sl).max() / 1e3, bit_rms=bit.std() / 1e3, bit_max=np.abs(bit).max() / 1e3, lines={x: lev(x * 1e6) for x in (1, 2, 4, 8, 16, 32)}, reg_pp=np.ptp(I(V(2) - V(3))) * 1e3, reg_mean=(I(V(2) - V(3))).mean(), dac_mean=(I(V(4) - V(5))).mean(), dac_gnd=(I(V(5) - V(1))).mean() * 1e3, tx_mean=I(V(6) - V(7)).mean())
json.dump({k: (v_ if not isinstance(v_, np.floating) else float(v_)) for k, v_ in res.items()}, open(tag + ".json", "w"), default=float)
assert abs(I(vv).mean() - json.load(open(f"{P}/calfix6/paper/cold/cold_{c}.json"))["VDD_VCO"]) < 0.1, ("wrong operating point", I(vv).mean())
print(f"{v} {c}: 125 ns slots rms {res['slot_rms']:.0f} kHz, max {res['slot_max']:.0f}; whole bits rms {res['bit_rms']:.1f}, max {res['bit_max']:.1f} kHz; lines (dBc) " + ", ".join(f"{x} MHz {y:+.0f}" for x, y in res["lines"].items()) + f"; regulator supply {res['reg_mean']:.4f} V, ripple {res['reg_pp']:.1f} mVpp; DAC / bias supply {res['dac_mean']:.4f} V, its ground {res['dac_gnd']:+.1f} mV against the VCO's; logic supply {res['tx_mean']:.4f} V; loop filter ground against the regulator's: mean {I(V(8) - V(3)).mean() * 1e3:+.2f} mV, {np.ptp(I(V(8) - V(3))) * 1e3:.1f} mVpp, slots of 125 ns {I(V(8) - V(3))[:n].reshape(-1, 500).mean(1).std() * 1e6:.0f} uV rms", flush=True)
