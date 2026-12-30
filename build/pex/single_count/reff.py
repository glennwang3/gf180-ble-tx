"""Wire resistance seen by every device pin, old against new extraction (rcpex decks: net NAME, nodes NAME.nK / NAME.tK).
Pins are matched through the devices (same order of X lines, same base nets and sizes).
python3 reff.py OLD.spice NEW.spice [min_diff_ohm]"""
import sys, re, collections
import numpy as np
import scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.sparse.csgraph import connected_components
base = lambda n: re.sub(r"\.[nt]\d+$", "", n)
SUF = dict(f=1e-15, p=1e-12, n=1e-9, u=1e-6, m=1e-3, k=1e3, g=1e9)
def val(s):
    m = re.match(r"([-+0-9.]+(?:e[-+]?\d+)?)(meg|[a-z])?", s, re.I)
    return float(m.group(1)) * (1e6 if (m.group(2) or "").lower() == "meg" else SUF.get((m.group(2) or "").lower(), 1))
def read(f):
    L = []
    for l in open(f):
        l = l.rstrip("\n")
        if l.startswith("+"): L[-1] += " " + l[1:]
        elif l and l[0] not in "*.": L.append(l)
        elif l.lower().startswith(".subckt"): L.append(l)
    port = L[0].split()[2:]; R, D = [], []
    for l in L[1:]:
        t = l.split(); k = t[0][0].upper()
        if k == "R": R.append((t[1], t[2], val(t[3])))
        elif k in "XMD":
            p = [x for x in t[1:] if "=" not in x]; D.append((t[0], p[-1], p[:-1], sorted(x for x in t[1:] if "=" in x)))
    return port, R, D
class Net:
    def __init__(s, R):
        s.g = collections.defaultdict(list)
        for a, b, r in R: s.g[base(a)].append((a, b, r))
        s.c = {}
    def reff(s, name, pins, ref):
        """R from every pin to ref (node names); None if not connected through resistors"""
        E = s.g.get(name, []); nodes = sorted({n for a, b, _ in E for n in (a, b)} | set(pins) | {ref}); ix = {n: i for i, n in enumerate(nodes)}
        G = sp.lil_matrix((len(nodes),) * 2)
        for a, b, r in E:
            g = 1 / max(r, 1e-6); i, j = ix[a], ix[b]
            if i != j: G[i, i] += g; G[j, j] += g; G[i, j] -= g; G[j, i] -= g
        G = G.tocsr(); nc, lab = connected_components(G, directed=False); r0 = ix[ref]
        out = {}
        keep = np.array([i for i in range(len(nodes)) if lab[i] == lab[r0] and i != r0])
        if len(keep):
            lu = sl.splu(G[keep][:, keep].tocsc()); pos = {k: i for i, k in enumerate(keep)}
        for p in set(pins):
            i = ix[p]
            if i == r0: out[p] = 0.0
            elif lab[i] != lab[r0]: out[p] = None
            else:
                e = np.zeros(len(keep)); e[pos[i]] = 1; out[p] = lu.solve(e)[pos[i]]
        return out
if __name__ == "__main__":
    (pa, Ra, Da), (pb, Rb, Db) = read(sys.argv[1]), read(sys.argv[2]); lim = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    assert pa == pb and len(Da) == len(Db)
    A, B = Net(Ra), Net(Rb); pins = collections.defaultdict(list); bad = 0
    for i, (x, y) in enumerate(zip(Da, Db)):
        nx, ny = [base(n) for n in x[2]], [base(n) for n in y[2]]
        if x[1] != y[1]: bad += 1; continue
        if nx != ny: bad += 1; print("device order differs", x[:3], y[:3]); continue
        for k, n in enumerate(nx): pins[n].append((i, k, x[2][k], y[2][k]))
    print(f"{len(Da)} devices, {bad} not matched, {len(pins)} nets, {len(Ra)} / {len(Rb)} resistors")
    rows = []
    for n, P in pins.items():
        ra = n if n in pa else P[0][2]; rb = n if n in pb else P[0][3]
        X, Y = A.reff(n, [p[2] for p in P], ra), B.reff(n, [p[3] for p in P], rb)
        for i, k, a, b in P:
            u, v = X[a], Y[b]
            if (u is None) != (v is None) or (u is not None and abs(u - v) >= lim): rows.append((abs((u or 0) - (v or 0)), n, i, Da[i][1], "dgsb"[k] if "fet" in Da[i][1] else k, a, u, b, v))
    rows.sort(key=lambda r: -r[0])
    print(f"{len(rows)} pins differ by {lim} ohm or more")
    cnt = collections.Counter(r[1] for r in rows); print(cnt.most_common(20))
    for r in rows[:60]: print(f"{r[1]:18s} X{r[2]:<4d}{r[3]:22s}{r[4]!s:3s} {r[5]:24s}{r[6] if r[6] is None else round(r[6], 3)!s:>10s}  ->  {r[7]:24s}{r[8] if r[8] is None else round(r[8], 3)!s:>10s}")
