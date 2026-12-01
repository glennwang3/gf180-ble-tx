#!/usr/bin/env python3
"""Exact reduction of the resistor network of an extracted netlist (no approximation, for simulation speed):
  * a node that only joins resistors (no device, no capacitor, not a port, not in KEEP) is eliminated by the star-mesh
    transformation when it has at most MAXDEG neighbours: dangling -> dropped, series -> one resistor, star -> triangle,
    4 neighbours -> at most 6 resistors (parallel ones merge)
  * parallel resistors between the same two nodes are merged
Capacitors, devices and ports are not touched.  The impedance between all remaining nodes is unchanged; check with
"rreduce.py --check IN OUT SUBCKT" (conductance matrices: solves random currents into shared nodes in both networks).
    python3 rreduce.py IN.spice OUT.spice SUBCKT [KEEPNODE ...]     (env MAXDEG, default 4)
"""
import os
import re
import sys
from collections import defaultdict
import numpy as np

NUM = re.compile(r"([0-9.eE+-]+)([a-zA-Z]*)$")
MUL = {"": 1.0, "m": 1e-3, "u": 1e-6, "k": 1e3, "meg": 1e6, "n": 1e-9}


def val(x):
    m = NUM.match(x)
    return float(m.group(1)) * MUL[m.group(2).lower()]


def parse(path, name):
    s = re.sub(r"\n\+", " ", open(path).read())
    m = re.search(rf"^\.subckt {name} (.*)$", s, re.M)
    a, b = s.index(m.group(0)), s.index("\n.ends", s.index(m.group(0)))
    ports = m.group(1).split()
    res, rest, used = [], [], set(ports)
    for ln in s[a + len(m.group(0)):b].splitlines():
        t = ln.split()
        if t and t[0][0] in "Rr" and len(t) == 4 and NUM.match(t[3]):
            res.append((t[1], t[2], val(t[3])))
        else:
            rest.append(ln)
            used.update(t[1:])
    return s[:a], m.group(0), s[b:], ports, res, rest, used


def reduce(res, fixed, maxdeg):
    g = defaultdict(dict)                                  # node -> {neighbour: conductance}

    def add(p, q, c):
        if p != q:
            g[p][q] = g[p].get(q, 0.0) + c
            g[q][p] = g[q].get(p, 0.0) + c

    for p, q, r in res:
        add(p, q, 1.0 / r)
    todo = [n for n in g if n not in fixed]
    for deg in range(1, maxdeg + 1):
        stack = [n for n in todo if n in g]
        while stack:
            n = stack.pop()
            if n not in g or n in fixed or len(g[n]) > deg:
                continue
            nb = list(g[n].items())
            tot = sum(c for _, c in nb)
            for k, _ in nb:
                del g[k][n]
            del g[n]
            for i in range(len(nb)):
                for j in range(i):
                    add(nb[i][0], nb[j][0], nb[i][1] * nb[j][1] / tot)
            stack.extend(k for k, _ in nb if k not in fixed)
    return g


def main():
    src, dst, name = sys.argv[1:4]
    maxdeg = int(os.environ.get("MAXDEG", "4"))
    head, sub, tailtxt, ports, res, rest, used = parse(src, name)
    fixed = used | set(sys.argv[4:])
    nodes = {n for r in res for n in r[:2]}
    assert min(r[2] for r in res) > 0, "zero or negative resistor"
    for n in sys.argv[4:]:
        assert n in nodes, ("no such node", n)
    g = reduce(res, fixed, maxdeg)
    out = []
    for p in g:
        for q, c in g[p].items():
            if p < q:
                out.append(f"Rq{len(out)} {p} {q} {1.0 / c:.9g}")
    open(dst, "w", newline="\n").write(f"* {src}: resistor network reduced exactly by rreduce.py (MAXDEG {maxdeg})\n" + head + sub +
                                       "\n".join(rest) + "\n" + "\n".join(out) + tailtxt)
    print(f"{name}: {len(res)} resistors / {len(nodes)} nodes -> {len(out)} resistors / {len(g)} nodes "
          f"({len(nodes & fixed)} nodes touch a device, a capacitor or a port)")


def check():
    import scipy.sparse as sp
    import scipy.sparse.linalg as sl
    src, dst, name = sys.argv[2:5]
    A, B = parse(src, name), parse(dst, name)
    ra, rb = A[4], B[4]
    print("other lines identical:", sorted(x for x in A[5] if x.strip()) == sorted(x for x in B[5] if x.strip()), len(A[5]))
    shared = sorted({n for r in ra for n in r[:2]} & {n for r in rb for n in r[:2]})
    rng = np.random.default_rng(1)
    cur = {n: rng.normal() for n in shared}

    def solve(res):
        idx = {n: i for i, n in enumerate(sorted({n for r in res for n in r[:2]}))}
        i, j, v = [], [], []
        for p, q, r in res:
            a, b, c = idx[p], idx[q], 1 / r
            i += [a, b, a, b]; j += [a, b, b, a]; v += [c, c, -c, -c]
        n = len(idx)
        G = sp.csc_matrix((v, (i, j)), shape=(n, n))
        # every shared node also gets 1e-3 S to ground (as devices would), so separate nets are all solvable
        d = np.zeros(n); rhs = np.zeros(n)
        for s in shared:
            d[idx[s]] = 1e-3; rhs[idx[s]] = cur[s]
        x = sl.spsolve((G + sp.diags(d)).tocsc(), rhs)
        return np.array([x[idx[s]] for s in shared])

    a, b = solve(ra), solve(rb)
    print(f"{len(shared)} shared nodes, random current into each: largest voltage {np.abs(a).max():.1f} V, "
          f"largest difference {np.abs(a - b).max():.2e} V")


if __name__ == "__main__":
    check() if sys.argv[1] == "--check" else main()
