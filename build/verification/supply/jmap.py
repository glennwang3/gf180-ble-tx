#!/usr/bin/env python3
"""Current density on Metal3..5 of a supply net (grid.py's network, viascan.py's assumed loads): clusters of cells above
JLIM mA/um with their layer, box and peak, and a picture of the net around the analog core.
    python3 jmap.py NET [GDS] [JLIM] [PNG]"""
import sys
import numpy as np
from scipy import ndimage
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
NET = sys.argv[1]
gds = sys.argv[2] if len(sys.argv) > 2 else "/foss/designs/pll_compact/layout/lm5/PLL_C5.gds"
jlim = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
png = sys.argv[4] if len(sys.argv) > 4 else f"jmap_{NET}.png"
vs = open("/foss/designs/pll_compact/sim/bars/viascan.py").read()
LOAD = eval(vs[vs.index("LOAD = ") + 7: vs.index("X0 = 588.5")])
src = open("/foss/designs/pll_compact/sim/bars/grid.py").read().split("# where the resistance sits")[0]
src = src.replace('f"{L5}/PLL_C5.gds"', repr(gds))
src = src[:src.index("for nn, blk, x, y in j[\"land\"]:")]
sys.argv = ["grid.py", NET, "0.25"]
ns = {}
exec(src, ns)
j, ren, lu, nodes, n, cell, idx, x0, y0, h, LAY = (ns[k] for k in ("j", "ren", "lu", "nodes", "n", "cell", "idx", "x0", "y0", "h", "LAY"))
rhs = np.zeros(len(nodes))
for blk, i in LOAD.items():
    L = [(x, y) for nn, b, x, y in j["land"] if nn == NET and b == blk]
    for x, y in L:
        q = cell(x, y)
        if q is not None and ren[q[1]] >= 0:
            rhs[ren[q[1]]] += i / len(L)
if NET == "VSS":
    x, y = [(x, y) for nn, b, x, y in j["land"] if nn == NET and b == "chain"][-1]
    rhs[ren[cell(x, y)[1]]] += 12.0
v = np.zeros(n); v[nodes] = lu.solve(rhs)
J = []
for (ld, rs), q in zip(LAY, idx):
    V = np.where(q >= 0, v[q], np.nan)
    jx, jy = np.zeros(q.shape), np.zeros(q.shape)
    dx = (V[1:, :] - V[:-1, :]) / rs / h
    dy = (V[:, 1:] - V[:, :-1]) / rs / h
    dx, dy = np.nan_to_num(dx), np.nan_to_num(dy)
    jx[:-1, :] += dx / 2; jx[1:, :] += dx / 2
    jy[:, :-1] += dy / 2; jy[:, 1:] += dy / 2
    J.append(np.where(q >= 0, np.hypot(jx, jy), np.nan))
rows = []
for k, (Jm, nm) in enumerate(zip(J, ("M3", "M4", "M5"))):
    hot = np.nan_to_num(Jm) > jlim
    lab, m = ndimage.label(hot, structure=np.ones((3, 3)))
    for s, o in zip(ndimage.find_objects(lab), range(1, m + 1)):
        w = lab[s] == o
        if w.sum() * h * h < 0.5:
            continue
        rows.append((float(np.nanpercentile(Jm[s][w], 90)), nm, x0 + s[0].start * h, y0 + s[1].start * h,
                     x0 + s[0].stop * h, y0 + s[1].stop * h, w.sum() * h * h))
print(f"{NET}: {rhs.sum():.1f} mA assumed; regions above {jlim} mA/um (90th percentile J, layer, box PLL um, area um2)")
for r in sorted(rows, key=lambda r: -r[0])[:40]:
    print("  %5.2f mA/um  %s  (%7.2f,%7.2f)-(%7.2f,%7.2f)  %7.1f" % r)
fig, ax = plt.subplots(1, 2, figsize=(20, 22))
xs = (-115, 45); ys = (-155, 160)
for a, k, nm in ((ax[0], 1, "Metal4"), (ax[1], 2, "Metal5")):
    Jm = J[k]
    i0, i1 = max(int((xs[0] - x0) / h), 0), min(int((xs[1] - x0) / h), Jm.shape[0])
    k0, k1 = max(int((ys[0] - y0) / h), 0), min(int((ys[1] - y0) / h), Jm.shape[1])
    im = a.imshow(np.clip(Jm[i0:i1, k0:k1], 0.02, 10).T, origin="lower", extent=(x0 + i0 * h, x0 + i1 * h, y0 + k0 * h, y0 + k1 * h),
                  norm=LogNorm(0.02, 10), cmap="turbo", interpolation="nearest")
    a.set_title(f"{NET} {nm}: mA per um of width"); a.grid(alpha=0.3)
    for nn, b, x, y in j["land"]:
        if nn == NET and xs[0] < x < xs[1] and ys[0] < y < ys[1]:
            a.plot(x, y, "k+"); a.text(x + 1, y + 1, b, fontsize=8)
fig.colorbar(im, ax=ax, shrink=0.4)
fig.savefig(png, dpi=60, bbox_inches="tight")
