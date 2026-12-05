#!/usr/bin/env python3
"""Transient confirmation of a mismatch sample: trkpex.py's deck (extracted DAC partition, the data run's codes) with the
sample's netlist (dacmm.py, same seed -> same mismatch), then the index exactly as trkpex.py.
    TAG=_tran KEEPNET=1 python3 dacmm.py CORNER SEED      (writes dacmm/ar<AR>_tran/<c>/net_s<SEED>.spice)
    python3 dacmm_tran.py CORNER SEED [AR]"""
import os
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
sys.path.insert(0, "/foss/designs/pll_compact/sim/signoff")
from rawread import read_raw  # noqa: E402

S = "/foss/designs/pll_compact/sim/signoff"
c, seed = sys.argv[1], int(sys.argv[2])
ar = sys.argv[3] if len(sys.argv) > 3 else "6"
sys.argv = sys.argv[:1]                                  # trackbuf (imported by trackgfsk) parses sys.argv[2:] as NAME=value
import trackgfsk as tg  # noqa: E402
SLOPE = {"ff-40": 9.854, "ss50": 6.764, "tt27": 8.508, "tt50": 8.294}[c]
net = f"{S}/dacmm/ar{ar}_tran/{c}/net_s{seed}.spice"
assert os.path.exists(net), net
d = f"{S}/dacmm/ar{ar}_tran/{c}/tran_s{seed}"
os.makedirs(d, exist_ok=True)
TPX = os.environ.get("TRKPEX_DIR", f"{S}/trkpex")
deck = open(f"{TPX}/{c}/dac.sp").read()
old = f'.include "{TPX}/{c}/dac_part_s.spice"'
assert old in deck
open(f"{d}/dac.sp", "w", newline="\n").write(deck.replace(old, f'.include "{net}"'))
open(f"{d}/.spiceinit", "w", newline="\n").write("set ngbehavior=hsa\n")
if not os.path.exists(f"{d}/dac.raw"):
    subprocess.run("ngspice -b dac.sp > log_dac.txt 2>&1", shell=True, cwd=d)
code = np.loadtxt(f"{S}/../bars/tx4_ff-40/codes.txt").astype(int)
w = read_raw(f"{d}/dac.raw")
t = w["time"]
assert t[-1] > 0.999 * (tg.TS + len(code) * tg.TC), "stopped early"
h, d21, k, ok = tg.index(t, w["v(dac_m)"], code, SLOPE)
# the same with VTUNE (VTN included), referred to DAC_M by the nominal transient's ratio
n = read_raw(f"{TPX}/{c}/dac.raw")
r = np.polyfit(n["v(dac_m)"], n["v(vtune)"], 1)[0]
mv = np.interp(n["time"], t, w["v(vtune)"]) / r
h2, d212, _, ok2 = tg.index(n["time"], mv, code, SLOPE)
print(f"{c} s{seed} transient: index {h:.4f} (DAC_M) / {h2:.4f} (VTUNE), df2/df1 {d21:.3f} / {d212:.3f}, bits {'OK' if ok and ok2 else 'WRONG'}")
