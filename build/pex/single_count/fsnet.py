"""VCO netlist with the field solver's values on the eight outputs: rebuild.py's netlist plus the difference per pair and to ground.
python3 fsnet.py IN.spice OUT.spice FC.log"""
import sys, collections
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from fcread import read
from reff import base, val
src, out, log = sys.argv[1:4]; n, M = read(log); O = n[:-1]; ix = {a: i for i, a in enumerate(n)}
L = open(src).read().split("\n"); have = collections.Counter(); tot = collections.Counter()
for l in L:
    t = l.split()
    if t and t[0][0] in "Cc" and len(t) == 4:
        a, b, v = base(t[1]).rstrip("#"), base(t[2]).rstrip("#"), val(t[3]) * 1e15
        if a == b: continue
        have[frozenset((a, b))] += v; tot[a] += v; tot[b] += v
new, k = [], 0; add = collections.Counter()
for i, a in enumerate(O):
    for b in O[i + 1:]:
        d = -M[ix[a], ix[b]] - have[frozenset((a, b))]
        if abs(d) > 1e-4: new.append(f"Cfs{k} {a} {b} {d:.5f}f"); k += 1; add[a] += d; add[b] += d
for a in O:
    d = M[ix[a], ix[a]] - tot[a] - add[a]; new.append(f"Cfs{k} {a} VSS {d:.5f}f"); k += 1; add[a] += d
e = max(i for i, l in enumerate(L) if l.lower().startswith(".ends")); open(out, "w").write("\n".join(L[:e] + new + L[e:]))
print("outputs, fF:", "  ".join(f"{a} {tot[a]:.2f} -> {tot[a] + add[a]:.2f}" for a in O))
