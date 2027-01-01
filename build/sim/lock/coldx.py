"""Lock numbers and plot rows of one cold start run: lock time from the divider's output edges (10-period average, first time after which it
stays within +-50 kHz of 2402 MHz), rows = 1 us average of the VCO frequency every 0.5 us.
   python3 coldx.py CORNER RUN OUTDIR      (RUN: folder in sim/lock with out.txt / ref.txt / pad.txt, or with wave.raw from lockstream.py)
Writes OUTDIR/cold_<corner>.csv, cold_<corner>_zoom.csv (error of the 10-period average, one point per period) and cold_<corner>.json.
Also reports the lost cycles after lock (reference against feedback edges).  end_kHz: mean error of the last 50 periods."""
import csv, json, os, sys
import numpy as np
c, run, out = sys.argv[1:4]; d = f"/foss/designs/pll_compact/sim/lock/{run}"
if os.path.exists(d + "/wave.raw"):
    h = open(d + "/wave.raw", "rb").read(20000); i = h.index(b"Binary:\n") + 8; s = h[:i].decode("latin1").splitlines(); nv = int([x for x in s if x.startswith("No. Variables:")][0].split(":")[1]); k = s.index("Variables:")
    names = [x.split()[1].lower() for x in s[k + 1:k + 1 + nv]]; n = (os.path.getsize(d + "/wave.raw") - i) // (8 * nv); W = np.memmap(d + "/wave.raw", "<f8", "r", i, (n, nv)); col = lambda a: np.array(W[:, names.index(a)])
    t = col("time"); vc, vv, f = col("v(vctrl)"), col("v(vdd_vco)"), 2 * col("v(nn)") * col("v(ff)"); tr, ref, fb = t, col("v(ref)"), col("v(fb)"); tp, pf = t, col("v(pfdfb)")
else:
    a = np.loadtxt(d + "/out.txt", usecols=(0, 1, 3, 5)); t, vc, vv, f = a.T; a = np.loadtxt(d + "/ref.txt", usecols=(0, 1, 3)); tr, ref, fb = a.T; a = np.loadtxt(d + "/pad.txt", usecols=(0, 7)); tp, pf = a.T; del a
def edges(t, v, th=1.65):
    i = np.where((v[:-1] < th) & (v[1:] >= th))[0]; return t[i] + (th - v[i]) * (t[i + 1] - t[i]) / (v[i + 1] - v[i])
e = edges(tr, fb, 0.5 * fb.max()); e = e[e > 13e-6]; N = 10; tf = 0.5 * (e[N:] + e[:-N]) * 1e6; ef = (2.402e9 * N * 1e-6 / (e[N:] - e[:-N]) - 2.402e9) / 1e3
bad = np.where(np.abs(ef) > 50)[0]; locked = len(bad) == 0 or bad[-1] < len(ef) - 1; ts = float(tf[bad[-1] + 1]) if len(bad) and locked else (float(tf[0]) if not len(bad) else None)
w1 = np.where(np.abs(ef) > 1000)[0]; t1 = float(tf[w1[-1] + 1]) if len(w1) and w1[-1] < len(ef) - 1 else None
tu = np.arange(0, t[-1] * 1e6, 0.02); k = 50; fa = np.convolve(np.interp(tu, t * 1e6, f), np.ones(k) / k, mode="same"); fa[:k // 2] = np.nan; fa[-k // 2:] = np.nan; va, vb = np.interp(tu, t * 1e6, vc), np.interp(tu, t * 1e6, vv)
with open(f"{out}/cold_{c}.csv", "w", newline="") as h:
    w = csv.writer(h)
    for i in range(0, len(tu), 25):
        if not np.isnan(fa[i]): w.writerow([c, f"{tu[i]:.2f}", f"{fa[i] / 1e9:.6f}", f"{(fa[i] - 2.402e9) / 1e3:.1f}", f"{va[i]:.4f}", f"{vb[i]:.4f}"])
open(f"{out}/cold_{c}_zoom.csv", "w").write("".join(f"{c},{a:.2f},{b:.1f}\n" for a, b in zip(tf, ef) if a > 100))
r = dict(corner=c, run=run, end_us=float(t[-1] * 1e6), lock_us=ts, within_1MHz_us=t1, peak_GHz=float(2.402 + ef.max() / 1e6), low_GHz=float(2.402 + ef[(tf > 20)].min() / 1e6), end_kHz=float(ef[-min(50, len(ef) // 4):].mean()), end_spread_kHz=[float(ef[-min(50, len(ef) // 4):].min()), float(ef[-min(50, len(ef) // 4):].max())], VCTRL=float(va[-600:-30].mean()), VDD_VCO=float(vb[-600:-30].mean()))
if ts:
    er, ep = edges(tr, ref), edges(tp, pf); z = ts * 1e-6; a, b = er[(er > z) & (er < t[-1] - 1e-6)], ep[(ep > z) & (ep < t[-1] - 1e-6)]; m = min(len(a), len(b)); off = np.array([(ep[np.argmin(np.abs(ep - x))] - x) * 1e9 for x in a[-30:]]); r.update(ref_edges=len(a), fb_edges=len(b), lost=abs(len(a) - len(b)) > 1, offset_ns=[float(off.min()), float(off.max())], max_edge_diff_ns=float(np.abs(a[:m] - b[:m]).max() * 1e9))
json.dump(r, open(f"{out}/cold_{c}.json", "w"), indent=1); print(json.dumps(r))
