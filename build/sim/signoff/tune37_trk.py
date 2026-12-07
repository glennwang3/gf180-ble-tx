#!/usr/bin/env python3
"""Settled channel-37 operating point of the RF partition at a corner (pushed layout, bond wires, board capacitors).
The regulator settles with a ~130 ns time constant, so a short run only shows the settled value if it starts there:
each iteration runs 45 ns with VCTRL and a preload current IPRE (bars.py), fits VDD_VCO(t) = Vinf + D exp(-t / tau) from
12 ns on, and corrects IPRE until |D| is small and VCTRL until the frequency at Vinf is 2.402 GHz.
    python3 tune37.py CORNER DACM VCTRL0 IPRE0 KF KV      KF GHz per V of VDD_VCO, KV VDD_VCO volts per VCTRL volt
TRACKING-DAC LAYOUT (main 23bd0ec, layout/trk/out/pex_rf), runs tnT_<c>_<k>.  Writes tuneT_<corner>.json (VCTRL, IPRE, VDD_VCO).
Other layouts (2026-12-05): env TRK_OUT (extraction directory; layout/trk/out_res4 = EV2 res4, main ad94b28) and SO_SET (run
letter: SO_SET=R gives runs tnR_<c>_<k> and tuneR_<corner>.json).  This is an extrapolation: the 400 ns sign-off run confirms it.
"""
import json
import os
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

S = "/foss/designs/pll_compact/sim"
SET = os.environ.get("SO_SET", "T")
TRK = os.environ.get("TRK_OUT", "/foss/designs/pll_compact/layout/trk/out")
corner, dacm = sys.argv[1], sys.argv[2]
vc, ip, kf, kv = (float(x) for x in sys.argv[3:7])
TAU, T0, KI = 130e-9, 12e-9, 0.56                          # s, s, V of VDD_VCO per mA of preload (TT trial t1_pre* / t2_tt)
hist = []
for it in range(1, 7):
    tag = f"tn{SET}_{corner}_{it}"
    env = dict(os.environ, NET_PADS=f"{TRK}/pex_rf", BOARD="1", TFIRST="0.045",
               IPRE=f"{ip:.4f}")
    subprocess.run(["bash", f"{S}/signoff/slotrun.sh", "python3", "bars.py", tag, "bond", corner, dacm, f"{vc:.4f}"],
                   cwd=f"{S}/bars", env=env, stdout=open(f"{S}/bars/{tag}.out", "w"), stderr=subprocess.STDOUT)
    w = read_raw(f"{S}/bars/{tag}/wave.raw")
    t = w["time"]
    assert t[-1] > 0.999 * 45e-9, "run stopped early"
    dt = 4e-12
    tg = np.arange(0, t[-1], dt)
    v = np.interp(tg, t, w["v(vdd_vco)"] - w["v(greg)"])
    n = int(1e-9 / dt)
    v = np.convolve(v, np.ones(n) / n, mode="same")          # 1 ns mean: removes the RF ripple
    m = (tg > T0) & (tg < t[-1] - 1e-9)
    A = np.column_stack([np.ones(m.sum()), np.exp(-tg[m] / TAU)])
    (vinf, D), *_ = np.linalg.lstsq(A, v[m], rcond=None)
    cc = np.interp(tg, t, w["v(core_clk)"] - w["v(gpre)"])
    X, fq = np.fft.fft(cc - cc.mean()), np.fft.fftfreq(len(cc), dt)
    X[(fq < 0.6e9) | (fq > 1.7e9)] = 0
    ph = np.unwrap(np.angle(np.fft.ifft(X)))
    k = (tg > t[-1] - 14e-9) & (tg < t[-1] - 2e-9)
    f = 2 * np.polyfit(tg[k], ph[k], 1)[0] / 2 / np.pi / 1e9
    vk = v[k].mean()
    finf = f + kf * (vinf - vk)                              # frequency once VDD_VCO is at Vinf
    hist.append(tuple(float(q) for q in (vc, ip, vinf, D, f, vk, finf)))
    print(f"{corner} {it}: VCTRL {vc:.4f} V, IPRE {ip:.3f} mA: f {f:.4f} GHz at VDD_VCO {vk:.4f} V; fit: settles to {vinf:.4f} V "
          f"(start off by {D * 1e3:+.1f} mV) -> {finf:.4f} GHz", flush=True)
    if abs(D) < 0.010 and abs(finf - 2.402) < 0.004:
        break
    if abs(finf - 2.402) > 0.3 or abs(D) > 0.35:             # not a start error: VDD_VCO collapsed or the fit is meaningless
        print(f"{corner}: out of range, stopped (look at {tag})", flush=True)
        break
    if len(hist) >= 2 and abs(hist[-1][1] - hist[-2][1]) > 0.02:          # secant: what 1 mA of preload does to D
        g = (hist[-1][3] - hist[-2][3]) / (hist[-1][1] - hist[-2][1])
        if 0.2 < g < 2.0:
            KI = g
    vc += (2.402 - finf) / (kf * kv)
    ip = max(-0.4, ip - D / KI)         # the start value also moves with VCTRL, so only the start error D is corrected (a
    # negative preload lowers a start that is too high: FF/-40)
json.dump({"corner": corner, "ICS": float(os.environ.get("ICS") or 1), "VCTRL": hist[-1][0], "IPRE": hist[-1][1], "VDD_VCO": hist[-1][2], "f_GHz": hist[-1][6],
           "D_mV": hist[-1][3] * 1e3, "converged": bool(abs(hist[-1][3]) < 0.010 and abs(hist[-1][6] - 2.402) < 0.004),
           "history": hist}, open(f"{S}/signoff/tune{SET}_{corner}.json", "w"), indent=1)
print(f"{corner}: " + ("converged" if abs(hist[-1][3]) < 0.010 and abs(hist[-1][6] - 2.402) < 0.004 else "NOT converged"), flush=True)
