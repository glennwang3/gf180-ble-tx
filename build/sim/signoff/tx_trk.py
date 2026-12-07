#!/usr/bin/env python3
"""Data transmission on the TRACKING-DAC layout (main 23bd0ec; layout/trk/out), transistor level, as tx_so.py does it
for 791335c:
  1. DAC: the modulator's register codes (sim/tx/model/ble_adv.py: Gaussian BT 0.5, 8 codes per 1 us symbol, +-125 codes)
     drive the extracted DAC partition (layout/trk/out/pex_dac: glue_a, E03_TRKDAC, E03_TRKSEN, E03_DACR2, E03_VTN and
     all top-level routing) with VDD_VCO held at the corner's channel-37 value (tune_<c>.json; the buffer's 400 kHz
     input filter makes it follow only slow VDD_VCO changes).  MOS capacitors as moscap_series.py's cap_nmos_s (the
     PDK model stalls on this partition, trkpex.py).  Records DAC_M.
  2. RF: the bars.py deck on the new RF partition (layout/trk/out/pex_rf, at the pins, with E03_TRKSEN on VDD_VCO and
     the 100 pF capacitor), 1.2 nH bond wires on vdd and vss, board capacitors, VCTRL at the corner's channel-37 value
     of 791335c, DAC_M from step 1
then fmdemod.py.  Limits (so_report.py's tx check): index 0.45 .. 0.55, df2/df1 >= 0.8, all bits decoded.
    python3 tx_trk.py TAG CORNER VCTRL IPRE_mA [BITS]      env TMAX (largest RF time step, 4p), CASE (bond), BOARD (1),
                                                            DACONLY=1 (step 1 only), TS_US (us before the first code slot, 0.15)
    other layouts (2026-12-05): TRK_OUT (extraction directory, default layout/trk/out = 23bd0ec; layout/trk/out_res4 = EV2 res4,
    main ad94b28), VDDVCO (VDD_VCO of the DAC step in V, default tune_<c>.json), LAYOUT (name written to meta.json).
    DAC_M points handed to the RF run are at least 5 ps apart (since 2026-12-05): the 6-digit times gave points 0.4 ps apart at
    each code ramp and txtrk_ff-40 aborted on one ("timestep too small" at 275.202 ns); earlier runs had no minimum.
"""
import json
import os
import re
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
sys.path.insert(0, "/foss/designs/pll_compact/sim/tx/model")
sys.path.insert(0, "/foss/designs/pll_compact/sim/lock")
from rawread import read_raw  # noqa: E402
from ble_adv import gaussian_taps, fine_codes  # noqa: E402
from moscap_series import NAME as CAPN, SUBCKT as CAPS  # noqa: E402

S = "/foss/designs/pll_compact/sim"
TRK = os.environ.get("TRK_OUT", "/foss/designs/pll_compact/layout/trk/out")
tag, corner, vctrl, ipre = sys.argv[1:5]
bits = [int(c) for c in (sys.argv[5] if len(sys.argv) > 5 else "01010011")]
NET = f"{TRK}/pex_dac/DAC_PART_rcpex_nd.spice"
RFDIR = f"{TRK}/pex_rf"
SC = "/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice"
lib, temp = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt50": ("typical", 50), "ss50": ("ss", 50)}[corner]
SPS, DEV, STEP, TC, TR, VDD = 8, 250e3, 2e3, 125e-9, 0.2e-9, 3.3
TS, lead, tail, tfrom = 0.15e-6, 3, 1, 0.2e-6
TS = float(os.environ.get("TS_US", "0.15")) * 1e-6     # settling before the first code slot (TT/27 rerun 2026-12-03: 1.0 us)
tfrom = max(tfrom, TS)
NL = chr(10)
vco = float(os.environ["VDDVCO"]) if os.environ.get("VDDVCO") else json.load(open(f"{S}/signoff/tune_{corner}.json"))["VDD_VCO"]
nrz = np.concatenate([np.zeros(lead), np.repeat(2 * np.array(bits) - 1, SPS), np.zeros(tail)])
code = fine_codes(DEV * np.convolve(nrz, gaussian_taps(SPS), mode="same"), STEP).astype(int)
T = TS + len(code) * TC
d = f"{S}/bars/{tag}"
os.makedirs(d, exist_ok=True)
np.savetxt(f"{d}/codes.txt", code, fmt="%d")
json.dump({"TS": TS, "lead": lead, "tail": tail, "tfrom": tfrom, "bits": "".join(map(str, bits)), "corner": corner,
           "VCTRL": float(vctrl), "layout": os.environ.get("LAYOUT", "tracking DAC (main 23bd0ec)"), "VDD_VCO_dac_step": vco}, open(f"{d}/meta.json", "w"))
