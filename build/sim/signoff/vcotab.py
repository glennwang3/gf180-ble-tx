"""From a prescaler sweep (sim/bars/RUN, VDD_VCO driven from 1.6 to 3.2 V): the VCO curve for lock.py and the supply load of the VCO cell.
    python3 vcotab.py RUN OUT.txt      ->  OUT.txt: VDD_VCO_V  f_RF_GHz per line;  prints  V37 <V>  RVCO <ohm>"""
import re, sys
import numpy as np
S = "/foss/designs/pll_compact/sim"; sys.path[:0] = [S, S + "/signoff"]
from rawread import read_raw
from pmap2 import periods, means
run, out = sys.argv[1:3]
w = read_raw(f"{S}/bars/{run}/wave.raw"); t = w["time"]; vv = w["v(vdd_vco)"] - w["v(greg)"]
q = periods(t, w["v(o1p)"] - w["v(o1n)"], w["v(prescaled)"] - w["v(gpre)"], vv); o = q[np.argsort(q[:, 3])]
v, f = o[:, 3], 2 * o[:, 2] / o[:, 1] / 1e9
keep = [0]
for i in range(1, len(v)):
    if v[i] - v[keep[-1]] > 0.03 and f[i] > f[keep[-1]]: keep.append(i)
v, f = v[keep], f[keep]
np.savetxt(out, np.column_stack([v, f]), fmt="%.5f")
v37 = float(np.interp(2.402, f, v))
line = next(x for x in open(f"{S}/bars/{run}/t.sp") if x.startswith("BCLAMP")); pts = re.search(r"pwl\(time,([^)]*)\)", line).group(1).split(",")
val = [float(re.sub("[nu]$", "", x)) * {"n": 1e-9, "u": 1e-6}.get(x[-1], 1.0) for x in pts]; target = np.interp(t, val[0::2], val[1::2])
g = np.arange(20e-9, t[-1], 20e-9); i, u = -means(t, (vv - target) / 0.5, g), means(t, vv, g)          # current the clamp gives = what the VCO cell takes
k = np.argsort(u); i37 = float(np.interp(v37, u[k], i[k]))
print(f"{run}: {len(v)} points, {v[0]:.3f} .. {v[-1]:.3f} V, {f[0]:.4f} .. {f[-1]:.4f} GHz")
print(f"V37 {v37:.4f} RVCO {v37 / i37:.0f}")
