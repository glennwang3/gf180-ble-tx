"""PLL lock of the submitted layout: the 200 us run (lockQ_<c>) and its continuation from the end state (lockR_<c>, lockR.sh) on one time axis, with the criteria of calfix6/paper/coldx.py:
10-period average of the divider's output within +-50 kHz of 2402 MHz until the end, and no lost cycle after that. Times count from the release of reset_n.   python3 lockeval8.py [CORNER ...]     -> lockeval8.json"""
import json, os, sys
import numpy as np
K = "/foss/designs/pll_compact/sim/lock/"


def load(run):
    f = K + run + "/wave.raw"; h = open(f, "rb").read(20000); i = h.index(b"Binary:\n") + 8; s = h[:i].decode("latin1").splitlines(); nv = int([x for x in s if x.startswith("No. Variables:")][0].split(":")[1]); k = s.index("Variables:")
    nm = [x.split()[1].lower() for x in s[k + 1:k + 1 + nv]]; n = (os.path.getsize(f) - i) // (8 * nv); W = np.memmap(f, "<f8", "r", i, (n, nv)); return {x: np.array(W[:, nm.index(x)]) for x in ("time", "v(ref)", "v(fb)", "v(rstp)", "v(vctrl)", "v(vdd_vco)", "v(upb)", "v(dn)")}


def ed(t, y):
    q = np.nonzero((y[:-1] < 1.65) & (y[1:] >= 1.65))[0]; return t[q] + (1.65 - y[q]) / (y[q + 1] - y[q]) * (t[q + 1] - t[q])


out = {}; N = 10
for c in sys.argv[1:] or ("ff-40", "tt27", "tt50", "ss50"):
    a = load("lockQ_" + c); t = a["time"]; r, e, t0 = ed(t, a["v(ref)"]), ed(t, a["v(fb)"]), ed(t, a["v(rstp)"])[0]; last, tail = a, None; joint = None
    if os.path.exists(K + f"lockR_{c}/start.json") and os.path.exists(K + f"lockR_{c}/wave.raw"):
        st = json.load(open(K + f"lockR_{c}/start.json")); b = load("lockR_" + c); tb = b["time"]; rb, eb = ed(tb, b["v(ref)"]), ed(tb, b["v(fb)"])
        if len(rb) > 2 and len(eb) > 2:
            k = int(np.argmin(abs(r - (st["t_end_us"] * 1e-6)))); k = k if r[k] <= st["t_end_us"] * 1e-6 else k - 1
            while min(abs(e - r[k])) > 300e-9: k -= 1          # last reference edge whose feedback edge is in the run
            j0 = int(np.argmin(abs(rb - (eb[0] - st["phase_ns"] * 1e-9)))); sh = r[k] - rb[j0]; joint = float(r[k]); e0 = joint + st["phase_ns"] * 1e-9          # the continuation's first cycle repeats the run's last one
            r, e = np.append(r[:k], rb[j0:] + sh), np.append(e[e < e0 - 0.5e-6], eb + sh); last, tail = b, sh; print(f"   {c}: joined at {(joint - t0) * 1e6:.1f} us: first error of the continuation {(eb[0] - rb[j0]) * 1e9:+.1f} ns, end of the first run {st['phase_ns']:+.1f} ns")
    e, r = (e - t0) * 1e6, (r - t0) * 1e6; tf = 0.5 * (e[N:] + e[:-N]); ef = (2.402e9 * N / (e[N:] - e[:-N]) - 2.402e9) / 1e3; end = float(max(e[-1], r[-1]))
    bad = np.where(np.abs(ef) > 50)[0]; ts = float(tf[bad[-1] + 1]) if len(bad) and bad[-1] < len(ef) - 1 else None; w = np.where(np.abs(ef) > 1000)[0]; t1 = float(tf[w[-1] + 1]) if len(w) and w[-1] < len(ef) - 1 else None
    vt = last["time"]; m = vt > vt[-1] - 5e-6; o = dict(corner=c, end_us=end, within_1MHz_us=t1, lock_us=ts, low_MHz=float(ef.min() / 1e3), high_MHz=float(ef.max() / 1e3), end_kHz=float(ef[-5:].mean()), VCTRL=float(last["v(vctrl)"][m].mean()), VDD_VCO=float(last["v(vdd_vco)"][m].mean()), joint_us=None if joint is None else (joint - t0) * 1e6)
    if ts:
        q = ts + N / 2; x, y = r[(r > q - 0.5) & (r < end - 0.4)], e[(e > q - 0.5) & (e < end - 0.4)]; n = min(len(x), len(y)); near = np.array([y[np.argmin(abs(y - z))] - z for z in x]) * 1e3; o.update(ref=len(x), fb=len(y), lost=abs(len(x) - len(y)) > 1 or float(np.abs(near).max()) > 100, error_ns=[float(near.min()), float(near.max())])
    o["ok"] = bool(ts and not o["lost"] and o["ref"] >= 20); out[c] = o; print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in o.items()}), flush=True)
json.dump(out, open("/foss/designs/pll_compact/calfix8/lockeval8.json", "w"), indent=1)
