#!/usr/bin/env python3
"""Current the extracted tracking-DAC partition draws from VDD_VCO (trkpex/<c>/dac.raw), split into
  slow   mean over each 125 ns code slot (after 0.35 us), its spread = the buffer's design quantity (limit 2.4 nA,
         trackbuf.py: 5 kHz with a 1 kOhm regulator output)
  fast   charge per code slot of the part above the slot mean (|Q|, fC) and what it would do to VDD_VCO with the
         regulator's 4.3 pF output capacitor alone (pessimistic: the VCO's own capacitance and the loop are ignored)
The VDD_VCO port carries ALL VDD_VCO metal of the partition (the strap past VTN included), so capacitive coupling
from VTUNE / DAC_M and the data wires onto that existing metal is in it too, not only TRKSEN."""
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

TS, TC = 0.15e-6, 125e-9
KF = {"ff-40": 2.1, "ss50": 0.70, "tt27": 1.3, "tt50": 1.2}          # MHz (RF) per mV of VDD_VCO, rough
for c in sys.argv[1:] or ["ff-40", "ss50", "tt27", "tt50"]:
    w = read_raw(f"/foss/designs/pll_compact/sim/signoff/trkpex/{c}/dac.raw")
    t, i = w["time"], -w["i(vvco)"]
    tu = np.arange(0.35e-6, t[-1], 0.05e-9)
    iu = np.interp(tu, t, i)
    slots = np.arange(0.35e-6, t[-1] - TC, TC)
    mean, q = [], []
    for a in slots:
        m = (tu >= a) & (tu < a + TC)
        mu = iu[m].mean()
        mean.append(mu)
        q.append(np.trapezoid(np.abs(iu[m] - mu), tu[m]) / 2)          # charge moved out and back, per slot
    mean, q = np.array(mean), np.array(q)
    qmax = q.max()
    dv = qmax / 4.3e-12
    print(f"{c:6s} slow: slot means {mean.min() * 1e9:+.3f} .. {mean.max() * 1e9:+.3f} nA (spread {np.ptp(mean) * 1e9:.3f} nA, "
          f"limit 2.4); fast: peak {np.abs(iu - np.interp(tu, slots + TC / 2, mean)).max() * 1e9:.0f} nA, charge per slot up to "
          f"{qmax * 1e15:.2f} fC -> {dv * 1e6:.1f} uV on 4.3 pF ({dv * 1e3 * KF[c] * 1e3:.2f} kHz momentary at ~{KF[c]} MHz/mV)")
