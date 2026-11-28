#!/usr/bin/env python3
"""VTUNE DAC (schematic): fine_code[7:0] (signed, 2 kHz/LSB) -> std-cell drivers -> R-2R ladder -> 2-stage attenuator
-> VTUNE bias node.  Steps through all 256 codes (1 us each) and reports VTUNE per code, LSB, INL/DNL, DC level and
a large-step settling time.

    python3 dac_tb.py TAG CORNER [VDD]

Network (env overrides, lengths in um of 1 um wide ppolyf_u_1k segments):
  drivers: b7 inv_1 + inv_4 (non-inverted), b6..b0 inv_4 (inverted) -> ladder value 127 - code (VTUNE falls when code rises,
           f_RF rises: the VCO frequency falls as VTUNE rises)
  ladder : unit R = LU (2R = two units), termination 2R to a dummy inv_4 output held low
  stage 1: ladder out -> RA -> M -> RM -> VSS
  stage 2: M -> RC -> VTUNE; VTUNE -> R1 -> VDD, VTUNE -> R2 -> VSS, CT (pF) VTUNE -> VSS
"""
import os
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

tag, corner = sys.argv[1], sys.argv[2]
vdd = float(sys.argv[3]) if len(sys.argv) > 3 else 3.3
CORN = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "ss125": ("ss", 125), "ff125": ("ff", 125),
        "ss-40": ("ss", -40), "tt125": ("typical", 125), "tt-40": ("typical", -40)}
lib, temp = CORN[corner]
E = os.environ.get
LU = float(E("LU", "20"))          # ladder unit segment length
LEG = E("LEG", "20,19")           # 2R leg (two segments, one ~1 um short: the inv_4 on-resistance ~1 kOhm)
RA = E("RA", "38")                 # stage-1 series (um, comma = series segments)
RM = E("RM", "2")
RC = E("RC", "22,22,22,22,22")
R1 = E("R1", "6.9")
R2 = E("R2", "4.0")
CT = float(E("CT", "2"))
TSTEP = 1e-6
os.makedirs(tag, exist_ok=True)
SC = "/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice"
lines = []
k = [0]


def res(a, b, segs):
    """series chain of ppolyf_u_1k segments, lengths from a comma list"""
    ls = [float(x) for x in str(segs).split(",")]
    nodes = [a] + [f"r{k[0]}_{i}" for i in range(1, len(ls))] + [b]
    for i, L in enumerate(ls):
        lines.append(f"XR{k[0]}_{i} {nodes[i]} {nodes[i + 1]} VSS ppolyf_u_1k r_width=1u r_length={L:g}u")
    k[0] += 1


# drivers
lines.append("XD7A C7 C7B VDD VDD VSS VSS gf180mcu_fd_sc_mcu7t5v0__inv_1")
lines.append("XD7 C7B D7 VDD VDD VSS VSS gf180mcu_fd_sc_mcu7t5v0__inv_4")
for i in range(7):
    lines.append(f"XD{i} C{i} D{i} VDD VDD VSS VSS gf180mcu_fd_sc_mcu7t5v0__inv_4")
lines.append("XDT VDD DT VDD VDD VSS VSS gf180mcu_fd_sc_mcu7t5v0__inv_4")      # dummy: output low (termination)
# ladder: node N_i; 2R from D_i to N_i; R from N_i to N_{i+1}; 2R from DT to N_0
for i in range(8):
    res(f"D{i}", f"N{i}", LEG)
    if i < 7:
        res(f"N{i}", f"N{i + 1}", f"{LU}")
res("DT", "N0", LEG)
res("N7", "M", RA)
for _r in RM.split("|"):          # "|" = parallel copies
    res("M", "VSS", _r)
res("M", "VTUNE", RC)
res("VDD", "VTUNE", R1)
res("VTUNE", "VSS", R2)
lines.append(f"CT VTUNE VSS {CT}p")
lines.append("CVL VTUNE VSS 0.2p")
# DC: code from a sweep source VCODE (-128..127): bit b = ((code + 256) >> b) & 1, offset by 0.5 to avoid edges
for b in range(8):
    lines.append(f"BC{b} C{b} 0 V = {vdd} * (floor((v(code) + 256.25) / {2 ** b}) - 2 * floor((v(code) + 256.25) / {2 ** (b + 1)}))")
lines.append("VCODE CODE 0 DC 0 PWL(0 0 1u 0 1.001u 125)")
libs = "\n".join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in (lib, "res_" + lib))
deck = f"""VTUNE DAC {tag} {corner} VDD {vdd}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "{SC}"
.temp {temp}
.options method=gear reltol=1e-5 abstol=1e-13 vntol=1e-8
VDD VDD 0 {vdd}
VSS VSS 0 0
{chr(10).join(lines)}
.control
set noaskquit
set filetype=binary
save v(vtune) v(m) v(n7) i(vdd)
dc VCODE -128 127 1
write dc.raw v(vtune) v(m) i(vdd)
save v(vtune)
tran 1n 4u 0 4n
write wave.raw v(vtune)
quit
.endc
.end
"""
open(f"{tag}/t.sp", "w", newline="\n").write(deck)
open(f"{tag}/.spiceinit", "w", newline="\n").write("set ngbehavior=hsa\n")
subprocess.run("ngspice -b t.sp > log.txt 2>&1", shell=True, cwd=tag)
d = read_raw(f"{tag}/dc.raw")
ramp = d["v(vtune)"]
cc = np.arange(-128, 128)
assert len(ramp) == 256, len(ramp)
p = np.polyfit(cc, ramp, 1)
lsb = p[0]
inl = (ramp - np.polyval(p, cc)) / abs(lsb)
dnl = np.diff(ramp) / lsb - 1
w = read_raw(f"{tag}/wave.raw")
t, vt = w["time"], w["v(vtune)"]
fin = vt[-1]
late = np.nonzero((np.abs(vt - fin) > abs(lsb)) & (t > 1e-6))[0]
tset = (t[late[-1]] - 1.001e-6) * 1e9 if len(late) else 0.0
i0 = np.argmin(np.abs(cc))
print(f"{tag}: {corner} VDD {vdd}: VTUNE(code 0) {ramp[i0]:.4f} V  LSB {lsb * 1e6:.2f} uV  full scale {(ramp[-1] - ramp[0]) * 1e3:.3f} mV"
      f"  INL {np.abs(inl).max():.2f}  DNL {np.abs(dnl).max():.2f} LSB  settle(0->125, 1 LSB) {tset:.0f} ns"
      f"  M(code 0) {d['v(m)'][i0] * 1e3:.2f} mV  I_VDD {-d['i(vdd)'][i0] * 1e3:.3f} mA")
np.savetxt(f"{tag}/codes.txt", np.column_stack([cc, ramp]), fmt="%d %.7f")
