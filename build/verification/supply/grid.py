#!/usr/bin/env python3
"""Independent check of the extracted supply resistances: the net's metal in the FULL PLL_C5 layout (every macro's
straps included, layout/pwrmetal.py) is rasterised on a square grid (Metal3..5; sheet resistances of the magic tech:
90 / 90 / 40 mohm, vias 4.5 ohm each) and the node potentials are solved directly for 1 A from the pin to each landing.
    python3 grid.py NET [CELL_um]      NET = VDD | VSS
Lower metals (M1 / M2) are left out: they can only add (thin) parallel paths.  Cells are conducting when their centre is
inside the metal, so narrow wires are good to about +-CELL / width."""
import json
import sys
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla
import klayout.db as db
sys.path.insert(0, "/foss/designs/pll_compact/layout")
import pwrmetal  # noqa: E402

net = sys.argv[1]
h = float(sys.argv[2]) if len(sys.argv) > 2 else 0.25
L5 = "/foss/designs/pll_compact/layout/lm5"
j = json.load(open(f"{L5}/pins_c5.json"))
e = {n: (l, x, y) for n, l, x, y in j["p8_labels"]}
keep = pwrmetal.power_metal(f"{L5}/PLL_C5.gds", "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"]})
shapes = keep[2][net]
LAY = [((42, 0), 0.090), ((46, 0), 0.090), ((81, 0), 0.040)]             # M3, M4, M5: ohm / square
VIA = [((40, 0), 0, 1), ((41, 0), 1, 2)]                                   # v3: M3-M4, v4: M4-M5
bb = db.Box()
for ld, _ in LAY:
    bb += shapes[ld].bbox()
x0, y0 = bb.left / 1e3, bb.bottom / 1e3
nx, ny = int(bb.width() / 1e3 / h) + 1, int(bb.height() / 1e3 / h) + 1
masks = []
for ld, _ in LAY:
    m = np.zeros((nx, ny), bool)
    for t in shapes[ld].merged().decompose_trapezoids_to_region().each():
        b = t.bbox()                                                      # boxes (the few 45 deg pieces become bboxes)
        i0, i1 = int(np.ceil((b.left / 1e3 - x0) / h - 0.5)), int(np.floor((b.right / 1e3 - x0) / h - 0.5))
        k0, k1 = int(np.ceil((b.bottom / 1e3 - y0) / h - 0.5)), int(np.floor((b.top / 1e3 - y0) / h - 0.5))
        if i1 >= i0 and k1 >= k0:
            m[i0:i1 + 1, k0:k1 + 1] = True
    masks.append(m)
idx, n = [], 0
for m in masks:
    q = -np.ones(m.shape, np.int64)
    q[m] = np.arange(n, n + m.sum())
    n += int(m.sum())
    idx.append(q)
rows, cols, vals = [], [], []
for (ld, rs), q in zip(LAY, idx):
    for a, b in ((q[:-1, :], q[1:, :]), (q[:, :-1], q[:, 1:])):
        k = (a >= 0) & (b >= 0)
        rows.append(a[k]); cols.append(b[k]); vals.append(np.full(k.sum(), 1 / rs))
for ld, a, b in VIA:
    for v in shapes[ld].each():
        c = v.bbox().center()
        i, k = int((c.x / 1e3 - x0) / h), int((c.y / 1e3 - y0) / h)
        na, nb = idx[a][i, k], idx[b][i, k]
        if na >= 0 and nb >= 0:
            rows.append(np.array([na])); cols.append(np.array([nb])); vals.append(np.array([1 / 4.5]))
r, c, g = map(np.concatenate, (rows, cols, vals))
W = sp.coo_matrix((np.r_[g, g], (np.r_[r, c], np.r_[c, r])), shape=(n, n)).tocsr()
ncc, lab = sp.csgraph.connected_components(W, directed=False)


