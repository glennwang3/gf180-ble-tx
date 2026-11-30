# extracted wiring resistance from the chain (VDD rail / VSS rail) to the decoupling capacitor's terminals, all shorted together
import re, sys
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
d = sys.argv[1]
L5 = "/foss/designs/pll_compact/layout/lm5"
xy = {}
for ln in open(f"{L5}/{d}/RF_PART.res.ext"):
    m = re.match(r'rnode "([^"]+)" \S+ \S+ (-?\d+) (-?\d+)', ln)
    if m: xy[m.group(1)] = (int(m.group(2)) * 0.005, int(m.group(3)) * 0.005)
txt = re.sub(r"\n\+", " ", open(f"{L5}/{d}/RF_PART_rcpex.spice").read())
R, caps = {}, {"VDD": set(), "VSS": set()}
n_mim = n_mos = 0
for ln in txt.splitlines():
    t = ln.split()
    if not t: continue
    if t[0][0] == "R" and len(t) >= 4 and t[1].split(".")[0] == t[2].split(".")[0] and t[1].split(".")[0] in caps:
        R.setdefault(t[1].split(".")[0], []).append((t[1], t[2], float(t[3])))
    if t[0][0] == "X" and ("cap_nmos" in ln or "cap_mim" in ln):
        ts = [q for q in t[1:4] if q.split(".")[0] in caps]
        nets = {q.split(".")[0] for q in ts}
        if nets == {"VDD", "VSS"}:
            n_mos += "cap_nmos" in ln; n_mim += "cap_mim" in ln
            for q in ts: caps[q.split(".")[0]].add(q)
print(f"{d}: decoupling devices between VDD and VSS: {n_mim} MIM, {n_mos} MOS")
def reff(net, a_nodes, b_nodes):
    """resistance between node set a (shorted) and node set b (shorted)"""
    ns = {}
    f = lambda q: "A" if q in a_nodes else ("B" if q in b_nodes else q)
    E = []
    for a, b, r in R[net]:
        a, b = f(a), f(b)
        if a == b: continue
        for q in (a, b): ns.setdefault(q, len(ns))
        E.append((ns[a], ns[b], 1 / max(r, 1e-4)))
    I, J, G = map(np.array, zip(*E)); n = len(ns)
    A = sp.coo_matrix((np.r_[G, G, -G, -G], (np.r_[I, J, I, J], np.r_[I, J, J, I])), (n, n)).tocsr()
    nc, lab = sp.csgraph.connected_components(A, directed=False)
    assert lab[ns["A"]] == lab[ns["B"]], "not connected"
    k = np.nonzero((lab == lab[ns["A"]]) & (np.arange(n) != ns["B"]))[0]
    rhs = np.zeros(n); rhs[ns["A"]] = 1
    v = sla.spsolve(A[k][:, k].tocsc(), rhs[k])
    return v[list(k).index(ns["A"])]
def near(net, x0, y0, x1, y1):
    used = {q for a, b, _ in R[net] for q in (a, b)}
    return {q for q in used if q in xy and x0 <= xy[q][0] <= x1 and y0 <= xy[q][1] <= y1 and re.search(r"\.t\d+$", q)}
# the last stages of the chain (S5 .. S7): P sources (VDD) x -41 .. -36, N sources (VSS) x -33 .. -29, y 36 .. 57
for net, box in (("VDD", (-42.0, 36.0, -35.0, 57.5)), ("VSS", (-33.5, 36.0, -28.0, 57.5))):
    ch = near(net, *box)
    print(f"  {net}: {len(ch)} transistor terminals of S5..S7, {len(caps[net])} capacitor terminals: "
          f"{reff(net, ch, caps[net]):.2f} ohm between them")
