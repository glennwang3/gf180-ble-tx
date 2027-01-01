"""PLL loop gain at the lock point from the extracted loop partition: pump current into the loop filter -> VDD_VCO (AC), VCO slope and pump current of the same corner.
   python3 pllpm.py new|old CORNER[,..]"""
import json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/calfix7"); import regn3 as R
P = "/foss/designs/pll_compact"; O = P + "/sim/psrr/regpex"; os.chdir(O); v = sys.argv[1]; NET = {"new": P + "/calfix8/wire/new_loop/LOOP_lock.spice", "old": P + "/calfix7/wire/new_loop/LOOP_lock.spice"}[v]; ICP = {"ff-40": 0.65e-6, "tt27": 0.47e-6, "tt50": 0.45e-6, "ss50": 0.40e-6}
for c in sys.argv[2].split(","):
    lk = R.LK[c]; n = f"pm_{v}_{c}"; C2 = next(l.split()[1] for l in open(NET) if "cap_nmos" in l and "c_width=20.4u" in l); open(n + ".sp", "w").write(f"""pll {c}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{R.libs(c)}
.include "{NET}"
.temp {R.LIB[c][1]}
.options klu reltol=1e-3 abstol=1e-12 vntol=1e-6 itl1=500 rshunt=1e15
Vdd VDD 0 DC 3.3
Vclk CLKP 0 0
Vrst RSTP 0 3.3
Vfd FDIN 0 0
Vfb FB 0 0
CPADA FDOUT 0 10f
CPADE FDOE 0 10f
XL VDD_VCO VDD 0 UPB DN IB TB REF FB VCTRL CLKP RSTP FDIN FDOE FDOUT PFDFB LOOP_PART
Vct vcdc 0 DC {lk['VCTRL']:.4f}
Lct vcdc VCTRL 1e12
Ipump 0 VCTRL DC 0 AC 1
RVCO VDD_VCO 0 {R.RV[c]}
CVCO VDD_VCO 0 2p
.nodeset v(vdd_vco)={lk['VDD_VCO']:.3f} v(tb)=2.306 v(vctrl)={lk['VCTRL']:.4f}
.control
set noaskquit
op
print v(vctrl) v(vdd_vco)
ac dec 40 100 1meg
wrdata {n}.txt v(vctrl) v(vdd_vco)
quit
.endc
.end
"""); r = subprocess.run(["ngspice", "-b", n + ".sp"], capture_output=True, text=True); a = np.loadtxt(n + ".txt"); f = a[:, 0]; Zc, Z = a[:, 1] + 1j * a[:, 2], a[:, 4] + 1j * a[:, 5]; K = R.K_(c) / 2; d = 1e-6 / 2          # ring Hz per volt; half a reference period of delay for the sampling
    for nm, z in (("with the regulator", Z),):
        L = ICP[c] / (2 * np.pi) * z * 2 * np.pi * K / (2j * np.pi * f * 1201) * np.exp(-2j * np.pi * f * d); k = np.nonzero(np.abs(L) < 1)[0][0]; fc = np.exp(np.interp(0, [np.log(abs(L[k])), np.log(abs(L[k - 1]))], [np.log(f[k]), np.log(f[k - 1])])); ph = np.degrees(np.unwrap(np.angle(L))); pm = 180 + np.interp(np.log(fc), np.log(f), ph); pm -= 360 * round((pm - 60) / 360); T = L / (1 + L); g = np.nonzero(ph - ph[0] < -180 - (ph[0] + 0) + 0)[0]
        u = ph - 360 * round((ph[0] + 130) / 360); gm = np.nonzero(u < -180)[0]; print(f"{v} {c}: crossover {fc / 1e3:.1f} kHz, phase margin {pm:.0f} deg, gain margin {-20 * np.log10(abs(L[gm[0]])) if len(gm) else 99:.0f} dB, closed-loop peak {20 * np.log10(np.abs(T).max()):.1f} dB", re.findall(r"v\((\w+)\) = (\S+)", r.stdout))
