#!/usr/bin/env python3
"""Design study (NOT sign-off, schematic level): R-2R VTUNE DAC whose ladder drivers run from a supply VREF that follows
VDD_VCO, instead of 3.3 V.
    python3 trackdac.py ideal     VREF = VDD_VCO of channel 37 (ideal), several RM strips (attenuator stage 1)
Compared with the DAC as built (std-cell inv_4 drivers at 3.3 V), also at schematic level, so what the layout adds
cancels to first order.  Modulation index estimate: the finished data run's index x (new / old uV per code at DAC_M);
only FF/-40 and SS/50 have one.
Drivers: first inverter at 3.3 V (0.5 / 1.5 um), second at VREF (NMOS 4 um, PMOS 2 x 8 um), all 3.3 V devices, L 0.28."""
import json
import os
import re
import subprocess
import sys
import numpy as np

S = "/foss/designs/pll_compact/sim"
M = f"{S}/signoff/modgain"
D = f"{S}/signoff/trackdac"
PDK = "/foss/pdks/gf180mcuD/libs.tech/ngspice"
SC = "/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice"
CORNERS = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt50": ("typical", 50), "ss50": ("ss", 50)}
INDEX = {"ff-40": 0.597, "ss50": 0.366}
VDDVCO = {c: json.load(open(f"{S}/signoff/tune_{c}.json"))["VDD_VCO"] for c in CORNERS}


