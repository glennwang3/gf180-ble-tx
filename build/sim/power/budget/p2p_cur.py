#!/usr/bin/env python3
"""3.3 V current of the pad-to-pad part 1 netlist (ble_tx_uart, glue_a, TRKDAC, DACR4, VTN4, TRKSEN; extracted, TT/27)
before and during the packet, and the same minus VTN4's VDD -> VTUNE resistor (RVT1, also in the RF partition's current).
    python3 p2p_cur.py [TAG]"""
import json
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

tag = sys.argv[1] if len(sys.argv) > 1 else "tt27r4"
d = f"/foss/designs/pll_compact/sim/signoff/p2p/{tag}"
import os
w = read_raw(f"{d}/p2p.raw" if os.path.exists(f"{d}/p2p.raw") else f"{d}/p2p_part.raw")
t, i, vt = w["time"], -w["i(vmain)"], w["v(vtune)"]
ig = np.concatenate([[0], np.cumsum(0.5 * (i[1:] + i[:-1]) * np.diff(t))])
R1 = (1000 * 6.65 + 170.9) / (1.0 - 0.0296)          # RVT1 1 x 6.65 um ppolyf_u_1k, TT (ohm)


def avg(a, b):
    b = min(b, t[-1])
    m = (t >= a) & (t <= b)
    return {"from_us": a * 1e6, "to_us": b * 1e6,
            "I_mA": (np.interp(b, t, ig) - np.interp(a, t, ig)) / (b - a) * 1e3,
            "I_RVT1_mA": float(np.mean((3.3 - vt[m]) / R1)) * 1e3}


res = {"t_end_us": t[-1] * 1e6, "loading": avg(20e-6, 100e-6)}
if t[-1] > 131e-6:
    res["packet"] = avg(130e-6, 257e-6)
for k in ("loading", "packet"):
    if k in res:
        res[k]["I_without_RVT1_mA"] = res[k]["I_mA"] - res[k]["I_RVT1_mA"]
json.dump(res, open(f"/foss/designs/pll_compact/sim/power/budget/p2p_cur_{tag}.json", "w"), indent=1)
print(json.dumps(res, indent=1))
