"""Read a FasterCap log (coordinates in um, so values x 1e-6 are F).  python3 fcread.py LOG -> dict (fF)"""
import re, sys
import numpy as np
def read(f):
    t = open(f, errors="replace").read(); b = t[t.rindex("Capacitance matrix is:"):].splitlines()[2:]
    n, M = [], []
    for l in b:
        m = re.match(r"g\d+_(\S+)\s+(.*)", l)
        if not m: break
        n.append(m.group(1)); M.append([float(v) for v in m.group(2).split()])
    M = np.array(M) * 1e9; return n, 0.5 * (M + M.T)
if __name__ == "__main__":
    for f in sys.argv[1:]:
        n, M = read(f); print(f, " ".join(f"{a} {M[i, i]:.2f}" for i, a in enumerate(n)))
