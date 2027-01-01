"""Transfer resistances in an extracted loop netlist (resistors only), pin = 0 V:  python3 rt.py NETLIST RES.ext"""
import re, sys
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
net, rx = sys.argv[1:3]; XY = {}
for l in open(rx):
    if l.startswith("rnode "): p = l.split(); XY[p[1].strip('"')] = (int(p[4]) * .005, int(p[5]) * .005)
M = {"": 1, "m": 1e-3, "u": 1e-6, "k": 1e3, "meg": 1e6}
def val(x): m = re.match(r"([0-9.eE+-]+)([a-zA-Z]*)$", x); return float(m.group(1)) * M[m.group(2).lower()]
E = [(t[1], t[2], val(t[3])) for t in (l.split() for l in open(net)) if t and t[0][0] in "Rr" and len(t) >= 4 and not t[3].startswith("ppoly")]
import math
P = {"reg": ((-62.34, -145.78), (-74.34, -148.78)), "vco": ((-4.41, 18.9), (-3.74, -5.94)), "bias": ((-75.1, 107.3), (-75.1, 87.3)), "glue_a": ((-279.38, 123.74), (-279.38, 127.04)), "tspfd": ((-141.78, 55.45), (-133.78, 55.45)), "pump": ((-99.48, 64.7), (-98.13, 60.3)), "glue_b": ((12, 129.7), (12, 133.0)), "trkdac": ((-80.0, 141.5), (-186.0, 112.7))}
for k, r in enumerate(("VDD", "VSS")):
    nodes = {}; rows = []
    adj = {}
    for a, b, v in E: adj.setdefault(a, []).append((b, v)); adj.setdefault(b, []).append((a, v))
    st, seen = [r], {r}
    while st:
        a = st.pop()
        for b, v in adj.get(a, ()):
            if b not in seen: seen.add(b); st.append(b)
    idx = {n: i for i, n in enumerate(sorted(seen - {r}))}; n = len(idx); I, J, G = [], [], []; D = np.zeros(n)
    for a, b, v in E:
        if a in seen and b in seen and a != b:
            g = 1 / max(v, 1e-6)
            if a in idx: D[idx[a]] += g
            if b in idx: D[idx[b]] += g
            if a in idx and b in idx: I += [idx[a], idx[b]]; J += [idx[b], idx[a]]; G += [-g, -g]
    A = sp.coo_matrix((G + list(D), (I + list(range(n)), J + list(range(n)))), shape=(n, n)).tocsc(); lu = sla.splu(A); foreign = sorted(x for x in seen if not x.startswith(r))
    print(f"{r}: {n} nodes, nets in it: {sorted({x.split('.')[0].rstrip('#') for x in seen})[:12]}")
    pick = {}
    for b, q in P.items():
        x, y = q[k]; c = [(math.hypot(XY[m][0] - x, XY[m][1] - y), m) for m in idx if m in XY]; pick[b] = min(c)[1]
    print("           " + " ".join(f"{b:>8s}" for b in pick))
    for a in ("trkdac", "bias", "glue_a", "reg"):
        v = np.zeros(n); v[idx[pick[a]]] = 1.0; s = lu.solve(v); print(f"1 A at {a:7s}" [:11].ljust(11) + " ".join(f"{s[idx[pick[b]]]:8.3f}" for b in pick))
