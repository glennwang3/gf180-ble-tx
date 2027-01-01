"""How the regulator takes quick supply steps (10 ns edge): largest excursion of VDD_VCO.   python3 regstep.py CORNER new|old [mV,mV,...] [netlist]     (netlists written by regpex.py / here)"""
import json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/calfix7"); import regn3 as R
P = "/foss/designs/pll_compact"; O = P + "/sim/psrr/regpex"; os.chdir(O); c, v = sys.argv[1:3]; A = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "10,20,30,50,-50").split(",")]; NET = sys.argv[4] if len(sys.argv) > 4 else {"new": P + "/calfix8/wire/new_loop/LOOP_lock.spice", "old": P + "/calfix7/wire/new_loop/LOOP_lock.spice"}[v]; lk = R.LK[c]; pr = []
for a in A:
    n = f"st_{v}_{c}_{a:g}"; open(n + ".sp", "w").write(f"""step {c}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{R.libs(c)}
.include "{NET}"
.temp {R.LIB[c][1]}
.options klu method=gear reltol=1e-3 abstol=1e-12 vntol=1e-6 itl1=500 itl4=100 rshunt=1e15
Vdd VDD 0 PWL(0 3.3 0.5u 3.3 0.51u {3.3 + a / 1e3:.4f})
Vclk CLKP 0 0
Vrst RSTP 0 3.3
Vfd FDIN 0 0
Vfb FB 0 0
CPADA FDOUT 0 10f
CPADE FDOE 0 10f
XL VDD_VCO VDD 0 UPB DN IB TB REF FB VCTRL CLKP RSTP FDIN FDOE FDOUT PFDFB LOOP_PART
Vct VCTRL 0 DC {lk['VCTRL']:.4f}
RVCO VDD_VCO 0 {R.RV[c]}
CVCO VDD_VCO 0 2p
.nodeset v(vdd_vco)={lk['VDD_VCO']:.3f} v(tb)=2.306
.control
set noaskquit
save v(vdd_vco)
tran 1n 4u 0 1n
wrdata {n}.txt v(vdd_vco)
quit
.endc
.end
"""); pr.append((a, n, subprocess.Popen(["nice", "-n", "2", "ngspice", "-b", n + ".sp"], stdout=open(n + ".log", "w"), stderr=subprocess.STDOUT)))
    while sum(p.poll() is None for _, _, p in pr) >= 4: pr[0][2].poll(); subprocess.run(["sleep", "1"])
for a, n, p in pr:
    p.wait(); T = np.loadtxt(n + ".txt"); t, y = T[:, 0], T[:, 1]; s0 = y[(t > .4e-6) & (t < .5e-6)].mean(); w = y[t > .5e-6] - s0; k = np.nonzero(np.abs(w - w[-50:].mean()) > 5e-3)[0]; print(f"{v} {c}: vdd {a:+.0f} mV in 10 ns -> VDD_VCO {w.min() * 1e3:+.0f} .. {w.max() * 1e3:+.0f} mV, back within 5 mV after {(t[t > .5e-6][k[-1]] - .5e-6) * 1e6 if len(k) else 0:.2f} us", flush=True)
