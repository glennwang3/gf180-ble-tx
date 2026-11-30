#!/usr/bin/env python3
"""Monte Carlo summary (sim/tx_tt/mc_<corner>_s<k> rframp runs, mismatch on the corner's models): per sample the
VDD_VCO where f_RF crosses channel 37 (2.402 GHz) and the prescaler ratio there; per corner mean / sigma / min / max, and
at SS the margin to the 3.10 V regulator ceiling.  These are fast VCTRL sweeps (1.0 .. 1.25 V/us): the regulator lags, so
the VCTRL at channel 37 is not the settled one, and the carrier moves within each 40 ns window, so P_out / H2 / H3 are
too low where it moves fast (FF/-40 most).  Set SWEEP=1 to print those too (marked "sweep").
    python3 mc_sum.py [corner ...]
"""
import glob
import os
import re
import sys
import numpy as np

F37 = 2.402
corners = sys.argv[1:] or ["tt27", "ff-40", "tt50", "ss50"]


def table(f):
    rows = []
    for ln in open(f):
        t = ln.split()
        if len(t) == 12 and re.fullmatch(r"\d+", t[0]):
            try:
                rows.append([float(x) for x in t])
            except ValueError:
                pass
    return np.array(rows)


out = []
for c in corners:
    res = []
    for f in sorted(glob.glob(f"/foss/designs/pll_compact/sim/signoff/mc_{c}_s*.out"),
                    key=lambda s: int(re.search(r"_s(\d+)\.out", s).group(1))):
        k = int(re.search(r"_s(\d+)\.out", f).group(1))
        a = table(f)
        if len(a) == 0:
            res.append((k, None))
            continue
        a = a[a[:, 0] >= 400]                         # the ramp (VCTRL flat for the first 400 ns)
        fr = a[:, 4]
        i = np.nonzero((fr[:-1] < F37) & (fr[1:] >= F37))[0]
        if len(i) == 0:
            res.append((k, {"fmax": np.nanmax(fr), "fmin": np.nanmin(fr), "vmax": a[-1, 1]}))
            continue
        j = i[0]
        x = (F37 - fr[j]) / (fr[j + 1] - fr[j])
        g = lambda col: a[j, col] + x * (a[j + 1, col] - a[j, col])   # noqa: E731
        res.append((k, {"vctrl": g(1), "vvco": g(2), "p": g(5), "h2": g(6), "h3": g(7),
                        "presc": (a[j, 11], a[j + 1, 11]), "kv": (fr[j + 1] - fr[j]) / (a[j + 1, 1] - a[j, 1])}))
    ok = [r for k, r in res if r and "vctrl" in r]
    miss = [(k, r) for k, r in res if r and "vctrl" not in r]
    pend = [k for k, r in res if r is None]
    out.append(f"== {c}: {len(res)} samples, {len(ok)} reach channel 37, {len(miss)} do not, {len(pend)} without data")
    if ok:
        for key, name, unit in (("vvco", "VDD_VCO at ch37", "V"), ("vctrl", "sweep: VCTRL", "V"), ("p", "sweep: P_out", "dBm"),
                                ("h2", "sweep: H2", "dBc"), ("h3", "sweep: H3", "dBc"), ("kv", "sweep: df/dV", "GHz/V")):
            if name.startswith("sweep") and os.environ.get("SWEEP") != "1":
                continue
            v = np.array([r[key] for r in ok])
            out.append(f"  {name:16s} mean {v.mean():8.3f}  sigma {v.std(ddof=1) if len(v) > 1 else 0:7.3f}  "
                       f"min {v.min():8.3f}  max {v.max():8.3f} {unit}")
        bad = [r["presc"] for r in ok if not all(abs(p - 33) < 0.6 for p in r["presc"])]
        out.append(f"  prescaler /33 at ch37: {len(ok) - len(bad)} of {len(ok)} correct" + (f"  (others: {bad})" if bad else ""))
        if c.startswith("ss"):
            out.append(f"  margin to the 3.10 V regulator ceiling: min {3.10 - max(r['vvco'] for r in ok):+.3f} V")
    for k, r in miss:
        out.append(f"  seed {k}: no ch37 crossing in the window (f {r['fmin']:.4f}..{r['fmax']:.4f} GHz, VCTRL up to {r['vmax']:.3f} V)")
print("\n".join(out))
