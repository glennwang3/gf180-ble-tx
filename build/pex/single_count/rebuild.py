"""RC netlist with every wiring capacitance counted once: resistors and devices of the rcpex deck, capacitors of the capacitance-only deck of the
same layout.  A net's capacitors go to its port node if it has one, else to the resistor node that carried most of its capacitance.
python3 rebuild.py RCPEX.spice RES.ext CONLY.spice OUT.spice [SUBSTRATE_NET=VSS]"""
import sys, re, collections
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from reff import base, val
src, resf, conly, out = sys.argv[1:5]
ren = dict(a.split("=") for a in sys.argv[5:])
def deck(f):
    L = []
    for l in open(f):
        l = l.rstrip("\n")
        if l.startswith("+"): L[-1] += " " + l[1:]
        elif l: L.append(l)
    return L
isC = lambda t: bool(t) and t[0][0] in "Cc" and len(t) == 4
nm = lambda x: ren.get(base(x).rstrip("#"), base(x).rstrip("#")) if base(x).rstrip("#") in ren else base(x).rstrip("#")
L, K = deck(src), deck(conly)
rc = {}
for l in open(resf):
    m = re.match(r'rnode "([^"]+)" (\S+) (\S+) ', l)
    if m: rc[m.group(1)] = float(m.group(3))
nodes = collections.defaultdict(set); live = set()
for l in L:
    t = l.split()
    if t[0][0] in "*.": continue
    if t[0][0] in "Rr": ns = t[1:3]
    elif isC(t): continue
    else:
        ns = []
        for x in t[1:]:
            if "=" in x: break
            ns.append(x)
        ns = ns[:-1]
    for n in ns: nodes[nm(n)].add(n); live.add(n)
ports = [l for l in L if l.lower().startswith(".subckt")][0].split()[2:]
def main(n):
    if n in ports or n in nodes.get(n, ()): return n
    c = nodes.get(n)
    if not c: return None
    return max(sorted(c), key=lambda x: rc.get(x, 0))
body = [l for l in L if not isC(l.split())]; end = max(i for i, l in enumerate(body) if l.lower().startswith(".ends"))
new, lost, n = [], 0.0, 0; seen = collections.Counter()
loose = collections.defaultdict(float)
for l in K:
    t = l.split()
    if not isC(t): continue
    a, b, v = nm(t[1]), nm(t[2]), val(t[3])
    if a == b: continue
    p, q = main(a), main(b)
    if p is None or q is None:                       # a wire that belongs to a block outside this partition: treat it as ground
        k = q if p is None else p
        if k is None: lost += v; continue
        loose[a if p is None else b] += v; p, q = k, "VSS"
        if p == "VSS": continue
    n += 1; new.append(f"Cw{n} {p} {q} {v * 1e15:.5f}f"); seen[a] += v; seen[b] += v
open(out, "w").write("\n".join(["* capacitors from the capacitance-only extraction, each counted once (rebuild.py)"] + body[:end] + new + body[end:]) + "\n")
def tot(L):
    a = collections.Counter()
    for l in L:
        t = l.split()
        if isC(t):
            x, y, v = nm(t[1]), nm(t[2]), val(t[3])
            if x != y: a[x] += v; a[y] += v
    return a
a0, a1, ar = tot(L), tot(new), tot(K); nets = [q for q in ar if q != "VSS" and ar[q] > 1e-15 and main(q)]
d0, d1 = ([(a[q] / ar[q] - 1) * 100 for q in nets] for a in (a0, a1))
over = [q for q, x in zip(nets, d0) if x > 5]
print(f"{src.split('/')[-1]}: {n} capacitors; {len(loose)} wires of other blocks taken as ground ({sum(loose.values()) * 1e15:.0f} fF)")
print(f"  total per net against the capacitance-only extraction ({len(nets)} nets > 1 fF): before {min(d0):+.0f} .. {max(d0):+.0f} %, {len(over)} nets more than 5 % too high; after {min(d1):+.2f} .. {max(d1):+.2f} %")
print("  too high before:", ", ".join(f"{q} {a0[q] * 1e15:.1f} -> {a1[q] * 1e15:.1f}" for q in sorted(over, key=lambda q: -(a0[q] / ar[q]))[:16]), "fF")
