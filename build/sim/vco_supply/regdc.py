"""VDD_VCO against VCTRL (DC) of the old and the new regulator (schematic netlists), at 3.0, 3.3 and 3.6 V.   python3 regdc.py"""
import os, subprocess, sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/calfix7"); import regn3 as R
P = "/foss/designs/pll_compact"; O = R.O; N = {"old": (P + "/calfix7/tree/build/spice/macros/E03_VCO_REG_L.spice", ""), "new": (P + "/calfix8/tree/build/spice/macros/E03_VCO_REG_L.spice", " REF FB")}
for c in ("ff-40", "tt27", "tt50", "ss50"):
    for v in (3.0, 3.3, 3.6):
        r = {}
        for k, (net, pp) in N.items():
            n = f"{O}/dc_{k}_{c}_{v}"; open(n + ".sp", "w").write(f"""dc
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{R.libs(c)}
.include "{net}"
.temp {R.LIB[c][1]}
.options klu reltol=1e-4 itl1=500
Vin VIN 0 {v}
Vct VCTRL 0 0
XR VIN VCTRL VOUT 0{pp} E03_VCO_REG_L
RL VOUT 0 {R.RV[c]}
.control
set noaskquit
dc Vct {v} 0 -0.05
wrdata {n}.txt v(vout) i(vin)
quit
.endc
.end
"""); subprocess.run(["ngspice", "-b", n + ".sp"], cwd=O, capture_output=True); a = np.loadtxt(n + ".txt"); r[k] = (a[:, 0], a[:, 1], -a[:, 3])
        x, o, io = r["old"]; _, w, iw = r["new"]; need = R.LK[c]["VDD_VCO"]; print(f"{c:6s} vdd {v}: highest VDD_VCO old {o.max():.3f}, new {w.max():.3f} V (channel 37 needs {need:.3f}); lowest {o.min():.3f} / {w.min():.3f}; largest difference {1e3 * np.abs(o - w).max():.1f} mV at VCTRL {x[np.argmax(np.abs(o - w))]:.2f}; VCTRL for channel 37 {np.interp(need, o[::-1], x[::-1]):.3f} / {np.interp(need, w[::-1], x[::-1]):.3f} V; supply current {1e3 * np.interp(need, o[::-1], io[::-1]):.2f} / {1e3 * np.interp(need, w[::-1], iw[::-1]):.2f} mA", flush=True)
