#!/usr/bin/env python3
"""Post-layout check of the tracking DAC (NOT sign-off): the data runs' codes (bits 01010011, bars/tx4_ff-40/codes.txt)
drive the EXTRACTED DAC partition of the tracking-DAC layout (layout/trk/out/pex_dac: glue_a's drivers, TRKDAC,
TRKSEN, DACR2, VTN and all top-level routing), VDD_VCO held at the corner's channel-37 value (tune_<c>.json), 3.3 V
ideal.  DAC_M(t) -> modulation index exactly as trackgfsk.index (fmdemod.py's method) with the RF response at DAC_M:
  FF/-40 9.854, SS/50 6.764 MHz/V (from their finished data runs); TT/27, TT/50 only the after-the-miss corrected
  values (8.508 / 8.294 and those / 1.026): ROUGH.
Limits, set before the runs: index 0.45 .. 0.55, df2/df1 >= 0.8, all 8 bits decoded.
    python3 trkpex.py CORNER          -> trkpex/<corner>/ (dac.sp, dac.raw, result.json)"""
import json
import os
import re
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
sys.path.insert(0, "/foss/designs/pll_compact/sim/signoff")
from rawread import read_raw  # noqa: E402
import trackgfsk as tg  # noqa: E402

S = "/foss/designs/pll_compact/sim"
NET = os.environ.get("TRK_NET", "/foss/designs/pll_compact/layout/trk/out/pex_dac/DAC_PART_rcpex_nd.spice")
SC = "/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice"
NL = chr(10)
c = sys.argv[1]
lib, temp = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt50": ("typical", 50), "ss50": ("ss", 50)}[c]
SLOPE = {"ff-40": [9.854], "ss50": [6.764], "tt27": [8.508, 8.508 / 1.026], "tt50": [8.294, 8.294 / 1.026]}[c]
vco = json.load(open(f"{S}/signoff/tune_{c}.json"))["VDD_VCO"]
code = np.loadtxt(f"{S}/bars/tx4_ff-40/codes.txt").astype(int)
TS, TC, TR, VDD = tg.TS, tg.TC, 0.2e-9, 3.3
T = TS + len(code) * TC
d = os.environ.get("TRKPEX_DIR", f"{S}/signoff/trkpex") + f"/{c}"   # TRKPEX_DIR: another layout (2026-12-04)
os.makedirs(d, exist_ok=True)
libs = NL.join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
               (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
flat = re.sub(r"\n\+", " ", open(NET).read())
ports = re.search(r"^\.subckt DAC_PART (.*)$", flat, re.M).group(1).split()
# the PDK cap_nmos_03v3 (tanh C(V)) crawls at ~7 ps steps with the buffer's 32 x 32 / 22 x 22 um capacitors (first try,
# stopped); moscap_series.py's cap_nmos_s is the same C(V) as a fixed capacitor in series with a voltage source
# (tested: 0.09 % from the PDK, no false charge), as in trackgfsk.py.  All MOS capacitors use it (VTN's CT included).
sys.path.insert(0, f"{S}/lock")
from moscap_series import NAME as CAPN, SUBCKT as CAPS  # noqa: E402
n_cap = flat.count(" cap_nmos_03v3 ")
NETS = f"{d}/dac_part_s.spice"
open(NETS, "w", newline=NL).write(f"* {NET} with cap_nmos_03v3 -> {CAPN} ({n_cap} capacitors)\n" + CAPS + NL +
                                  flat.replace(" cap_nmos_03v3 ", f" {CAPN} "))
conn = {"VSS": "0", "CLK_8M": "clk8", "RST_N": "rstn", "VDD_VCO": "vco", **{f"FINE_CODE[{i}]": f"fc{i}" for i in range(8)}}
assert "VDD_VCO" in ports, ports


def bit(v, b):
    return ((int(v) + 256) >> b) & 1


src = ["Vclk clk8 0 0", "Vrst rstn 0 0", f"Vvco vco 0 {vco:.6f}"]
for b in range(8):
    pts = [f"0 {VDD * bit(code[0], b):g}"]
    for k in range(1, len(code)):
        if bit(code[k - 1], b) != bit(code[k], b):
            t0 = TS + k * TC
            pts += [f"{t0:.5e} {VDD * bit(code[k - 1], b):g}", f"{t0 + TR:.5e} {VDD * bit(code[k], b):g}"]
    src.append(f"VFC{b} fc{b} 0 PWL({' '.join(pts)})")
open(f"{d}/dac.sp", "w", newline=NL).write(f"""tracking DAC, extracted, {c}, VDD_VCO {vco:.4f} V
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "{SC}"
.include "{NETS}"
.temp {temp}
.options klu method=gear reltol=0.0002 abstol=1e-12 vntol=1e-6 itl4=80 rshunt=1e12
Vmain VDD 0 {VDD}
Xdut {' '.join(conn.get(p, p) for p in ports)} DAC_PART
{NL.join(src)}
.control
set noaskquit
set num_threads=1
set filetype=binary
save v(dac_m) v(vtune) i(vvco) i(vmain)
tran 0.1n {T * 1e9:.1f}n 0 0.2n
write dac.raw v(dac_m) v(vtune) i(vvco) i(vmain)
quit
.endc
.end
""")
open(f"{d}/.spiceinit", "w", newline=NL).write("set ngbehavior=hsa" + NL)
if not os.path.exists(f"{d}/dac.raw") or os.environ.get("RERUN") == "1":
    subprocess.run("ngspice -b dac.sp > log_dac.txt 2>&1", shell=True, cwd=d)
w = read_raw(f"{d}/dac.raw")
t, m, vt = w["time"], w["v(dac_m)"], w["v(vtune)"]
assert t[-1] > 0.999 * T, ("stopped early", t[-1], T)
ts = TS + (np.arange(len(code)) + 0.9) * TC
step = -np.polyfit(code, np.interp(ts, t, m), 1)[0] * 1e6
res = {"corner": c, "VDD_VCO": vco, "DAC_M_uV_per_code": step, "VTUNE_before": float(np.interp(0.9 * TS, t, vt)),
       "DAC_M_before": float(np.interp(0.9 * TS, t, m)), "I_VDD_VCO_nA": [float(-x * 1e9) for x in (w["i(vvco)"].min(), w["i(vvco)"].max())],
       "I_3V3_uA": [float(-x * 1e6) for x in (w["i(vmain)"].max(), w["i(vmain)"].min())], "runs": []}
old = read_raw(f"{S}/bars/tx4_{c}/dac.raw") if os.path.exists(f"{S}/bars/tx4_{c}/dac.raw") else None
if old is not None:
    res["as_built_VTUNE_before"] = float(np.interp(0.9 * TS, old["time"], old["v(vtune)"]))
    res["as_built_DAC_M_uV_per_code"] = float(-np.polyfit(code, np.interp(ts, old["time"], old["v(dac_m)"]), 1)[0] * 1e6)
good = True
for s in SLOPE:
    h, d21, k, ok = tg.index(t, m, code, s)
    inside = 0.45 <= h <= 0.55 and d21 >= 0.8 and ok
    good = good and inside
    res["runs"].append({"MHz_per_V": s, "index": h, "df2_df1": d21, "kHz_per_code": k, "bits_ok": ok, "inside": inside})
    print(f"{c:6s} {s:.3f} MHz/V: index {h:.3f}, df2/df1 {d21:.2f}, {k:.3f} kHz per code, bits {'OK' if ok else 'WRONG'}  "
          f"{'inside' if inside else 'OUTSIDE'} the limits{'   ROUGH (TT response not accepted)' if c.startswith('tt') else ''}")
print(f"{c:6s} DAC_M {step:.1f} uV per code (as built {res.get('as_built_DAC_M_uV_per_code', float('nan')):.1f}); VTUNE before the packet "
      f"{res['VTUNE_before']:.4f} V (as built {res.get('as_built_VTUNE_before', float('nan')):.4f}); VDD_VCO current "
      f"{res['I_VDD_VCO_nA'][0]:.2f} .. {res['I_VDD_VCO_nA'][1]:.2f} nA; 3.3 V {res['I_3V3_uA'][0]:.0f} .. {res['I_3V3_uA'][1]:.0f} uA")
json.dump(res, open(f"{d}/result.json", "w"), indent=1, default=float)
