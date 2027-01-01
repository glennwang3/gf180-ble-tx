"""State of a PLL lock run at its end (for a continuation run), and its first edges after the reset.   python3 endstate.py RUN [RUN ...]     -> RUN/end.json"""
import json, os, re, sys
import numpy as np
K = "/foss/designs/pll_compact/sim/lock/"


def load(run):
    f = K + run + "/wave.raw"; h = open(f, "rb").read(20000); i = h.index(b"Binary:\n") + 8; s = h[:i].decode("latin1").splitlines(); nv = int([x for x in s if x.startswith("No. Variables:")][0].split(":")[1]); k = s.index("Variables:")
    nm = [x.split()[1].lower() for x in s[k + 1:k + 1 + nv]]; n = (os.path.getsize(f) - i) // (8 * nv); W = np.memmap(f, "<f8", "r", i, (n, nv)); return nm, W


if __name__ == "__main__":
    for run in sys.argv[1:]:
        nm, W = load(run); t = np.array(W[:, 0]); g = lambda a: np.array(W[:, nm.index(a)]); c2 = next(x for x in nm if x.startswith("v(xl."))
        ed = lambda y: (lambda q: t[q] + (1.65 - y[q]) / (y[q + 1] - y[q]) * (t[q + 1] - t[q]))(np.nonzero((y[:-1] < 1.65) & (y[1:] >= 1.65))[0])
        r, e, rst, pf = ed(g("v(ref)")), ed(g("v(fb)")), ed(g("v(rstp)")), ed(g("v(pfdfb)")); vc, v2, ff, nn = g("v(vctrl)"), g(c2), g("v(ff)"), g("v(nn)"); fr = 2 * nn * ff
        j = len(r) - 1
        while min(abs(e - r[j])) > 300e-9: j -= 1          # last reference edge whose feedback edge is in the run
        a, b = r[j - 1], r[j]; m = (t >= a) & (t < b); av = lambda y: float(np.trapezoid(y[m], t[m]) / (t[m][-1] - t[m][0])) if hasattr(np, "trapezoid") else float(np.trapz(y[m], t[m]) / (t[m][-1] - t[m][0])); ph = float((e[np.argmin(abs(e - b))] - b) * 1e9)
        # VCTRL at which the frequency is exactly 2402 MHz: fit over the last 30 us, averaged per cycle
        R = r[r > t[-1] - 30e-6]; P = []
        for x, y in zip(R[:-1], R[1:]):
            q = (t >= x) & (t < y); d = np.diff(t[q]); P.append([float((0.5 * (z[q][1:] + z[q][:-1]) * d).sum() / d.sum()) for z in (vc, fr)])
        P = np.array(P); k = np.polyfit(P[:, 1] - 2402e6, P[:, 0], 1)
        o = dict(run=run, t_end_us=float(t[-1] * 1e6), vctrl=av(vc), c2=av(v2), vctrl_edge=float(np.interp(b - 33e-9, t, vc)), c2_edge=float(np.interp(b - 33e-9, t, v2)), f_off_MHz=(av(fr) - 2402e6) / 1e6, phase_ns=ph, rst_us=float(rst[0] * 1e6), ref1_us=float(r[0] * 1e6), fb1_us=float(e[0] * 1e6), pfd1_us=float(pf[0] * 1e6), vctrl_2402=float(k[1]), slope_MHz_per_mV=float(1e-9 / k[0])); json.dump(o, open(K + run + "/end.json", "w"), indent=1)
        print(json.dumps({x: (round(y, 5) if isinstance(y, float) else y) for x, y in o.items()}))
