#!/usr/bin/env python3
"""Does the transistor-level prescaler divide by 33 at every VCO speed the loop can pass through?  Replaces pmap.py, whose
results of 2026-12-01 (pn_<corner>) are not valid:
  - its sweeps used a clamp that can only pull VDD_VCO up; at about 2.06 V VDD_VCO jumped to about 3.1 V in ~25 ns, so
    2.1 .. 2.6 - 3.0 V was crossed in about one prescaler period (that includes channel 37 at TT/27, TT/50 and SS/50);
  - it counted whole ring cycles over a few periods: one cycle more or less looked like a ratio 1 - 3 % off, and the
    factors went into the lock runs' table; its 4 % limit could not tell /32 or /34 from /33.
Here, for every PRESCALED period after the first 60 ns (start-up): the ring cycles with their fraction, and the mean
VDD_VCO.  Limits, fixed before the new sweeps:
  ratio     every period within 0.4 of 33 cycles
  followed  VDD_VCO (2 ns means, after 20 ns) within 0.05 V of the clamp target: no jump
  coverage  first period at or below 1.70 V, last at or above 3.08 V, at most 0.15 V from one period to the next
  steering  below channel 37 the PRESCALED rate stays below 1201 / 33 MHz, above it above (as pmap.py, but per period)
    python3 pmap2.py RUN CORNER [FBTAB_OUT]          python3 pmap2.py selftest"""
import re
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")

S = "/foss/designs/pll_compact/sim"
F37 = 1201.0 / 33                                            # PRESCALED at channel 37, MHz


def rising(t, x, lo, hi):
    """rising edges with hysteresis, interpolated at the middle"""
    mid, st, out = 0.5 * (lo + hi), x[0] > hi, []
    for i in np.nonzero((x > hi) | (x < lo))[0]:
        up = x[i] > hi
        if up and not st:
            j = i
            while j > 0 and x[j - 1] > mid:
                j -= 1
            out.append(t[0] if j == 0 else t[j - 1] + (mid - x[j - 1]) / (x[j] - x[j - 1]) * (t[j] - t[j - 1]))
        st = up
    return np.array(out)


def means(t, y, edges):
    c = np.concatenate([[0], np.cumsum(0.5 * (y[1:] + y[:-1]) * np.diff(t))])
    e = np.interp(edges, t, c)
    return np.diff(e) / np.diff(edges)


def periods(t, ring, pre, vv):
    """(start, length, ring cycles, mean VDD_VCO) of every full PRESCALED period after 60 ns"""
    r, p = rising(t, ring, -0.1, 0.1), rising(t, pre, 1.0, 2.3)
    if len(r) < 2:
        return np.zeros((0, 4))
    p = p[(p >= max(60e-9, r[0])) & (p <= r[-1])]
    if len(p) < 2:
        return np.zeros((0, 4))
    return np.column_stack([p[:-1], np.diff(p), np.diff(np.interp(p, r, np.arange(len(r)))), means(t, vv, p)])


def judge(q, off, v37, lo_need=1.70, hi_need=3.08):
    """list of problems (empty = pass)"""
    if len(q) < 2:
        return ["fewer than two full periods"]
    bad, o = [], q[np.argsort(q[:, 3])]
    w = np.abs(q[:, 2] - 33) >= 0.4
    if w.any():
        bad.append("wrong ratio: " + ", ".join(f"{n:.2f} cycles at {v:.2f} V" for _, _, n, v in q[w][:6]))
    if off > 0.05:
        bad.append(f"VDD_VCO left the clamp target by up to {off:.2f} V (it jumped)")
    if o[0, 3] > lo_need or o[-1, 3] < hi_need:
        bad.append(f"covers {o[0, 3]:.2f} .. {o[-1, 3]:.2f} V only")
    d = np.diff(o[:, 3])
    for i in np.nonzero(d > 0.15)[0]:
        bad.append(f"not tested: {o[i, 3]:.2f} .. {o[i + 1, 3]:.2f} V")
    fout, fp = 2 * q[:, 2] / q[:, 1] / 1e9, 1e-6 / q[:, 1]
    s = ((fout < 2.39) & (fp > F37 * 1.002)) | ((fout > 2.414) & (fp < F37 * 0.998))
    if s.any():
        bad.append("wrong direction for the loop at " + ", ".join(f"{v:.2f} V" for v in q[s][:, 3]))
    return bad


