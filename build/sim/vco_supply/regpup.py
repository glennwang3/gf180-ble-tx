"""Power-up of the regulator as extracted from the layout: vdd 0 -> 3.3 V in 100 ns, VCTRL 0 -> channel 37 between 150 and 300 ns (as the power-up runs of the RF part), VCO as a resistor that draws current
above 1 V.    python3 regpup.py CORNER new|old"""
import os, re, subprocess, sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/calfix7"); import regn3 as R
P = "/foss/designs/pll_compact"; O = P + "/sim/psrr/regpex"; os.chdir(O); c, v = sys.argv[1:3]; NET = {"new": P + "/calfix8/wire/new_loop/LOOP_lock.spice", "old": P + "/calfix7/wire/new_loop/LOOP_lock.spice"}[v]; lk = R.LK[c]; n = f"pu_{v}_{c}"
open(n + ".sp", "w").write(f"""power-up {c}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{R.libs(c)}
.include "{NET}"
.temp {R.LIB[c][1]}
.options klu method=gear reltol=1e-3 abstol=1e-12 vntol=1e-6 itl4=100 rshunt=1e12
Vdd VDD 0 PWL(0 0 100n 3.3)
Vclk CLKP 0 0
Vrst RSTP 0 0
Vfd FDIN 0 0
Vfb FB 0 0
CPADA FDOUT 0 10f
CPADE FDOE 0 10f
XL VDD_VCO VDD 0 UPB DN IB TB REF FB VCTRL CLKP RSTP FDIN FDOE FDOUT PFDFB LOOP_PART
Vct VCTRL 0 PWL(0 0 150n 0 300n {lk['VCTRL']:.4f})
BVCO VDD_VCO 0 I = (v(vdd_vco) > 1) ? (v(vdd_vco)-1)*{lk['VDD_VCO'] / R.RV[c] / (lk['VDD_VCO'] - 1):.6e} : 0
CVCO VDD_VCO 0 2p
.control
set noaskquit
save v(vdd_vco) v(vctrl)
tran 1n 12u 0 1n uic
wrdata {n}.txt v(vdd_vco)
quit
.endc
.end
"""); r = subprocess.run(["nice", "-n", "1", "ngspice", "-b", n + ".sp"], capture_output=True, text=True); open(n + ".log", "w").write(r.stdout + r.stderr); T = np.loadtxt(n + ".txt"); t, y = T[:, 0] * 1e6, T[:, 1]; e = y[-50:].mean(); k = np.nonzero(np.abs(y - e) > 0.01)[0]; m = t > 0.3; i = np.argmin(y[m]); print(f"{v} {c}: ends at {t[-1]:.1f} us with {e:.4f} V (lock {lk['VDD_VCO']:.3f}); highest {y.max():.2f} V, lowest after 0.3 us {y[m][i]:.2f} V at {t[m][i]:.2f} us; within 10 mV after {t[k[-1]]:.2f} us | " + " ".join(f"{x:g}:{np.interp(x, t, y):.2f}" for x in (.1, .2, .3, .5, .7, 1, 1.2, 1.5, 1.7, 2, 2.5, 3, 4, 6, 8, 12)), flush=True)
