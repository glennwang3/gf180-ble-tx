# per net (with its resistive sub-nodes): total extracted capacitance and the part that couples to VDD, before -> after
import re, sys
def load(f):
    tot, vdd = {}, {}
    for ln in open(f):
        t = ln.split()
        if len(t) >= 4 and t[0][0] == "C" and t[3][-1] == "f":
            c = float(t[3][:-1])
            a, b = (re.split(r"[.][nt]\d+$", n)[0] for n in t[1:3])
            for n, o in ((a, b), (b, a)):
                if n != o:
                    tot[n] = tot.get(n, 0) + c
                    if o == "VDD":
                        vdd[n] = vdd.get(n, 0) + c
    return tot, vdd
A, B = (load(f"/foss/designs/pll_compact/layout/lm5/{d}/RF_PART_rcpex.spice") for d in sys.argv[1:3])
print("net            total fF: before   after   change |  to VDD: before   after")
for n in "VTUNE DAC_M VCTRL VDD_VCO TAIL_BIAS CP_IBIAS CORE_CLK PRESCALED MC RF_DRV1 D1 PA_DRAIN O1P O1N O2P O2N O3P O3N O4P O4N DOUBLER_K MIM_TOP".split():
    print(f"{n:12s} {A[0].get(n, 0):16.2f} {B[0].get(n, 0):8.2f} {B[0].get(n, 0) - A[0].get(n, 0):+8.2f} | {A[1].get(n, 0):14.2f} {B[1].get(n, 0):8.2f}")