def selftest():
    t = np.arange(0, 500e-9, 10e-12)
    ramp = np.interp(t * 1e9, [0, 15, 495], [1.6, 1.6, 3.2])
    f = 0.95e9 + 0.60e9 * (ramp - 1.6)                       # ring frequency rising with VDD_VCO
    cyc = np.concatenate([[0], np.cumsum(0.5 * (f[1:] + f[:-1]) * np.diff(t))])
    ring = np.sin(2 * np.pi * cyc)

    def pre(seq):
        e = np.concatenate([[3], 3 + np.cumsum([seq(k) for k in range(60)])])
        x = np.zeros(len(t))
        for a, b in zip(e[:-1], e[1:]):
            x[(cyc >= a) & (cyc < 0.5 * (a + b))] = 3.3
        return x

    jump = np.where((t > 205e-9) & (t < 330e-9), 3.1, ramp)
    n_bad = 0
    for name, p, vv, off, want in (
            ("clean /33", pre(lambda k: 33), ramp, 0.0, True), ("/32", pre(lambda k: 32), ramp, 0.0, False),
            ("/34", pre(lambda k: 34), ramp, 0.0, False), ("one /32 period", pre(lambda k: 32 if k == 9 else 33), ramp, 0.0, False),
            ("one missing edge", pre(lambda k: 66 if k == 9 else 33), ramp, 0.0, False),
            ("VDD_VCO jumps", pre(lambda k: 33), jump, float(np.abs(jump - ramp).max()), False),
            ("no PRESCALED", np.zeros(len(t)), ramp, 0.0, False)):
        # only the ratio, jump and coverage limits are tested here: the made-up VCO curve does not match channel 37
        b = [x for x in judge(periods(t, ring, p, vv), off, 2.0, 1.85, 3.0) if not x.startswith("wrong direction")]
        good = (not b) == want
        n_bad += not good
        print(f"{name:18s} {'ok' if not b else b[0][:90]:92s} {'as expected' if good else 'WRONG'}")
    print("self-test passed" if not n_bad else f"self-test FAILED ({n_bad})")
    sys.exit(n_bad > 0)


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        selftest()
    from rawread import read_raw
    run, corner = sys.argv[1], sys.argv[2]
    tab = np.loadtxt(f"{S}/signoff/ftab_{corner}.txt")
    v37 = float(np.interp(2.402, tab[:, 1], tab[:, 0]))
    w = read_raw(f"{S}/bars/{run}/wave.raw")
    t = w["time"]
    vv = w["v(vdd_vco)"] - w["v(greg)"]
    line = next(x for x in open(f"{S}/bars/{run}/t.sp") if x.startswith("BCLAMP"))          # the clamp this run really used
    pts = re.search(r"pwl\(time,([^)]*)\)", line).group(1).split(",")
    val = [float(re.sub("[nu]$", "", x)) * {"n": 1e-9, "u": 1e-6}.get(x[-1], 1.0) for x in pts]
    target = np.interp(t, val[0::2], val[1::2])
    # a one-way clamp (uramp) only counts once its target has passed the regulator's own level (about 1.6 V)
    e = np.arange(120e-9 if "uramp" in line else 20e-9, min(t[-1], val[-2]) - 1e-9, 2e-9)
    diff = np.abs(means(t, vv, e) - means(t, target, e))
    q = periods(t, w["v(o1p)"] - w["v(o1n)"], w["v(prescaled)"] - w["v(gpre)"], vv)
    bad = judge(q, float(diff.max()), v37)
    o = q[np.argsort(q[:, 3])]
    print(f"== {run} ({corner}): {t[-1] * 1e9:.0f} ns, {len(q)} full periods; channel 37 at VDD_VCO {v37:.3f} V; largest distance from the clamp target {diff.max():.3f} V")
    print("   VDD_VCO : ring cycles per period   " + "  ".join(f"{v:.2f}:{n:.2f}" for _, _, n, v in o))
    print(f"{run}: " + ("PMAP2 PASS" if not bad else "PMAP2 NOT VALID OR WRONG: " + "; ".join(bad)))
    print(f"tested from {o[0, 3]:.3f} to {o[-1, 3]:.3f} V")
    if "uramp" not in line:                                   # current the clamp had to take (+) or give (-), 20 ns means
        g = np.arange(20e-9, t[-1], 20e-9)
        i, u = means(t, (vv - target) / 0.5, g) * 1e3, means(t, vv, g)
        print("clamp takes (+) / gives (-) mA at VDD_VCO: " + "  ".join(f"{a:.2f}:{b:+.1f}" for a, b in zip(u, i)))
    if len(sys.argv) > 3 and not bad:
        pts = np.column_stack([o[:, 3], 33.0 / np.round(o[:, 2])])
        pts = pts[np.concatenate([[True], np.diff(pts[:, 0]) > 0.002])]
        np.savetxt(sys.argv[3], np.vstack([(0.0, pts[0, 1]), pts, (5.0, pts[-1, 1])]), fmt="%.4f")
        print(f"wrote {sys.argv[3]} ({len(pts)} points)")