libs = NL.join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
               (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
flat = re.sub(r"\n\+", " ", open(NET).read())
ports = re.search(r"^\.subckt DAC_PART (.*)$", flat, re.M).group(1).split()
assert "VDD_VCO" in ports, ports
open(f"{d}/dac_part_s.spice", "w", newline=NL).write(
    f"* {NET} with cap_nmos_03v3 -> {CAPN}\n" + CAPS + NL + flat.replace(" cap_nmos_03v3 ", f" {CAPN} "))
conn = {"VSS": "0", "CLK_8M": "clk8", "RST_N": "rstn", "VDD_VCO": "vco", **{f"FINE_CODE[{i}]": f"fc{i}" for i in range(8)}}


def bit(c, b):
    return ((int(c) + 256) >> b) & 1


src = ["Vclk clk8 0 0", "Vrst rstn 0 0", f"Vvco vco 0 {vco:.6f}"]
for b in range(8):
    pts = [f"0 {VDD * bit(code[0], b):g}"]
    for k in range(1, len(code)):
        if bit(code[k - 1], b) != bit(code[k], b):
            t0 = TS + k * TC
            pts += [f"{t0:.5e} {VDD * bit(code[k - 1], b):g}", f"{t0 + TR:.5e} {VDD * bit(code[k], b):g}"]
    src.append(f"VFC{b} fc{b} 0 PWL({' '.join(pts)})")
open(f"{d}/dac.sp", "w", newline=NL).write(f"""DAC_PART step {tag} (tracking DAC): {corner}, bits {''.join(map(str, bits))}, VDD_VCO {vco:.4f} V
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "{SC}"
.include "{d}/dac_part_s.spice"
.temp {temp}
.options klu method=gear reltol=0.0002 abstol=1e-12 vntol=1e-6 itl4=80 rshunt=1e12
Vmain VDD 0 {VDD}
Xdut {' '.join(conn.get(p, p) for p in ports)} DAC_PART
{NL.join(src)}
.control
set noaskquit
set num_threads=1
set filetype=binary
save v(dac_m) v(vtune)
tran 0.1n {T * 1e9:.1f}n 0 0.2n
write dac.raw v(dac_m) v(vtune)
quit
.endc
.end
""")
open(f"{d}/.spiceinit", "w", newline=NL).write("set ngbehavior=hsa" + NL)
if not os.path.exists(f"{d}/dac.raw"):
    subprocess.run("ngspice -b dac.sp > log_dac.txt 2>&1", shell=True, cwd=d)
wd = read_raw(f"{d}/dac.raw")
td, vm = wd["time"], wd["v(dac_m)"]
assert td[-1] > T * 0.999, ("the DAC step stopped early", td[-1])
keep, last = [0], 0                                    # a point whenever DAC_M moved 5 uV or 20 ns passed, >= 5 ps apart
for i in range(1, len(td)):
    if (abs(vm[i] - vm[last]) > 5e-6 or td[i] - td[last] > 20e-9) and td[i] - td[last] >= 5e-12:
        keep.append(i)
        last = i
open(f"{d}/dac_m.txt", "w").write(NL.join(f"{td[i]:.9e} {vm[i]:.7f}" for i in keep))
print(f"{tag}: DAC step done, {len(keep)} DAC_M points, DAC_M {vm.min() * 1e3:.3f} .. {vm.max() * 1e3:.3f} mV, "
      f"VTUNE {wd['v(vtune)'][td > TS].min():.4f} .. {wd['v(vtune)'][td > TS].max():.4f} V; RF run of {T * 1e6:.2f} us", flush=True)
if os.environ.get("DACONLY") == "1":
    sys.exit(0)
env = dict(os.environ, DACPWL=f"{d}/dac_m.txt", IPRE=ipre, TFIRST=os.environ.get("TFIRST", f"{T * 1e6:.4f}"),
           NET_PADS=RFDIR, BOARD=os.environ.get("BOARD", "1"))
r = subprocess.run(["python3", "bars.py", tag, os.environ.get("CASE", "bond"), corner, "0", vctrl], cwd=f"{S}/bars", env=env,
                   capture_output=True, text=True)
print(r.stdout[-2200:], r.stderr[-1500:], flush=True)
print(subprocess.run(["python3", f"{S}/signoff/fmdemod.py", d, "".join(map(str, bits))], capture_output=True, text=True).stdout)