def cell(x, y, layers=(2, 1, 0), rad=3.0):
    """nearest conducting cell to a point (Metal5 first)"""
    best = None
    i, k, d = int((x - x0) / h), int((y - y0) / h), int(rad / h)
    for q in (idx[l] for l in layers):
        s = q[max(i - d, 0): i + d + 1, max(k - d, 0): k + d + 1]
        o = np.argwhere(s >= 0)
        if len(o):
            o2 = o + [max(i - d, 0) - i, max(k - d, 0) - k]
            m = np.argmin((o2 ** 2).sum(1))
            dist = float(np.sqrt((o2[m] ** 2).sum()) * h)
            if best is None or dist < best[0] - 0.5:
                best = (dist, int(s[tuple(o[m])]))
    return best


pin = cell(e[net.lower()][1], e[net.lower()][2] - 1.0)[1]
main = lab == lab[pin]
print(f"{net}: cell {h} um, {n} cells ({int(main.sum())} connected to the pin through M3..M5)", flush=True)
ren = -np.ones(n, np.int64)
nodes = np.nonzero(main)[0]
nodes = nodes[nodes != pin]
ren[nodes] = np.arange(len(nodes))
deg = np.asarray(W.sum(1)).ravel()
A = (sp.diags(deg) - W).tocsr()[nodes][:, nodes].tocsc()
lu = sla.splu(A, permc_spec="MMD_AT_PLUS_A", options={"SymmetricMode": True})
for nn, blk, x, y in j["land"]:
    if nn == net and blk in ("reg", "chain", "prescaler", "bias", "vtn", "vco", "divider", "tspfd", "pump", "tx", "glue_a", "glue_b"):
        q = cell(x, y)
        if q is None or ren[q[1]] < 0:
            print(f"  {blk:10s} ({x:8.2f},{y:8.2f}): not on the M3..M5 network")
            continue
        b = np.zeros(len(nodes)); b[ren[q[1]]] = 1
        print(f"  {blk:10s} ({x:8.2f},{y:8.2f}): pin -> landing {lu.solve(b)[ren[q[1]]]:7.3f} ohm  (cell {q[0]:.2f} um away)", flush=True)

# where the resistance sits: 1 A pin -> HOT landing; dissipation per 10 x 10 um tile and layer, with the local width
hot = sys.argv[3] if len(sys.argv) > 3 else None
if hot:
    x, y = next((x, y) for nn, b, x, y in j["land"] if nn == net and b == hot)
    q = cell(x, y)[1]
    b = np.zeros(len(nodes)); b[ren[q]] = 1
    v = np.zeros(n); v[nodes] = lu.solve(b)
    ij = np.zeros((n, 3))
    for l, m in enumerate(idx):
        k = np.argwhere(m >= 0)
        ij[m[m >= 0]] = np.c_[k, np.full(len(k), l)]
    P = {}
    dv = v[r] - v[c]
    pw = g * dv ** 2
    tile = 10.0
    xx, yy = x0 + (ij[r, 0] + 0.5) * h, y0 + (ij[r, 1] + 0.5) * h
    la, lb = ij[r, 2].astype(int), ij[c, 2].astype(int)
    key = np.c_[(xx // tile).astype(int), (yy // tile).astype(int), np.where(la == lb, la + 3, 10 + la)]
    for kk, p in zip(map(tuple, key[pw > 1e-9]), pw[pw > 1e-9]):
        P[kk] = P.get(kk, 0) + p
    tot = sum(P.values())
    via_tot = sum(p for k, p in P.items() if k[2] >= 10)
    print(f"1 A to {hot}: total {tot:.2f} ohm, of which vias {via_tot:.2f} ohm")
    print("  by layer:", {f"M{l}": round(sum(p for k, p in P.items() if k[2] == l), 2) for l in (3, 4, 5)})
    print("  largest tiles (ohm; x, y = tile corner, PLL frame um):")
    for k, p in sorted(P.items(), key=lambda t: -t[1])[:22]:
        print(f"    {p:6.3f}  {'M%d' % k[2] if k[2] < 10 else 'via%d' % (k[2] - 7)}  ({k[0] * tile:6.0f},{k[1] * tile:6.0f})")
    np.savez(f"hot_{net}.npz", v=v, ij=ij, x0=x0, y0=y0, h=h)
