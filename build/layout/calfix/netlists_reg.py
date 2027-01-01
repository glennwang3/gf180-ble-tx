"""Schematic netlists of the repository (build/spice, lvs_config.json) for the quieter regulator, from the netlists before it and the REG_CAPS.spice that regquiet.py writes.
   python3 netlists_reg.py REPOSITORY REG_CAPS.spice"""
import sys
T, C = sys.argv[1:3]; M = T + "/build/spice/macros/"
f = M + "E03_VCO_REG_L.spice"; s = open(f).read(); L = []; seen = set()
N = {"XMMIR": ("MIR MIR VSS VSS nfet_03v3", 5, 5, 1), "XMPULL": ("DRIVE MIR VSS VSS nfet_03v3", 5, 5, 1),
     "XMPLUS": ("MIR REF TAIL VIN pfet_03v3", 8, 1, 10), "XMMINUS": ("DRIVE FB TAIL VIN pfet_03v3", 8, 1, 10), "XMPGATE": ("GATE PBIAS VIN VIN pfet_03v3", 8, 1, 3)}
if ".subckt E03_VCO_REG_L VIN VCTRL VOUT VSS REF FB\n" not in s:
    for l in s.splitlines():
        if l.startswith(".subckt E03_VCO_REG_L "):
            l = ".subckt E03_VCO_REG_L VIN VCTRL VOUT VSS REF FB"
        k = l.split("_")[0]
        if k in N:
            if k in seen:
                continue
            seen.add(k); n, w, ln, m = N[k]
            assert " ".join(l.split()[1:6]) == n, (l, n)
            L += [f"{k}_{i} {n} w={w}u l={ln}u" for i in range(m)]
            continue
        L.append(l)
    assert seen == set(N), seen
    open(f, "w", newline="\n").write("\n".join(L) + "\n")
s = open(C).read().replace(".subckt REG_CAPS ", ".subckt E03_REG_CAPS ").replace(".ends REG_CAPS", ".ends E03_REG_CAPS")
open(M + "E03_REG_CAPS.spice", "w", newline="\n").write(
    "* E03_REG_CAPS: capacitors of the VCO supply regulator: CREF (REF - VSS), CFF (VOUT - FB), COUT (VOUT - VSS).\n"
    "* LVS reference of GDS cell E03_REG_CAPS, written by build/layout/calfix/regquiet.py\n" + s)
f = T + "/build/spice/E03_lvs.spice"; s = open(f).read(); a = "Xreg vdd VCTRL VDD_VCO vss E03_VCO_REG_L\n"
if "E03_REG_CAPS" not in s:
    assert s.count(a) == 1
    open(f, "w", newline="\n").write(s.replace(a, "Xreg vdd VCTRL VDD_VCO vss reg_REF reg_FB E03_VCO_REG_L\nXregcaps reg_REF reg_FB VDD_VCO vss E03_REG_CAPS\n"))
f = T + "/lvs_config.json"; s = open(f).read(); a = '\t\t"$UPRJ_ROOT/build/spice/macros/E03_RF_CHAIN_PA.spice",\n'
if "E03_REG_CAPS" not in s:
    assert s.count(a) == 1
    open(f, "w", newline="\n").write(s.replace(a, '\t\t"$UPRJ_ROOT/build/spice/macros/E03_REG_CAPS.spice",\n' + a))
print("netlists written:", len(open(M + "E03_REG_CAPS.spice").read().splitlines()), "lines of REG_CAPS")
