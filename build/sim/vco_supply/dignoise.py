"""Noise of the digital part (UART + modulator) on the VCO supply.  Loop partition with its supply wiring from the pads (netlist of the lock runs, reduced again so that the landings of glue_a,
regulator and VCO ground stay as nodes), board and bond wires as in the RF runs.  AC: 1 A drawn at the digital part's supply branch -> VDD_VCO against the VCO's ground (ohm).
Then the supply current of a whole packet (December pad-to-pad run, TT/27) through this transfer and the VCO's sensitivity: frequency error against time, spurs.      python3 dignoise.py [prep]"""
import json, os, re, subprocess, sys
import numpy as np
P = "/foss/designs/pll_compact"; S = P + "/sim"; O = S + "/psrr"; os.makedirs(O, exist_ok=True); D = P + "/calfix6/out_a/pex_loop"; NET = O + "/LOOP_tx.spice"
KEEP = ["VDD.n1271", "VSS.n2389", "VDD.n1906", "VSS.n3137", "VSS.n1896"]
if not os.path.exists(NET):
    r = subprocess.run(["python3", S + "/signoff/rreduce.py", D + "/LOOP_PART_once_lin_nd.spice", O + "/LOOP_tx_lin.spice", "LOOP_PART"] + KEEP, capture_output=True, text=True); print(r.stdout[-400:], r.stderr[-300:])
    r = subprocess.run(["python3", S + "/lock/mosq.py", O + "/LOOP_tx_lin.spice", O + "/LOOP_tx_s.spice"], capture_output=True, text=True); print(r.stdout[-300:], r.stderr[-300:])
    t = open(O + "/LOOP_tx_s.spice").read(); m = re.search(r"^\.subckt LOOP_PART .*$", t, re.M); assert "\n+" not in t[m.start():m.end() + 3]; t = t.replace(m.group(0), m.group(0) + " " + " ".join(KEEP), 1)
    for k in KEEP: assert len(re.findall(r"(?<=\s)" + re.escape(k) + r"(?=\s)", t)) > 1, k
    open(NET, "w").write(t)
if sys.argv[1:] == ["prep"]: sys.exit()
os.chdir(O); LIB = {"ff-40": ("ff", -40), "tt27": ("typical", 27), "tt50": ("typical", 50), "ss50": ("ss", 50)}; RV = {"ff-40": 2655, "tt27": 2641, "tt50": 2626, "ss50": 2638}
LK = {c: json.load(open(f"{P}/calfix6/paper/cold/cold_{c}.json")) for c in LIB}
BOARD = """Vsup vs0 0 3.3
Lsup vs0 vs1 50n
Rsup vs1 nb 0.1
R10u nb c10a 5m
L10u c10a c10b 1.5n
C10u c10b 0 10u
R100n nb c1a 20m
L100n c1a c1b 0.9n
C100n c1b 0 100n
Ltrace nb nt 0.5n
Lbondd nt xbondd 1.2n
Rbondd xbondd dvdd 0.02
Lbard dvdd xbard 0.12n
Rbard xbard vddp 0.02
Lbars vssp xbars 0.54n
Rbars xbars dvss 0.02
Lbonds dvss xbonds 1.2n
Rbonds xbonds 0 0.02"""
IDEAL = "Vsup vddp 0 3.3\nVgnd vssp 0 0"
def ac(c, board, tag, vcmode):
    lib, T = LIB[c]; libs = "\n".join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
    vct = f"Vct vct0 vssp DC {LK[c]['VCTRL']:.4f}\nLct vct0 VCTRL 1e9" if vcmode == "free" else f"Vct VCTRL regg DC {LK[c]['VCTRL']:.4f}"
    open(f"dn_{tag}.sp", "w").write(f"""digital noise {tag}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "{NET}"
.temp {T}
.options klu method=gear reltol=1e-3 abstol=1e-12 vntol=1e-6 itl1=500 rshunt=1e15
{board}
Vclk CLKP vssp 0
Vrst RSTP vssp 3.3
Vfd FDIN vssp 0
Vfb FB vssp 0
CPADA FDOUT vssp 10f
CPADE FDOE vssp 10f
XL VDD_VCO vddp vssp UPB DN IB TB REF FB VCTRL CLKP RSTP FDIN FDOE FDOUT PFDFB txv txg regv regg vcog LOOP_PART
{vct}
RVCO VDD_VCO vcog {RV[c]}
CVCO VDD_VCO vcog 2p
CDEC vddp xdec 101.8p
RDEC xdec vssp 0.5
Itx txv txg DC 0 AC 1
.control
set noaskquit
op
print v(vdd_vco) v(vctrl) v(vddp) v(vssp) v(regv) v(regg)
ac dec 20 1k 1g
wrdata dn_{tag}.txt v(vdd_vco) v(vcog) v(regv) v(regg) v(txv) v(txg) v(vctrl) v(vddp) v(vssp)
quit
.endc
.end
"""); open(".spiceinit", "w").write("set ngbehavior=hsa\nset num_threads=1\n"); r = subprocess.run(["ngspice", "-b", f"dn_{tag}.sp"], capture_output=True, text=True); open(f"dn_{tag}.log", "w").write(r.stdout + r.stderr)
    a = np.loadtxt(f"dn_{tag}.txt"); return a[:, 0], [a[:, 3 * i + 1] + 1j * a[:, 3 * i + 2] for i in range(9)]
if __name__ == "__main__":
    for c in (sys.argv[1:] or LIB):
        for b, tag in ((IDEAL, "ideal"), (BOARD, "board")):
            f, (vv, gv, rv, rg, tv, tg, vc, pv, pg) = ac(c, b, f"{c}_{tag}", "fixed"); g = lambda y, x: float(np.interp(np.log10(x), np.log10(f), np.abs(y)))
            print(f"{c} {tag:5s}: " + "; ".join(f"{x / 1e6:g} MHz: VDD_VCO {g(vv - gv, x):.1f}, regulator supply {g(rv - rg, x):.2f}, at the digital part {g(tv - tg, x):.1f} ohm" for x in (1e3, 1e6, 8e6, 16e6, 32e6, 64e6)), flush=True)
