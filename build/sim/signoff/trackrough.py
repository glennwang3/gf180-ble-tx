#!/usr/bin/env python3
"""Design study (NOT sign-off): modulation index as built and with the tracking DAC + transistor buffer (trackgfsk.py dac).
FF/-40, SS/50: MHz/V at DAC_M from the finished data runs themselves (kHz per code / uV per code), so as built only
               checks the way from DAC_M(t) to the index, and the tracking value is the estimate.
TT/27, TT/50:  ROUGH ONLY.  sgain.py missed its limit, so there is no accepted value; this uses the drift-corrected ones of
               sgain_diag.py (chosen after the miss), which read 2 to 3 % high where they can be checked: both are shown.
Not trackgfsk.py's "index" step: its check needs an accepted sgain result."""
import json
import sys
import numpy as np
import trackgfsk as tg
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

DATA = {"ff-40": 9.854, "ss50": 6.764}
DIAG = {"tt27": 8.508, "tt50": 8.294}
HIGH = 0.5 * (10.155 / 9.854 + 6.911 / 6.764)              # how much the corrected values read too high, mean of the two
old = json.load(open(f"{tg.D}/ideal.json"))["old"]
code = np.loadtxt(f"{tg.B}/tx4_ff-40/codes.txt")
ts = tg.TS + (np.arange(len(code)) + 0.9) * tg.TC
lay = {}
for c in ("ff-40", "ss50", "tt27"):
    w = read_raw(f"{tg.B}/tx4_{c}/dac.raw")
    t, m = w["time"], w["v(dac_m)"]
    lay[c] = -np.polyfit(code, np.interp(ts, t, m), 1)[0] * 1e6 / old[c][0]
    for s in ([DATA[c]] if c in DATA else [DIAG[c], DIAG[c] / HIGH]):
        h, d21, k, ok = tg.index(t, m, code, s)
        e = f"; data run {tg.INDEX[c]:.3f}: {100 * (h / tg.INDEX[c] - 1):+.1f} %" if c in tg.INDEX else "   ROUGH, its data run is still going"
        print(f"as built  {c:6s} {s:.3f} MHz/V: index {h:.3f}, df2/df1 {d21:.2f}, bits {'OK' if ok else 'WRONG'}{e}")
lay["tt50"] = lay["tt27"]
a = h / k                                                    # index per kHz per code, as built
for s in (DIAG["tt50"], DIAG["tt50"] / HIGH):
    print(f"as built  tt50   {s:.3f} MHz/V: index about {a * s * old['tt50'][0] * lay['tt50'] / 1e3:.3f}   ROUGH (from the slope, no DAC waveform)")
print(f"extracted / schematic DAC: " + ", ".join(f"{c} {x:.3f}" for c, x in lay.items()) + f"; corrected values read {100 * (HIGH - 1):.1f} % high on average")
for c in tg.CORNERS:
    x = np.loadtxt(f"{tg.D}/gfsk_{c}.txt")
    for s in ([DATA[c]] if c in DATA else [DIAG[c], DIAG[c] / HIGH]):
        h, d21, k, ok = tg.index(x[:, 0], x[:, 1] * lay[c], code, s)
        good = 0.45 <= h <= 0.55 and d21 >= 0.8 and ok
        print(f"tracking  {c:6s} {s:.3f} MHz/V: index {h:.3f}, df2/df1 {d21:.2f}, {k:.3f} kHz per code, bits {'OK' if ok else 'WRONG'}   "
              f"{'inside' if good else 'OUTSIDE'} the limits{'' if c in DATA else '   ROUGH'}")
