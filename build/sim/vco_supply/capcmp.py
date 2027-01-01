"""Capacitance of every net in two Magic .ext files (flat cell): what changed, and to which net.     python3 capcmp.py OLD.ext NEW.ext [min_fF]"""
import re, sys
from collections import defaultdict
def load(f):
    eq, sub, cp = {}, {}, defaultdict(float)
    for l in open(f):
        if l.startswith("node ") or l.startswith("substrate "):
            m = re.match(r'(?:node|substrate) "([^"]+)" (\S+) (\S+)', l); sub[m.group(1)] = sub.get(m.group(1), 0) + float(m.group(3))
        elif l.startswith("equiv "): m = re.match(r'equiv "([^"]+)" "([^"]+)"', l); eq[m.group(2)] = m.group(1)
        elif l.startswith("cap "): m = re.match(r'cap "([^"]+)" "([^"]+)" (\S+)', l); cp[tuple(sorted(m.groups()[:2]))] += float(m.group(3))
    def root(n):
        k = 0
        while n in eq and k < 50: n = eq[n]; k += 1
        return n
    C = defaultdict(lambda: defaultdict(float))
    for n, c in sub.items(): C[root(n)]["<substrate>"] += c
    for (a, b), c in cp.items(): a, b = root(a), root(b); C[a][b] += c; C[b][a] += c
    return C
a, b = load(sys.argv[1]), load(sys.argv[2]); lim = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3; print(len(a), "nets old,", len(b), "nets new; only old:", len(set(a) - set(b)), "only new:", len(set(b) - set(a)))
ra = sorted(((sum(b[n].values()) - sum(a[n].values())) / 1000, n) for n in set(a) & set(b)); print("nets whose total changed by more than", lim, "fF:", sum(abs(x) > lim for x, _ in ra), "of", len(ra))
for x, n in sorted(ra, key=lambda q: -abs(q[0])):
    if abs(x) <= lim: break
    T = sum(a[n].values()) / 1000; d = sorted(((b[n].get(k, 0) - a[n].get(k, 0)) / 1000, k) for k in set(a[n]) | set(b[n])); d = sorted(d, key=lambda q: -abs(q[0]))[:3]; print(f"  {n:40s} {T:9.1f} fF {x:+8.2f} fF   " + ", ".join(f"{k} {v:+.2f}" for v, k in d))
