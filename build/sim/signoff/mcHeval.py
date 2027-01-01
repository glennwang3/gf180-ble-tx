"""RF mismatch runs mcH_<corner>_s<seed> and supply runs rfH30 / rfH315 / rfH36_<corner> (mcH.sh): does the output follow the VCO, does the prescaler divide by 33 in
every period (limits as in so_report.py), and the spread of frequency, power, half line and supply current.      python3 mcHeval.py [OUT.json]"""
import glob, io, json, os, re, subprocess, sys
import numpy as np
S = "/foss/designs/pll_compact/sim"; sys.path[:0] = [S, S + "/signoff"]
from rawread import read_raw
import presc_full as pf
B = S + "/bars"; C = ("ff-40", "tt27", "tt50", "ss50"); os.chdir(B)
assert subprocess.run([sys.executable, S + "/signoff/presc_full.py"], capture_output=True).returncode == 0, "presc_full self-test"
def one(t):
    q = subprocess.run([sys.executable, "quickres.py", t], capture_output=True, text=True).stdout.strip().splitlines(); q = q[-1] if q else "no result"
    if "FAILED" in q or not os.path.exists(t + "/result.json"): return dict(run=t, ok=False, why=q[:160])
    R = json.load(open(t + "/result.json"))["rows"][-1]; w = read_raw(t + "/wave.raw"); w = w[0] if isinstance(w, tuple) else w; w = {k: np.real(v) for k, v in w.items()}; r = pf.ratios(w)
    tt = w["time"]; g = np.arange(0.4 * tt[-1], tt[-1] - 1e-9, 4e-12); G = lambda n: np.interp(g, tt, w[f"v({n})"]); x = G("core_clk") - G("gpre"); x -= 0.5 * (x.max() + x.min()); z = np.nonzero((x[:-1] < 0) & (x[1:] >= 0))[0]
    zc = g[z] - x[z] * 4e-12 / (x[z + 1] - x[z]); ph = np.interp(g, zc, 2 * np.pi * np.arange(len(zc))); m = (g > zc[1]) & (g < zc[-2]); o = G("out") - G("out").mean(); h = np.hanning(len(o[m])); lev = lambda k: 2 * np.abs((o[m] * h * np.exp(-1j * k * ph[m])).sum()) / h.sum()
    a2, a1 = lev(2), lev(1); f6 = 2 * (len(zc) - 1) / (zc[-1] - zc[0]) / 1e9
    return dict(run=t, ok="FOLLOWS" in q and pf.ok(r), follows="FOLLOWS" in q, periods=len(r), ratio=[float(r.min()), float(r.max())] if len(r) else None, f=f6, P=10 * np.log10(a2 ** 2 / 2 / 100 / 1e-3), half=20 * np.log10(a1 / a2), I3=R.get("I_3V3_mA"), IPA=R.get("I_PA_mA"), VCO=R["VDD_VCO"], VT=R["VTUNE"])
out = {}
for c in C:
    L = sorted((d for d in glob.glob(f"mcH_{c}_s*") if os.path.isdir(d)), key=lambda d: int(d.rsplit("s", 1)[1])); rr = [one(t) for t in L if os.path.exists(t + "/result.json") or os.path.exists(t + ".out") and "FAILED" in open(t + ".out").read()]; out[c] = rr; good = [x for x in rr if x["ok"]]
    print(f"{c}: {len(good)} of {len(rr)} pass"); 
    for x in rr:
        if not x["ok"]: print("   NOT OK:", x)
    if good:
        s = lambda k: f"{min(x[k] for x in good):.3f} .. {max(x[k] for x in good):.3f}"; print(f"   f {s('f')} GHz (sd {1e3 * np.std([x['f'] for x in good], ddof=1) if len(good) > 1 else float('nan'):.1f} MHz), P {s('P')} dBm, half {s('half')} dBc, I_3V3 {s('I3')} mA, I_PA {s('IPA')} mA, VDD_VCO {s('VCO')} V, VTUNE {s('VT')} V, /{min(x['ratio'][0] for x in good):.3f} .. {max(x['ratio'][1] for x in good):.3f}, {min(x['periods'] for x in good)}+ periods")
for v in ("30", "315", "36"):
    for c in C:
        t = f"rfH{v}_{c}"
        if os.path.exists(t + "/result.json"): x = one(t); out[t] = x; print(t, {k: (round(a, 3) if isinstance(a, float) else a) for k, a in x.items() if k != "run"})
if len(sys.argv) > 1: json.dump(out, open(sys.argv[1], "w"), indent=1)
