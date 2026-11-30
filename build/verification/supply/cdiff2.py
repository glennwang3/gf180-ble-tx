# largest capacitance changes over all nets of two RF_PART extractions, and what they couple to:  cdiff2.py DIR1 DIR2 [N]
import re, sys
def load(f):
    tot, pair = {}, {}
    for ln in open(f):
        t = ln.split()
        if len(t) >= 4 and t[0][0] == "C" and t[3][-1] == "f":
            c = float(t[3][:-1]); a, b = (re.split(r"[.][nt]\d+$", n)[0] for n in t[1:3])
            if a == b: continue
            for n in (a, b): tot[n] = tot.get(n, 0) + c
            k = tuple(sorted((a, b))); pair[k] = pair.get(k, 0) + c
    return tot, pair
L = "/foss/designs/pll_compact/layout/lm5/%s/RF_PART_rcpex.spice"
(A, PA), (B, PB) = load(L % sys.argv[1]), load(L % sys.argv[2])
n = int(sys.argv[3]) if len(sys.argv) > 3 else 22
d = sorted(((B.get(k, 0) - A.get(k, 0), k) for k in set(A) | set(B)), key=lambda t: -abs(t[0]))
for v, k in d[:n]:
    ch = sorted(((PB.get(p, 0) - PA.get(p, 0), p[0] if p[1] == k else p[1]) for p in set(PA) | set(PB) if k in p), key=lambda t: -abs(t[0]))[:3]
    print(f"{k:22s} {A.get(k, 0):8.2f} -> {B.get(k, 0):8.2f} fF ({v:+.2f})   " + ", ".join(f"{o} {c:+.2f}" for c, o in ch))
for p in (("D1", "PA_DRAIN"), ("PA_DRAIN", "VSS"), ("PA_DRAIN", "VDD"), ("CORE_CLK", "VSS"), ("RF_DRV1", "VSS"), ("PA_DRAIN", "TAIL_BIAS"),
          ("PA_DRAIN", "VTUNE"), ("DAC_M", "PA_DRAIN"), ("PA_DRAIN", "VCTRL"), ("CP_IBIAS", "PA_DRAIN")):
    k = tuple(sorted(p)); print(f"coupling {k}: {PA.get(k, 0):.3f} -> {PB.get(k, 0):.3f} fF")
