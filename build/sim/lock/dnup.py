"""UP / DN pulses of the phase detector per reference cycle after T0 in a lock run: a cycle with two pulses is a cycle slip in the making
   python3 dnup.py RUN T0_us      (RUN: folder in sim/lock with ref.txt / pad.txt (fdin fdoe fdout pfdfb fdpin upb dn rstp), or with wave.raw)"""
import os, sys
import numpy as np
run, T0 = sys.argv[1], float(sys.argv[2]) * 1e-6; d = f"/foss/designs/pll_compact/sim/lock/{run}"
if os.path.exists(d + "/wave.raw"):
    h = open(d + "/wave.raw", "rb").read(20000); i = h.index(b"Binary:\n") + 8; s = h[:i].decode("latin1").splitlines(); nv = int([x for x in s if x.startswith("No. Variables:")][0].split(":")[1]); k = s.index("Variables:")
    names = [x.split()[1].lower() for x in s[k + 1:k + 1 + nv]]; n = (os.path.getsize(d + "/wave.raw") - i) // (8 * nv); W = np.memmap(d + "/wave.raw", "<f8", "r", i, (n, nv)); col = lambda a: np.array(W[:, names.index(a)])
    t, pf, upb, dn, ref = (col(x) for x in ("time", "v(pfdfb)", "v(upb)", "v(dn)", "v(ref)")); tr = t
else:
    t, pf, upb, dn = np.loadtxt(d + "/pad.txt", usecols=(0, 7, 11, 13)).T; tr, ref = np.loadtxt(d + "/ref.txt", usecols=(0, 1)).T
k = t > T0; t, pf, upb, dn = t[k], pf[k], upb[k], dn[k]; rise = lambda t, v: t[np.where((v[:-1] < 1.65) & (v[1:] >= 1.65))[0] + 1]
er = rise(tr, ref); er = er[(er > T0 + 0.6e-6) & (er < t[-1] - 0.6e-6)]; a, b = er[0] - 0.5e-6, er[-1] + 0.5e-6; ep = rise(t, pf); ep = ep[(ep > a) & (ep < b)]
print(f"{run}, {T0 * 1e6:.0f} .. {t[-1] * 1e6:.0f} us: {len(er)} reference edges, {len(ep)} feedback edges"); bad = len(er) != len(ep)
for name, on in (("DN", dn > 1.65), ("UP", upb < 1.65)):
    p = np.where(~on[:-1] & on[1:])[0]; q = np.where(on[:-1] & ~on[1:])[0]; q = q[q > p[0]]; m = min(len(p), len(q)); s, w = t[p[:m] + 1], (t[q[:m] + 1] - t[p[:m] + 1]) * 1e9; k = (s > a) & (s < b); s, w = s[k], w[k]
    c = np.histogram(s, bins=np.append(er - 0.5e-6, b))[0]; bad |= bool((c != 1).any())
    print(f"  {name}: {len(s)} pulses, {c.min()} .. {c.max()} per cycle; width {w.min():.2f} .. {w.max():.2f} ns, last 20 cycles {w[-20:].min():.2f} .. {w[-20:].max():.2f} ns")
print("  " + ("!! not exactly one pulse per cycle" if bad else "exactly one UP and one DN pulse in every cycle"))
