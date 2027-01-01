"""Second stage of the regulator stronger: supply steps (large signal), loop and noise.    python3 rf6.py"""
import sys, subprocess, os
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/calfix7"); import regfix as F, regn3 as R, rf5
sys.path.insert(0, "/foss/designs/pll_compact/sim/lock"); from moscap_series import NAME as CAPN, SUBCKT as CAPS        # the PDK model of the MOS capacitors stalls in transients
D = rf5.D; CAP = rf5.caps(3, 5)
def steps(tag, txt, cs=("ff-40", "tt27", "ss50"), A=(30, 50, 100, 200, -100)):
    pr = []; txt = CAPS + "\n" + txt.replace(" cap_nmos_03v3 ", f" {CAPN} ")
    for c in cs:
        for a in A:
            n = f"{R.O}/s_{tag}_{c}_{a}"; open(n + ".inc", "w").write(txt); open(n + ".sp", "w").write(f"""step
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{R.libs(c)}
.include "{n}.inc"
.temp {R.LIB[c][1]}
.options klu method=gear reltol=1e-3 abstol=1e-12 vntol=1e-6 itl1=500 itl4=100
Vin VIN 0 PWL(0 3.3 0.5u 3.3 0.51u {3.3 + a / 1e3})
Vct VCTRL 0 DC {R.LK[c]['VCTRL']:.4f}
XR VIN VCTRL VOUT 0 E03_VCO_REG_L
RL VOUT 0 {R.RV[c]}
CL VOUT 0 2p
.nodeset v(vout)={R.LK[c]['VDD_VCO']:.3f}
.control
set noaskquit
tran 1n 5u 0 1n
wrdata {n}.txt v(vout)
quit
.endc
.end
"""); pr.append((c, a, n, subprocess.Popen(["ngspice", "-b", n + ".sp"], cwd=R.O, stdout=open(n + ".log", "w"), stderr=subprocess.STDOUT)))
    o = {}
    for c, a, n, p in pr:
        p.wait(); T = np.loadtxt(n + ".txt"); t, y = T[:, 0], T[:, 1]; s0 = y[(t > .4e-6) & (t < .5e-6)].mean(); w = y[t > .5e-6] - s0; o.setdefault(c, []).append(f"{a:+d}: {w.min() * 1e3:+.0f}..{w.max() * 1e3:+.0f}")
    for c in o: print(f"   {tag} {c}: step (mV): excursion of VDD_VCO (mV)  " + "; ".join(o[c]), flush=True)
if __name__ == "__main__":
    old = F.mk(); print("as built"); steps("old", old)
    for nm, m in (("g1", {}), ("g2", {"MPGATE": (8, 1, 2)}), ("g3", {"MPGATE": (8, 1, 3)}), ("g4", {"MPGATE": (8, 1, 4)})):
        t = F.mk({**D, **m}, {}, {}, (), CAP); F.ev(nm, mods={**D, **m}, add=CAP, corners=("ff-40", "tt27", "ss50")); steps(nm, t)
