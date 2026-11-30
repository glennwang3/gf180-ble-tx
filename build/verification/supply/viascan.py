#!/usr/bin/env python3
"""Current in every via3 / via4 of the VDD and VSS nets of the full PLL_C5 (grid.py's network) for an ASSUMED load per
block (mA, below; the PA's 12 mA (FF) returns through VSS at the chain's PA landing), + the IR drop at each landing.
    python3 viascan.py [CELL_um] [GDS]"""
import sys
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla
h = float(sys.argv[1]) if len(sys.argv) > 1 else 0.25
gds = sys.argv[2] if len(sys.argv) > 2 else "/foss/designs/pll_compact/layout/lm5/PLL_C5.gds"
src = open("/foss/designs/pll_compact/sim/bars/grid.py").read().split("# where the resistance sits")[0]
src = src.replace('f"{L5}/PLL_C5.gds"', repr(gds))
src = src.replace("rows, cols, vals = [], [], []", "rows, cols, vals = [], [], []\nvrec = []", 1)
src = src.replace("rows.append(np.array([na])); cols.append(np.array([nb])); vals.append(np.array([1 / 4.5]))",
                  "rows.append(np.array([na])); cols.append(np.array([nb])); vals.append(np.array([1 / 4.5]))\n"
                  "            vrec.append((a + 3, c.x / 1e3, c.y / 1e3, na, nb))")
src = src[:src.index("for nn, blk, x, y in j[\"land\"]:")]
LOAD = {"chain": 7.2, "reg": 2.9, "prescaler": 0.9, "tx": 0.8, "vco": 0.75, "vtn": 0.45, "divider": 0.45, "glue_a": 0.15,
        "glue_b": 0.15, "bias": 0.1, "pump": 0.1, "tspfd": 0.1}        # 14 mA worst case (simulated TT split, scaled to FF)
X0 = 588.5
for NET in ("VDD", "VSS"):
    sys.argv = ["grid.py", NET, str(h)]
    ns = {}
    exec(src, ns)
    j, ren, lu, nodes, n, cell = (ns[k] for k in ("j", "ren", "lu", "nodes", "n", "cell"))
    YB = -j["frame"][1]
    rhs, ports = np.zeros(len(nodes)), []
    for blk, i in LOAD.items():
        L = [(x, y) for nn, b, x, y in j["land"] if nn == NET and b == blk]
        for x, y in L:
            q = cell(0.0, 32.9, (1,)) if blk == "prescaler" else (cell(x, y, (1,)) if blk == "vco" else cell(x, y))
            if q is not None and ren[q[1]] >= 0:
                rhs[ren[q[1]]] += i / len(L)
                ports.append((blk, x, y, q[1]))
    if NET == "VSS":
        x, y = [(x, y) for nn, b, x, y in j["land"] if nn == NET and b == "chain"][-1]
        rhs[ren[cell(x, y)[1]]] += 12.0
    v = np.zeros(n); v[nodes] = lu.solve(rhs)                         # mV (mA * ohm)
    print(f"{NET}: {rhs.sum():.1f} mA in total (assumed); IR drop (mV): "
          + ", ".join(f"{b} {v[q]:.0f}" for b, x, y, q in ports))
    cur = sorted(((abs(v[a] - v[b]) / 4.5, l, x, y) for l, x, y, a, b in ns["vrec"]), reverse=True)
    print(f"  {len(cur)} via3 / via4; over the 0.18 mA PDK limit: {sum(c[0] > 0.18 for c in cur)}, > 0.5 mA: {sum(c[0] > 0.5 for c in cur)}")
    for c, l, x, y in cur[:16]:
        near = sum(1 for c2, l2, x2, y2 in cur if l2 == l and abs(x2 - x) < 1.5 and abs(y2 - y) < 1.5)
        print(f"    {c:5.2f} mA  via{l}  PLL ({x:8.2f},{y:8.2f})  E03 ({x + X0:7.2f},{y + YB:8.2f})  vias within 1.5 um: {near}")
