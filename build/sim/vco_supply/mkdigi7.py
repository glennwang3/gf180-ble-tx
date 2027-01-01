"""Supply current for a data run: DAC part with the run's own codes (dac.sp of txH_<c>, repeated with the supply current saved) + UART / modulator current of a real packet (pad-to-pad run),
   clock edges lined up with the code slots.      python3 mkdigi7.py CORNER OUTDIR [LEAD_us]     -> OUTDIR/idig.pwl, digi.json"""
import json, os, re, subprocess, sys
import numpy as np
c, D = sys.argv[1:3]; LE = float(sys.argv[3]) * 1e-6 if len(sys.argv) > 3 else 0.25e-6; S = "/foss/designs/pll_compact/sim"; H = f"{S}/bars/txH_{c}"; os.makedirs(D, exist_ok=True); m = json.load(open(H + "/meta.json")); TS = m["TS"]; codes = np.loadtxt(H + "/codes.txt"); T = TS + len(codes) * 125e-9
s = open(H + "/dac.sp").read(); assert s.count("save v(dac_m) v(vtune)\n") == 1 and s.count("write dac.raw v(dac_m) v(vtune)\n") == 1
s = s.replace("save v(dac_m) v(vtune)\n", "save v(dac_m) v(vtune) i(vmain)\n").replace("write dac.raw v(dac_m) v(vtune)\n", "write daci.raw v(dac_m) v(vtune) i(vmain)\n"); open(D + "/daci.sp", "w").write(s); open(D + "/.spiceinit", "w").write("set ngbehavior=hsa\n")
if not os.path.exists(D + "/daci.raw"):
    with open(D + "/log_daci.txt", "w") as f: subprocess.run(["nice", "-n", "5", "ngspice", "-b", "daci.sp"], cwd=D, stdout=f, stderr=subprocess.STDOUT)
h = open(D + "/daci.raw", "rb").read(4000); i = h.index(b"Binary:\n") + 8; x = h[:i].decode("latin1").splitlines(); nv = int([y for y in x if y.startswith("No. Variables:")][0].split(":")[1]); k = x.index("Variables:"); nm = [y.split()[1].lower() for y in x[k + 1:k + 1 + nv]]; R = np.fromfile(D + "/daci.raw", "<f8", offset=i).reshape(-1, nv); t = R[:, 0]; assert t[-1] > 0.999 * T, t[-1]
old = np.loadtxt(H + "/dac_m.txt"); dm = np.interp(old[:, 0], t, R[:, nm.index("v(dac_m)")]) - old[:, 1]
dt = 0.5e-9; g = np.arange(TS - LE, T, dt); ic = -R[:, nm.index("i(vmain)")]; q = np.concatenate([[0], np.cumsum(0.5 * (ic[1:] + ic[:-1]) * np.diff(t))]); e = np.append(g, g[-1] + dt) - 0.5 * dt; idac = np.diff(np.interp(e, t, q)) / dt
z = np.load(S + "/psrr/split.npz"); iu = z["itot"] - z["idac"]; n = len(g); assert n <= len(iu), (n, len(iu)); iu = iu[:n]           # sample 0 of the packet piece = a clock edge, as TS - LE (LE = whole slots)
base = np.percentile(idac, 1) - 20e-6; y = (idac - base) + (iu - iu.mean() + 180e-6); mean = float(y.mean())
def thin(t, y, tol):
    q = np.ones(len(y), bool); q[1:-1] = (np.abs(y[1:-1] - y[:-2]) > tol) | (np.abs(y[2:] - y[1:-1]) > tol); return t[q], y[q]
a, b = thin(g, y, 1e-6); P = [(0, mean), (g[0] - 1e-9, mean)] + list(zip(a, b)); open(D + "/idig.pwl", "w").write(" ".join((f"{p:.7e}" if p else "0") + f" {v:.4e}" for p, v in P))
sl = lambda u: u[int(LE / dt + .5):][:len(codes) * 250].reshape(-1, 250).mean(1) * 1e6; u = sl(idac); cc = np.corrcoef(u[3:-1], codes[3:-1])[0, 1]
js = dict(corner=c, mean_uA=mean * 1e6, dac_slot_sd_uA=float(sl(idac).std()), logic_slot_sd_uA=float(sl(iu).std()), points=len(P), dac_m_diff_uV=float(np.abs(dm).max() * 1e6)); json.dump(js, open(D + "/digi.json", "w")); print(js, "DAC current against the code: correlation %.2f" % cc)
