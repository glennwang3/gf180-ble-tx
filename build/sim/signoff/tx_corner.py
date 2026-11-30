#!/usr/bin/env python3
"""Data transmission at a corner, post-layout, transistor level.

The BLE modulator's register outputs FINE_CODE[7:0] (signed; golden model sim/tx/model/ble_adv.py: Gaussian BT 0.5,
8 codes per 1 us symbol, +-125 codes = +-250 kHz design) for a bit pattern, then two steps at the corner's models:
  1. DAC: TX_PART (layout/lm5/pex_tx5: RF partition + glue_a's DAC drivers + the R-2R ladder DACR, RC-extracted,
     LibreLane antenna diodes removed) with VCTRL 0 (VCO off, so the solver can take large steps): records the DAC
     output node DAC_M as the extracted drivers / ladder / VTN load produce it
  2. RF: RF_PART (layout/lm5/pex_rf5s: VCO + doubler, prescaler, buffer chain + PA, regulator, bias, VTN, routing) with
     VCTRL held at the corner's channel-37 value (the loop bandwidth, a few kHz, is far below the 1 Mb/s data) and
     DAC_M driven by the recorded waveform; the PA drives the board network of rframp.py
The RF output is demodulated by cycle counting per 125 ns code slot: deviation, symbol-centre values, decoded bits,
modulation index, P_out.
    python3 tx_corner.py TAG CORNER VCTRL [BITS]
"""
import os
import re
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
sys.path.insert(0, "/foss/designs/pll_compact/sim/tx/model")
from rawread import read_raw  # noqa: E402
from ble_adv import gaussian_taps, fine_codes  # noqa: E402

