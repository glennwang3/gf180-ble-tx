#!/usr/bin/env python3
"""Static tuning curve of the RF partition (layout/lm5/pex_rf5s, transistor level, post-layout) at a corner: VCTRL held
in steps (TSTEP each, 10 ns transitions; the first step also covers the VCO start-up), DAC_M at the code-0 level
through 1 kOhm (as rframp.py).  Per step, over its last 0.3 us: VDD_VCO, VTUNE, TAIL_BIAS, f_RF (FM demodulation of
v(out): band-pass analytic signal, phase slope), P_out, prescaler ratio.  Unlike the 1.4 V/us sweeps of rframp.py the
regulator has settled, so VCTRL -> VDD_VCO -> f is the static relation the PLL locks on.
    python3 stair.py TAG CORNER DACM V1 V2 ... [env TSTEP_US=0.5, TFIRST_US=0.9]
"""
import os
import re
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

tag, corner, dacm = sys.argv[1], sys.argv[2], sys.argv[3]
vs = [float(v) for v in sys.argv[4:]]
NET = os.environ.get("RFNET", "/foss/designs/pll_compact/layout/lm5/pex_rf5s/RF_PART_rcpex.spice")
CORN = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt125": ("typical", 125), "ss85": ("ss", 85), "ss50": ("ss", 50), "tt50": ("typical", 50)}
lib, temp = CORN[corner]
TSTEP = float(os.environ.get("TSTEP_US", "0.5")) * 1e-6
TFIRST = float(os.environ.get("TFIRST_US", "0.9")) * 1e-6
ends = TFIRST + TSTEP * np.arange(len(vs))                    # end time of each step
pts = [f"0 {vs[0]}"]
for i in range(1, len(vs)):
    pts += [f"{ends[i - 1]:.4e} {vs[i - 1]}", f"{ends[i - 1] + 10e-9:.4e} {vs[i]}"]
T = ends[-1]
ports = re.search(r"^\.subckt RF_PART (.*?)\n(?!\+)", re.sub(r"\n\+", " ", open(NET).read()), re.M | re.S).group(1).split()
conn = {"VSS": "0", "XP": "xp", "XN": "xn", "D1": "d1", "PA_DRAIN": "drain"}
NL = chr(10)
libs = NL.join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
               (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
sv = "v(out) v(drain) v(vdd_vco) v(tail_bias) v(core_clk) v(prescaled) v(vctrl) v(vtune) i(vpa) i(vmain)"
deck = f"""RF_PART static VCTRL staircase {tag}: {corner}, VCTRL {' '.join(map(str, vs))}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "{NET}"
.temp {temp}
.options method=gear reltol=0.0002 abstol=1e-12 vntol=1e-6 itl4=80 rshunt=1e12
Vmain VDD 0 3.3
Xdut {' '.join(conn.get(p, p) for p in ports)} RF_PART
Vct VCTRL 0 PWL({' '.join(pts)})
Vdacm DACMS 0 {dacm}
Rdacm DACMS DAC_M 1k
Cdigital PRESCALED 0 6f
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
.ic V(O3P)=0.171662657 V(O3N)=3.0913842 V(O4P)=2.85100618 V(O4N)=0.0936726558
.control
set noaskquit
set num_threads=1
set filetype=binary
save {sv}
tran 4p {T * 1e9:.1f}n 0 4p
write wave.raw {sv}
quit
.endc
.end
"""
os.makedirs(tag, exist_ok=True)
open(f"{tag}/t.sp", "w", newline=NL).write(deck)
open(f"{tag}/.spiceinit", "w", newline=NL).write("set ngbehavior=hsa\n")
if not (os.environ.get("REUSE") == "1" and os.path.exists(f"{tag}/wave.raw")):
    subprocess.run("ngspice -b t.sp > log.txt 2>&1", shell=True, cwd=tag)
w = read_raw(f"{tag}/wave.raw")
t = w["time"]
dt = 4e-12


def fm(a, b):
    """carrier frequency over [a, b]: band-pass analytic signal around the spectral peak, phase slope"""
    tg = np.arange(a, b, dt)
    x = np.interp(tg, t, w["v(out)"])
    x = x - x.mean()
    X = np.fft.rfft(x)
    fq = np.fft.rfftfreq(len(x), dt)
    band = (fq > 0.8e9) & (fq < 4.0e9)
    if not band.any() or np.abs(X[band]).max() < 1e-9:
        return np.nan, -99.0
    fc = fq[band][np.argmax(np.abs(X[band]))]
    H = np.zeros(len(fq))
    H[(fq > fc - 60e6) & (fq < fc + 60e6)] = 2.0
    z = np.fft.irfft(X * H, n=len(x)) + 1j * np.fft.irfft(-1j * X * H, n=len(x))
    ph = np.unwrap(np.angle(z))
    n = len(ph)
    sl = np.polyfit(tg[n // 10: -n // 10], ph[n // 10: -n // 10], 1)[0] / (2 * np.pi)
    p1 = np.mean(np.abs(z[n // 10: -n // 10]) ** 2) / 4 / 2 / 100     # z carries 2x the carrier amplitude
    return sl, 10 * np.log10(p1 / 1e-3) if p1 > 0 else -99.0


def rising(x, tt, th):
    b = x > th
    k = np.nonzero(b[1:] & ~b[:-1])[0]
    return tt[k]


print(f"{tag}: {corner}, static VCTRL steps of {TSTEP * 1e6:.2f} us (first {TFIRST * 1e6:.2f} us), last 0.3 us of each")
print("  VCTRL   VDD_VCO  VTUNE   TAIL    f_RF_GHz  Pout_dBm  presc  I_3V3_mA")
rows = []
for v, e in zip(vs, ends):
    a, b = e - 0.3e-6, e - 5e-9
    m = (t >= a) & (t < b)
    f, p = fm(a, b)
    ec = rising(w["v(core_clk)"][m], t[m], 0.5 * (w["v(core_clk)"][m].min() + w["v(core_clk)"][m].max()))
    ep = rising(w["v(prescaled)"][m], t[m], 1.65)
    ratio = np.count_nonzero((ec > ep[0]) & (ec <= ep[-1])) / (len(ep) - 1) if len(ep) > 1 else np.nan
    g = lambda k: w[k][m].mean()   # noqa: E731
    rows.append((v, g("v(vdd_vco)"), g("v(vtune)"), g("v(tail_bias)"), f / 1e9, p, ratio, -g("i(vmain)") * 1e3))
    print("  %.3f   %.4f  %.4f  %.4f  %9.5f  %7.2f  %5.2f  %7.2f" % rows[-1])
r = np.array(rows)
o = np.argsort(r[:, 4])
fr, vc, vv = r[o, 4], r[o, 0], r[o, 1]
if np.nanmin(fr) <= 2.402 <= np.nanmax(fr):
    print(f"  channel 37 (2.402 GHz): static VCTRL {np.interp(2.402, fr, vc):.3f} V, VDD_VCO {np.interp(2.402, fr, vv):.4f} V")
else:
    print(f"  channel 37 (2.402 GHz) not inside the measured range {np.nanmin(fr):.4f} .. {np.nanmax(fr):.4f} GHz")
np.savetxt(f"{tag}/static.txt", r, fmt="%.5f")