def libs(c):
    lib = CORNERS[c][0]
    return (f'.include "{PDK}/design.ngspice"\n' + "".join(
        f'.lib "{PDK}/sm141064.ngspice" {x}\n' for x in
        (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim")) +
        f'.include "{SC}"\n.temp {CORNERS[c][1]}\n')


DRV = """.subckt DRVT IN OUT VDD VREF VSS
XN1 A IN VSS VSS nfet_03v3 w=0.5u l=0.28u
XP1 A IN VDD VDD pfet_03v3 w=1.5u l=0.28u
XN2 OUT A VSS VSS nfet_03v3 w=4u l=0.28u
XP2 OUT A VREF VREF pfet_03v3 w=8u l=0.28u
XP3 OUT A VREF VREF pfet_03v3 w=8u l=0.28u
.ends DRVT
"""


def dacr(strips=None):
    """DACR with RM as given: a list of strip lengths in um, all in parallel (None: as built, 2 + 2)"""
    s = open(f"{M}/E03_DACR.spice").read()
    if strips is None:
        return s + "\n"
    s, n = re.subn(r"(?m)^XRDB_1[34] .*\n", "", s)
    assert n == 2
    rm = "".join(f"XRM{i} VSS M VSS ppolyf_u_1k r_width=1u r_length={L:g}u\n" for i, L in enumerate(strips))
    return s.replace(".ends E03_DACR", rm + ".ends E03_DACR") + "\n"


def run(name, deck, timeout=300):
    open(f"{D}/.spiceinit", "w").write("set ngbehavior=hsa\n")
    open(f"{D}/{name}.sp", "w", newline="\n").write(deck)
    if os.path.exists(f"{D}/{name}.txt"):
        os.remove(f"{D}/{name}.txt")
    r = subprocess.run(["ngspice", "-b", f"{name}.sp"], cwd=D, capture_output=True, text=True, timeout=timeout)
    open(f"{D}/{name}.log", "w").write(r.stdout + r.stderr)
    assert os.path.exists(f"{D}/{name}.txt"), (name, (r.stdout + r.stderr)[-900:])
    return np.loadtxt(f"{D}/{name}.txt", ndmin=2)


def dacdeck(c, cells, new, vref, extra=""):
    """256-point sweep of the ladder number n = 127 - code; the bits come from B sources"""
    d = f"{libs(c)}{cells}{DRV}Vvdd vdd 0 3.3\nVN n 0 0\n{extra}"
    if not new:
        d += "".join(f"BB{b} c{b} 0 V = 3.3 - 3.3*(floor((v(n)+0.25)/{2 ** b}) - 2*floor((v(n)+0.25)/{2 ** (b + 1)}))\n"
                     f"XI{b} c{b} d{b} vdd vdd 0 0 gf180mcu_fd_sc_mcu7t5v0__inv_4\n" for b in range(8))
        d += "Vone one 0 3.3\nXIT one dt vdd vdd 0 0 gf180mcu_fd_sc_mcu7t5v0__inv_4\n"
    else:
        d += "".join(f"BB{b} c{b} 0 V = 3.3*(floor((v(n)+0.25)/{2 ** b}) - 2*floor((v(n)+0.25)/{2 ** (b + 1)}))\n"
                     f"XI{b} c{b} d{b} vdd vref 0 DRVT\n" for b in range(8))
        d += "Vzero zero 0 0\nXIT zero dt vdd vref 0 DRVT\n"
        if vref is not None:
            d += f"Vref vref 0 {vref:.6f}\n"
    return d + "XD dt d0 d1 d2 d3 d4 d5 d6 d7 m 0 E03_DACR\nXV m vdd 0 vt E03_VTN\n"


def stats(x):
    """slope (uV per code at DAC_M and VTUNE over codes +-125), INL and DNL in LSB at DAC_M"""
    n, m, v = x[:, 0], x[:, 1], x[:, 3]
    k = (n >= 2) & (n <= 252)
    a, b = np.polyfit(n[k], m[k], 1)
    av = np.polyfit(n[k], v[k], 1)[0]
    inl = np.abs(m[k] - a * n[k] - b).max() / a
    dnl = np.abs(np.diff(m[k]) / a - 1).max()
    return a * 1e6, av * 1e6, inl, dnl, int((np.diff(m) < 0).sum())


CTRL = ".control\nset noaskquit\nset num_threads=1\ndc VN 0 255 1\nwrdata {t}.txt v(m) v(vt) {more}\nquit\n.endc\n.end\n"
vtn = open(f"{M}/E03_VTN.spice").read() + "\n"


def ideal():
    old = {}
    for c in CORNERS:
        x = run(f"old_{c}", f"as built {c}\n" + dacdeck(c, dacr() + vtn, False, None) + CTRL.format(t=f"old_{c}", more=""))
        old[c] = stats(x)
        a, av, inl, dnl, nm = old[c]
        print(f"as built   {c:6s} {a:6.1f} uV per code at DAC_M, {av:6.3f} at VTUNE, INL {inl:.2f} / DNL {dnl:.2f} LSB, {nm} steps the wrong way", flush=True)
    print("extracted DAC in the data runs: FF/-40 253.8, SS/50 230.2 uV per code at DAC_M")
    res = {"old": old}
    for strips in ([3.2, 3.2], [3.4, 3.4], [1.55], [5.0, 5.0, 5.0], [20.0] * 12):
        key, line = "+".join(f"{q:g}" for q in strips) if len(strips) < 5 else f"{len(strips)} x {strips[0]:g}", []
        res[key] = {}
        for c in CORNERS:
            x = run("new", f"tracking {c}\n" + dacdeck(c, dacr(strips) + vtn, True, VDDVCO[c]) + CTRL.format(t="new", more="i(vref)"))
            s = stats(x)
            res[key][c] = s
            h = f" index {INDEX[c] * s[0] / old[c][0]:.3f}" if c in INDEX else ""
            line.append(f"{c} x{s[0] / old[c][0]:.3f}{h} (INL {s[2]:.2f} DNL {s[3]:.2f}, {s[4]} wrong, load {-x[:, 5].max() * 1e6:.0f}..{-x[:, 5].min() * 1e6:.0f} uA)")
        print(f"RM {key} um: " + "; ".join(line), flush=True)
    json.dump(res, open(f"{D}/ideal.json", "w"), indent=1)


if __name__ == "__main__":
    os.makedirs(D, exist_ok=True)
    {"ideal": ideal}[sys.argv[1]]()
