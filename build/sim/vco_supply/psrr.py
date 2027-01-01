"""Supply noise into the VCO supply: AC analysis of the loop partition (bias, regulator, loop filter; extracted, netlist of the lock runs) at the lock point, VCTRL held (the PLL is slower
than the noise looked at).      python3 psrr.py      -> sim/psrr/psrr.json"""
import json, os, re, subprocess
import numpy as np
P = "/foss/designs/pll_compact"; S = P + "/sim"; O = S + "/psrr"; os.makedirs(O, exist_ok=True); os.chdir(O)
LIB = {"ff-40": ("ff", -40), "tt27": ("typical", 27), "tt50": ("typical", 50), "ss50": ("ss", 50)}; RV = {"ff-40": 2655, "tt27": 2641, "tt50": 2626, "ss50": 2638}
LK = {c: json.load(open(f"{P}/calfix6/paper/cold/cold_{c}.json")) for c in LIB}; NET = P + "/calfix6/out_a/pex_loop/LOOP_PART_once_s_nd_red.spice"; out = {}
for c, (lib, T) in LIB.items():
    libs = "\n".join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
    for v in (3.3,):
        open(f"ac_{c}.sp", "w").write(f"""supply noise {c}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "{NET}"
.temp {T}
.options klu method=gear reltol=1e-3 abstol=1e-12 vntol=1e-6 itl1=500 rshunt=1e15
Vdd VDD 0 DC {v} AC 1
Vclk CLKP 0 0
Vrst RSTP 0 {v}
Vref_fd FDIN 0 0
Vfb FB 0 0
CPADA FDOUT 0 10f
CPADE FDOE 0 10f
XL VDD_VCO VDD 0 UPB DN IB TB REF FB VCTRL CLKP RSTP FDIN FDOE FDOUT PFDFB LOOP_PART
Vct VCTRL 0 DC {LK[c]['VCTRL']:.4f}
RVCO VDD_VCO 0 {RV[c]}
CVCO VDD_VCO 0 2p
.control
set noaskquit
op
print v(vdd_vco) v(vctrl) v(tb) v(ib) v(upb) v(dn)
ac dec 20 10 1g
wrdata ac_{c}.txt v(vdd_vco) v(tb)
alter Vdd dc = {v + 0.05}
op
print v(vdd_vco)
alter Vdd dc = {v - 0.05}
op
print v(vdd_vco)
quit
.endc
.end
""")
        open(".spiceinit", "w").write("set ngbehavior=hsa\nset num_threads=1\n"); r = subprocess.run(["ngspice", "-b", f"ac_{c}.sp"], capture_output=True, text=True); open(f"ac_{c}.log", "w").write(r.stdout + r.stderr)
        vals = [float(x) for x in re.findall(r"^v\(vdd_vco\) = (\S+)", r.stdout, re.M)]; oth = {k: float(x) for k, x in re.findall(r"^v\((vctrl|tb|ib|upb|dn)\) = (\S+)", r.stdout, re.M)}
        a = np.loadtxt(f"ac_{c}.txt"); f, h = a[:, 0], a[:, 1] + 1j * a[:, 2]
        g = lambda x: float(np.interp(np.log10(x), np.log10(f), np.abs(h))); pk = int(np.argmax(np.abs(h))); dc = abs(h[0]); k3 = np.where((np.abs(h) < dc / 2 ** 0.5) & (f > f[pk]))[0]
        out[c] = dict(VDD_VCO=vals, lock=LK[c]["VDD_VCO"], other=oth, dc_slope=(vals[1] - vals[2]) / 0.1, H={x: g(x) for x in (100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8)}, peak=[float(f[pk]), float(abs(h[pk]))], f3dB=float(f[k3[0]]) if len(k3) else None)
        print(c, json.dumps(out[c]))
json.dump(out, open("psrr.json", "w"), indent=1)
