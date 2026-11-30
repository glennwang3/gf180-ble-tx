#!/usr/bin/env python3
"""Effective resistances in the extracted RF_PART supply / ANT networks (solves the R network of one net).
    python3 rnet.py EXTDIR            prints, per net, port -> block resistances, the PA -> block shared (transfer)
                                      resistance, and the sub-node nearest to the regulator / VTN / VCO grounds"""
import re
import sys
import numpy as np

d = sys.argv[1]
R, dev = {}, []
for ln in open(f"{d}/RF_PART_rcpex.spice"):
    t = ln.split()
    if not t:
        continue
    if t[0][0] == "R" and len(t) >= 4:
        try:
            R[t[0]] = (t[1], t[2], float(t[3]))
        except ValueError:
            pass
    elif t[0][0] == "X":
        dev.append(t)
xy = {}
for ln in open(f"{d}/RF_PART.res.ext"):
    m = re.match(r'rnode "([^"]+)" \S+ \S+ (-?\d+) (-?\d+)', ln)
    if m:
        xy[m.group(1)] = (int(m.group(2)) * 0.005, int(m.group(3)) * 0.005)     # 5 nm units


def net(port):
    """nodes connected to `port` through resistors only"""
    adj = {}
    for a, b, r in R.values():
        adj.setdefault(a, []).append((b, r))
        adj.setdefault(b, []).append((a, r))
    seen, st = {port}, [port]
    while st:
        for b, _ in adj.get(st.pop(), []):
            if b not in seen:
                seen.add(b)
                st.append(b)
    nodes = sorted(seen)
    ix = {n: i for i, n in enumerate(nodes)}
    G = np.zeros((len(nodes), len(nodes)))
    for a, b, r in R.values():
        if a in ix and b in ix and a != b:
            g = 1 / max(r, 1e-6)
            i, j = ix[a], ix[b]
            G[i, i] += g; G[j, j] += g; G[i, j] -= g; G[j, i] -= g
    k = [i for i in range(len(nodes)) if nodes[i] != port]
    Z = np.linalg.inv(G[np.ix_(k, k)])
    pos = {nodes[i]: n for n, i in enumerate(k)}
    return nodes, pos, Z


def near(nodes, x, y, n=1):
    c = sorted((np.hypot(xy[q][0] - x, xy[q][1] - y), q) for q in nodes if q in xy)
    return c[:n]


def LAND(net_):
    import json
    j = json.load(open("/foss/designs/pll_compact/layout/lm5/pins_c5.json"))["land"]
    return [(b, x, y) for n, b, x, y in j if n == net_ and b in ("vco", "prescaler", "chain", "vtn", "reg", "bias", "lf")]


if __name__ == "__main__":
    pa = [t for t in dev if t[1].split(".")[0] == "PA_DRAIN" or t[3].split(".")[0] == "PA_DRAIN"]
    print(f"{d}: {len(R)} resistors, PA devices on PA_DRAIN: {len(pa)}, example: {' '.join(pa[0][:6]) if pa else '-'}")
    nodes, pos, Z = net("VSS")
    src = sorted({n for t in pa for n in (t[1], t[3]) if n.split(".")[0] == "VSS" and n in pos})
    w = np.zeros(len(Z)); w[[pos[n] for n in src]] = 1 / max(len(src), 1)
    v = Z @ w
    print(f"VSS: {len(nodes)} nodes, port at {xy.get('VSS')}, PA source terminals {len(src)}"
          f" at {xy.get(src[0]) if src else None}")
    print(f"   port -> PA sources (current shared equally): {w @ v:.3f} ohm")
    for nm, x, y in LAND("VSS"):
        dist, q = near([n for n in nodes if n in pos], x, y)[0]
        print(f"   {nm:12s} nearest {q:12s} {xy[q]} ({dist:.1f} um): port -> node {Z[pos[q], pos[q]]:.3f} ohm, "
              f"shared with the PA return {v[pos[q]]:.3f} ohm")
    nodes, pos, Z = net("VDD")
    print(f"VDD: {len(nodes)} nodes, port at {xy.get('VDD')}")
    for nm, x, y in LAND("VDD"):
        dist, q = near([n for n in nodes if n in pos], x, y)[0]
        print(f"   {nm:12s} nearest {q:12s} {xy[q]} ({dist:.1f} um): port -> node {Z[pos[q], pos[q]]:.3f} ohm")
    nodes, pos, Z = net("PA_DRAIN")
    dr = sorted({n for t in pa for n in (t[1], t[3]) if n.split(".")[0] == "PA_DRAIN" and n in pos})
    w = np.zeros(len(Z)); w[[pos[n] for n in dr]] = 1 / max(len(dr), 1)
    print(f"PA_DRAIN: {len(nodes)} nodes, port at {xy.get('PA_DRAIN')}, drain terminals {len(dr)}: "
          f"port -> drains (shared equally) {w @ (Z @ w):.3f} ohm")
