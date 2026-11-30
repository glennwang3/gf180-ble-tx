# what happens on the local supply / CORE_CLK / PRESCALED in a bars.py run:  python3 bondchk.py RUN
import sys, json
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw
run = sys.argv[1]
r = read_raw(run + "/wave.raw")
w = r[0] if isinstance(r, tuple) else r
keys = list(w.keys()) if hasattr(w, "keys") else None
t = np.real(w["time"])
def V(n): return np.real(w[n])
dt = 10e-12
tg = np.arange(0.7e-6, 0.995e-6, dt)
G = lambda x: np.interp(tg, t, x)
def lines(x, k=5):
    h = np.hanning(len(x)); X = np.abs(np.fft.rfft((x - x.mean()) * h)) * 2 / h.sum(); f = np.fft.rfftfreq(len(x), dt) / 1e9
    out = []
    Y = X.copy()
    for _ in range(k):
        i = int(Y.argmax()); out.append("%.3f GHz %.0f mV" % (f[i], Y[i] * 1e3)); Y[max(i - 12, 0): i + 13] = 0
    return "; ".join(out)
sup = G(V("v(vchain)")) - G(V("v(gpa)"))
print(run, "chain supply: mean %.2f V, min %.2f, max %.2f V;" % (sup.mean(), sup.min(), sup.max()), lines(sup))
pre = G(V("v(vpre)")) - G(V("v(gpre)"))
print("  prescaler supply min %.2f max %.2f V" % (pre.min(), pre.max()))
cc, pr = G(V("v(core_clk)")) - G(V("v(gpre)")), G(V("v(prescaled)")) - G(V("v(gpre)"))
print("  CORE_CLK (to local ground) min %.2f max %.2f;" % (cc.min(), cc.max()), lines(cc, 3))
print("  PRESCALED min %.2f max %.2f;" % (pr.min(), pr.max()), lines(pr, 3))
def rising(x, th, hyst=0.4):
    out, armed = [], True
    for i in range(1, len(x)):
        if armed and x[i] > th + hyst: out.append(tg[i]); armed = False
        elif not armed and x[i] < th - hyst: armed = True
    return np.array(out)
ec = rising(cc, 0.5 * (cc.min() + cc.max()), 0.15 * np.ptp(cc)); ep = rising(pr, 0.5 * (pr.min() + pr.max()), 0.15 * np.ptp(pr))
print("  CORE_CLK edges %d (%.4f GHz), PRESCALED edges %d" % (len(ec), (len(ec) - 1) / (ec[-1] - ec[0]) / 1e9, len(ep)))
print("  CORE_CLK cycles per PRESCALED cycle:", [int(np.count_nonzero((ec > a) & (ec <= b))) for a, b in zip(ep[:-1], ep[1:])])
print("  out:", lines(G(V("v(out)")), 4))