tag, corner, vctrl = sys.argv[1], sys.argv[2], sys.argv[3]
bits = [int(c) for c in (sys.argv[4] if len(sys.argv) > 4 else "01010011")]
L5 = "/foss/designs/pll_compact/layout/lm5"
DACNET = os.environ.get("DACNET", f"{L5}/pex_dac5/DAC_PART_rcpex_nd.spice")   # glue_a + DACR + VTN + their routing
RFNET = os.environ.get("RFNET", f"{L5}/pex_rf5s/RF_PART_rcpex.spice")
CORN = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt125": ("typical", 125), "ss85": ("ss", 85), "ss50": ("ss", 50), "tt50": ("typical", 50)}
lib, temp = CORN[corner]
VDD = 3.3
SPS, DEV, STEP, TC, TR = 8, 250e3, 2e3, 125e-9, 0.2e-9
TS = 0.4e-6                                     # start-up: VCO / regulator settle with code 0
lead, tail = 6, 2                               # code slots of 0 before / after the bits
nrz = np.concatenate([np.zeros(lead), np.repeat(2 * np.array(bits) - 1, SPS), np.zeros(tail)])
code = fine_codes(DEV * np.convolve(nrz, gaussian_taps(SPS), mode="same"), STEP).astype(int)
T = TS + len(code) * TC
NL = chr(10)
libs = NL.join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
               (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
SC = "/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice"
BOARD = """Cdigital PRESCALED 0 6f
Vmode MC 0 3.3
XCPD CP_IBIAS CP_IBIAS 0 0 nfet_03v3 w=1.12u l=1u
CPAD drain 0 1.5p
LBW drain bw 1.2n
RBW bw board 0.2
LT board vpa_l 1.70n
RLT vpa_l vpa 0.3
VPA vpa 0 1.5
CT board 0 0.10p
CDC board out 20p
RLOAD out 0 100
.ic V(O1P)=1.65181346 V(O1N)=1.07347852 V(O2P)=2.96487776 V(O2N)=0.78705923
.ic V(O3P)=0.171662657 V(O3N)=3.0913842 V(O4P)=2.85100618 V(O4N)=0.0936726558"""


def ports(net, cell):
    return re.search(rf"^\.subckt {cell} (.*?)\n(?!\+)", re.sub(r"\n\+", " ", open(net).read()), re.M | re.S).group(1).split()


CONN = {"VSS": "0", "D1": "d1", "PA_DRAIN": "drain", "CLK_8M": "clk8", "RST_N": "rstn",
        **{f"FINE_CODE[{i}]": f"fc{i}" for i in range(8)}}


def bit(c, b):
    return ((int(c) + 256) >> b) & 1


src = []
for b in range(8):
    pts = [f"0 {VDD * bit(code[0], b):g}"]
    for k in range(1, len(code)):
        if bit(code[k - 1], b) != bit(code[k], b):
            t0 = TS + k * TC
            pts += [f"{t0:.5e} {VDD * bit(code[k - 1], b):g}", f"{t0 + TR:.5e} {VDD * bit(code[k], b):g}"]
    src.append(f"VFC{b} fc{b} 0 PWL({' '.join(pts)})")


def deck(title, net, cell, body, ctrl, board=True):
    return f"""{title}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "{SC}"
.include "{net}"
.temp {temp}
.options method=gear reltol=0.0002 abstol=1e-12 vntol=1e-6 itl4=80 rshunt=1e12
Vmain VDD 0 {VDD}
Xdut {' '.join(CONN.get(p, p) for p in ports(net, cell))} {cell}
{body}
{BOARD if board else ""}
.control
set noaskquit
set num_threads=1
set filetype=binary
{ctrl}
quit
.endc
.end
"""


os.makedirs(tag, exist_ok=True)
open(f"{tag}/.spiceinit", "w", newline=NL).write("set ngbehavior=hsa\n")
np.savetxt(f"{tag}/codes.txt", code, fmt="%d")
# step 1: the DAC partition (glue_a's drivers + DACR + VTN + their routing, extracted)
d1 = deck(f"DAC_PART step {tag}: {corner}, bits {''.join(map(str, bits))}", DACNET, "DAC_PART",
          NL.join(["Vclk clk8 0 0", "Vrst rstn 0 0"] + src),
          NL.join(["save v(dac_m) v(vtune)", f"tran 0.1n {T * 1e9:.1f}n 0 0.2n", "write dac.raw v(dac_m) v(vtune)"]),
          board=False)
open(f"{tag}/dac.sp", "w", newline=NL).write(d1)
if os.environ.get("NORUN") == "1":
    sys.exit(0)
if not (os.environ.get("REUSE") == "1" and os.path.exists(f"{tag}/dac.raw")):
    subprocess.run("ngspice -b dac.sp > log_dac.txt 2>&1", shell=True, cwd=tag)
wd = read_raw(f"{tag}/dac.raw")
td, vm = wd["time"], wd["v(dac_m)"]
keep, last = [0], 0                                 # PWL of DAC_M: a point whenever it moved 5 uV or 20 ns passed
for i in range(1, len(td)):
    if abs(vm[i] - vm[last]) > 5e-6 or td[i] - td[last] > 20e-9:
        keep.append(i)
        last = i
pw = " ".join(f"{td[i]:.6e} {vm[i]:.7f}" for i in keep)
vt_slot = np.interp(TS + (np.arange(len(code)) + 0.9) * TC, td, wd["v(vtune)"])   # VTUNE near each slot's end
# step 2: RF with DAC_M from step 1
sv = "v(out) v(drain) v(vdd_vco) v(vtune) v(dac_m) i(vpa) i(vmain)"
d2 = deck(f"RF_PART data transmission {tag}: {corner}, VCTRL {vctrl}, bits {''.join(map(str, bits))}", RFNET, "RF_PART",
          NL.join([f"Vct VCTRL 0 {vctrl}", f"VDM DAC_M 0 PWL({pw})"]),
          NL.join([f"save {sv}", f"tran 4p {T * 1e9:.1f}n 0 4p", f"write wave.raw {sv}"]))
open(f"{tag}/t.sp", "w", newline=NL).write(d2)
if not (os.environ.get("REUSE") == "1" and os.path.exists(f"{tag}/wave.raw")):
    subprocess.run("ngspice -b t.sp > log.txt 2>&1", shell=True, cwd=tag)
# analysis: FM demodulation (fmdemod.py: band-pass analytic signal, phase per slot, carrier + drift fitted with the
# deviation per code from 1.0 us, the VCO start-up excluded).  The zero-crossing analysis below is kept for reference
# only: harmonic / glitched crossings and the start-up slots made it unreliable (2026-11-30).
_fm = subprocess.run(["python3", "/foss/designs/pll_compact/sim/signoff/fmdemod.py", tag, "".join(map(str, bits))],
                     capture_output=True, text=True).stdout
print(_fm)
open(f"{tag}/fm_summary.txt", "w").write(_fm)
if os.environ.get("OLD_ANALYSIS") != "1":
    sys.exit(0)
w = read_raw(f"{tag}/wave.raw")
t = w["time"]
tg = np.arange(0, t[-1], 2e-12)
vo = np.interp(tg, t, w["v(out)"])
vo = vo - np.convolve(vo, np.ones(500) / 500, mode="same")          # remove the slow baseline (1 ns window)
b_ = vo > 0
k = np.nonzero(b_[1:] & ~b_[:-1])[0]
zc = tg[k] + (0 - vo[k]) / (vo[k + 1] - vo[k]) * (tg[k + 1] - tg[k])


def fwin(a, b):
    z = zc[(zc >= a) & (zc < b)]
    return (len(z) - 1) / (z[-1] - z[0]) if len(z) > 3 else np.nan


slots = TS + np.arange(len(code)) * TC
fs = np.array([fwin(a + 5e-9, a + TC - 5e-9) for a in slots])     # per code slot, 5 ns guard at the edges
# carrier: fit f = f0 + kc * code + drift * (t - tm) over all slots but the first (the Gaussian tail of the first bit
# reaches into the short lead, so there are few code-0 slots); df = f - f0 - drift * (t - tm)
okf = np.isfinite(fs) & (np.arange(len(code)) > 0)
tm = slots[okf].mean()
A = np.column_stack([np.ones(okf.sum()), code[okf], slots[okf] - tm])
f0, kc, drift = np.linalg.lstsq(A, fs[okf], rcond=None)[0]
ftail = f0 + drift * (slots[-1] - tm)
df = fs - f0 - drift * (slots - tm)
vt0 = np.polyfit(code, vt_slot, 1)[1]
bc = lead + SPS * np.arange(len(bits)) + SPS // 2                   # slot index at each symbol centre
sym = 0.5 * (df[bc - 1] + df[bc])                                   # the two slots around the centre
dec = "".join("1" if x > 0 else "0" for x in sym)
pout = np.mean(w["v(out)"][t > TS + lead * TC] ** 2) / 100
exp_ = STEP * code                                                  # design deviation of each slot
sel = slice(lead, len(code) - tail)
scale = np.polyfit(exp_[sel], df[sel], 1)[0]
kvt = np.polyfit(vt_slot[sel], df[sel], 1)[0]                       # Hz per V of VTUNE
alt = np.abs(sym[:4]).mean()                                        # 0101 part
run = np.abs(sym[[5, 7]]).mean() if len(bits) >= 8 else np.nan     # 2nd bit of the 00 / 11 runs
ok = dec == "".join(map(str, bits))
s = (f"{tag}: {corner}, VCTRL {vctrl} V: carrier {f0 / 1e9:.5f} GHz at code 0 (drift {drift * 1e-6 / 1e3:+.1f} kHz/us, "
     f"removed), P_out {10 * np.log10(pout / 1e-3):+.2f} dBm, "
     f"I_3V3 {-w['i(vmain)'][t > TS].mean() * 1e3:.2f} mA\n"
     f"  VTUNE {vt0:.4f} V at code 0, {(vt_slot.max() - vt_slot.min()) * 1e3:.3f} mV p-p; VTUNE gain {kvt / 1e6:.0f} MHz/V; "
     f"deviation per code {scale * STEP / 1e3:.3f} kHz (design 2.000, {(scale - 1) * 100:+.1f} %)\n"
     f"  symbol-centre deviation (kHz): {' '.join(f'{x / 1e3:+.0f}' for x in sym)}\n"
     f"  0101: |df| {alt / 1e3:.0f} kHz;  2nd bit of the 00 / 11 runs: |df| {run / 1e3:.0f} kHz -> modulation index "
     f"~{2 * run / 1e6:.3f} (BLE 0.45-0.55), df2/df1 ~{alt / run:.2f} (BLE >= 0.8)\n"
     f"  bits decoded: {dec} (sent {''.join(map(str, bits))}) -> {'OK' if ok else 'ERROR'}")
print(s)
open(f"{tag}/summary.txt", "w").write(s + NL)
np.savetxt(f"{tag}/df.txt", np.column_stack([slots * 1e6, code, vt_slot, df / 1e3]), fmt="%.4f %d %.6f %.2f")
