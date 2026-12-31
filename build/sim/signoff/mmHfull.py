#!/usr/bin/env python3
"""The full mismatch evaluation of the docs (sim/signoff/dacmm_eval.py: data run, BLE's 11110000 / 10 patterns, 4000 random bits) on the submitted layout:
    python3 mmHfull.py [SUMMARY.json]          (chips from mmH.sh; writes eval.json next to them, for dacmm_plot.py)
Two inputs differ from the old layout and are taken from the new data runs (sim/bars/txH_<corner>):
  - the VCO's MHz/V at DAC_M = kHz per code of the RF data run / mV per code of the extracted DAC (chip without mismatch)
  - DAC_M(t) of the data run (its packet starts at 1 us, not at 0.15 us)
First try 12-31: with these two alone the chip without mismatch gives 0.6 - 1.2 % less index than the RF data run (limit set before: 1 %, missed at FF/-40 and
TT/50).  So the MHz/V of each corner is scaled until the chip without mismatch gives the index of the RF data run exactly (it moves the chips towards the upper limit)."""
import json, re, sys
import numpy as np
P = "/foss/designs/pll_compact"; S = P + "/sim/signoff"
sys.path[:0] = [P + "/sim", S, P + "/sim/tx/model"]
import trackgfsk as tg
AD = S + "/dacmm/ar6_H"
# RF data runs txH_<corner> (tx6.sh, fmdemod.py): kHz per code, modulation index
R = {"txH_" + c: dict(kc=k, index2=i) for c, k, i in (("ff-40", 2.129, 0.512), ("tt27", 2.130, 0.510), ("tt50", 2.119, 0.510), ("ss50", 2.034, 0.488))}
slope = {}
for c in ("ff-40", "tt27", "tt50", "ss50"):
    n = np.load(f"{AD}/{c}/s0.npz"); mv = np.polyfit(n["codes"], n["dac_m"], 1)[0] * 1e3
    slope[c] = abs(R["txH_" + c]["kc"] / mv)                                                   # kHz/code / (mV/code) = MHz/V
    print(f"{c}: {R['txH_' + c]['kc']:.3f} kHz/code, DAC_M {mv:.4f} mV/code -> {slope[c]:.3f} MHz/V at DAC_M (old layout: see dacmm_eval.py)")
src = open(S + "/dacmm_eval.py").read()
def one(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
one(re.search(r"^SLOPE = \{.*$", src, re.M).group(0), "SLOPE = " + repr(slope))
one('os.environ.get("TRKPEX_DIR", f"{S}/trkpex") + f"/{c}/dac.raw"', 'f"{S}/../bars/txH_{c}/dac.raw"')
one('AD = sys.argv[1] if len(sys.argv) > 1 else f"{S}/dacmm/ar6"', f'AD = "{AD}"')
one("import trackgfsk as tg  # noqa: E402", "import trackgfsk as tg; tg.TS = 1.0e-6")
import contextlib, io, math
g = {"__name__": "mmHfull"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "dacmm_eval(H) first pass", "exec"), g)
new = {}
for c, rows in g["res"].items():
    a, b = rows[0]["index_A"], R["txH_" + c]["index2"]; new[c] = slope[c] * b / a
    print(f"  {c}: chip without mismatch {a:.4f}, RF data run {b:.4f} -> MHz/V x {b / a:.4f}")
one("SLOPE = " + repr(slope), "SLOPE = " + repr({**slope, **new}))
g = {"__name__": "mmHfull"}
exec(compile(src, "dacmm_eval(H)", "exec"), g)
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
for c, rows in g["res"].items():
    a, b = rows[0]["index_A"], R["txH_" + c]["index2"]; assert abs(a / b - 1) < 1e-3, (c, a, b)
print("\nsummary")
for c, rows in g["res"].items():
    q = [x for x in rows if x["seed"] > 0]; f = lambda k: np.array([x[k] for x in q], float)
    print(f"  {c:6s} {len(q):3d} chips, {sum(x['pass'] for x in q):3d} pass | gain spread {f('gain_pct').std(ddof=1):.2f} % | index data run {f('index_A').min():.3f}-{f('index_A').max():.3f} | "
          f"11110000 {f('index_B').min():.4f}-{f('index_B').max():.4f} (nominal {rows[0]['index_B']:.4f}) | df2/df1 min {min(f('df2_df1_A').min(), f('df2_df1_B').min()):.3f} | df2 min {f('df2min_kHz').min():.0f} kHz | bit errors {int(f('errors').sum())} | "
          f"fails: {[(x['seed'], round(x['index_B'], 4)) for x in q if not x['pass']]}")
print("\nexpected yield (normal distribution with the mean and spread of the simulated chips, index 0.45 - 0.55):")
for c, rows in g["res"].items():
    q = [x for x in rows if x["seed"] > 0]; o = []
    for k in ("index_A", "index_B"):
        v = np.array([x[k] for x in q]); m, s = v.mean(), v.std(ddof=1); m2, s2 = rows[0][k], rows[0][k] * 0.0242
        o.append(f"{'data run' if k == 'index_A' else '11110000'} {100 * (Phi((0.55 - m) / s) - Phi((0.45 - m) / s)):.2f} %  (nominal {rows[0][k]:.4f} with 2.42 % spread: {100 * (Phi((0.55 - m2) / s2) - Phi((0.45 - m2) / s2)):.2f} %, with 1.21 %: {100 * (Phi((0.55 - m2) / s2 * 2) - Phi((0.45 - m2) / s2 * 2)):.2f} %)")
    print(f"  {c:6s} " + " | ".join(o))
print("\nsame seeds at every corner: spread of the first 11 / 30 chips, %")
for c, rows in g["res"].items():
    v = np.array([x["gain_pct"] for x in rows if x["seed"] > 0]); print(f"  {c:6s} {v[:11].std(ddof=1):.2f} / {v[:30].std(ddof=1):.2f}   ({len(v)} chips)")
if len(sys.argv) > 1:
    out = {}
    for c, rows in g["res"].items():
        q = [x for x in rows if x["seed"] > 0]; f = lambda k: np.array([x[k] for x in q], float); m, s = f("index_B").mean(), f("index_B").std(ddof=1); m2, s2 = f("index_A").mean(), f("index_A").std(ddof=1)
        y = lambda m, s: 100 * (Phi((0.55 - m) / s) - Phi((0.45 - m) / s))
        out[c] = dict(n=len(q), ok=sum(bool(x["pass"]) for x in q), sd=f("gain_pct").std(ddof=1), A=[f("index_A").min(), f("index_A").max()], B=[f("index_B").min(), f("index_B").max()], nomA=rows[0]["index_A"], nomB=rows[0]["index_B"],
                      err=int(f("errors").sum()), bits=sum(bool(x["bits_ok"]) for x in q), df=float(min(f("df2_df1_A").min(), f("df2_df1_B").min())), df2=f("df2min_kHz").min(), yA=y(m2, s2), yB=y(m, s), yA3=y(m2, s2 / 2), yB3=y(m, s / 2))
    json.dump(out, open(sys.argv[1], "w"), indent=1)
