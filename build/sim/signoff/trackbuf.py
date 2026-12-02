#!/usr/bin/env python3
"""Design study (NOT sign-off, schematic level): transistor buffer that makes the ladder supply VREF follow VDD_VCO.
    python3 trackbuf.py check      DC (all 256 codes), loop stability and code steps at the four corners
Limits, set before the first run:
  static   |VREF - VDD_VCO| <= 1 % of VDD_VCO at every code, at VDD 3.26 V (the chip's internal supply at SS/50)
  loop     phase margin >= 45 deg with the ladder at its smallest and at its largest load
  dynamic  after the worst code steps VREF is back within 1 % (of its settled value) within 60 ns
  VDD_VCO  the current taken from it changes by less than 2.4 nA after the filter (5 kHz at 2.09 GHz/V and 1 kOhm)
Buffer: NMOS-input 5-transistor amplifier (18 uA per side) + PMOS output device, Miller capacitor with series
resistor, input filter (5 x 20 um strips + 1 pF).  Device rules: W >= 0.36, 0.28 <= L <= 6 um."""
import json
import os
import sys
import numpy as np
from trackdac import CORNERS, CTRL, D, DRV, VDDVCO, dacdeck, dacr, libs, run, stats, vtn  # noqa: F401

VDD = float(os.environ.get("VDDB", "3.26"))
P = {"WP": 8.0, "NP": 5, "CC": 22.0, "LZ": 2.0, "CL": 32.0, "NF": 5, "CF": 16.0, "WS": 2.0, "WT": 4.0, "W1": 4.0}
ONLY = os.environ.get("ONLY", "").split() or list(CORNERS)
for q in sys.argv[2:]:                                   # e.g. NP=8 CC=30
    a, b = q.split("=")
    P[a] = float(b)


def buf():
    r20 = "ppolyf_u_1k r_width=1u r_length=20u"
    s = ".subckt TRKBUF IN FB OUT VDD VSS\n"
    nb = ["VDD"] + [f"b{i}" for i in range(1, 6)] + ["NB"]
    s += "".join(f"XRB{i} {a} {b} VSS {r20}\n" for i, (a, b) in enumerate(zip(nb, nb[1:])))
    f = ["IN"] + [f"f{i}" for i in range(1, int(P["NF"]))] + ["INF"]
    s += "".join(f"XRF{i} {a} {b} VSS {r20}\n" for i, (a, b) in enumerate(zip(f, f[1:])))
    s += f"""XCF INF VSS cap_nmos_03v3 c_length={P['CF']:g}u c_width={P['CF']:g}u
XMB NB NB VSS VSS nfet_03v3 w=2u l=1u
XMT T NB VSS VSS nfet_03v3 w={P['WT']:g}u l=1u
XM1 G INF T VSS nfet_03v3 w={P['W1']:g}u l=0.5u
XM2 X FB T VSS nfet_03v3 w={P['W1']:g}u l=0.5u
XM3 X X VDD VDD pfet_03v3 w=4u l=0.5u
XM4 G X VDD VDD pfet_03v3 w=4u l=0.5u
"""
    s += "".join(f"XMP{i} OUT G VDD VDD pfet_03v3 w={P['WP']:g}u l=0.28u\n" for i in range(int(P["NP"])))
    s += f"""XMS OUT NB VSS VSS nfet_03v3 w={P['WS']:g}u l=1u
XCC OUT Z cap_mim_2f0_m4m5_noshield c_width={P['CC']:g}u c_length={P['CC']:g}u
XRZ Z G VSS ppolyf_u_1k r_width=1u r_length={P['LZ']:g}u
XCL OUT VSS cap_nmos_03v3 c_length={P['CL']:g}u c_width={P['CL']:g}u
.ends TRKBUF
"""
    return s


def check():
    cells = dacr([3.2, 3.2]) + vtn + buf()
    good, res = True, {}
    print("sizes", P, f"VDD {VDD} V")
    for c in ONLY:
        vin = VDDVCO[c]
        head = f"Vsup vbuf 0 {VDD}\nVin vin 0 {vin:.6f}\n"
        # static: all codes
        x = run("bdc", f"buffer dc {c}\n" + dacdeck(c, cells, True, None, head + "XB vin vref vref vbuf 0 TRKBUF\n") +
                CTRL.format(t="bdc", more="v(vref) i(vsup)"))
        st, vr = stats(x), x[:, 5]
        err = 100 * np.abs(vr / vin - 1).max()
        worst = int(np.argmin(vr))
        isup = -x[:, 7]
        # loop gain at the lightest and the heaviest load
        pm = []
        for i in (0.0, 150e-6):
            deck = (f"buffer loop {c}\n{libs(c)}{buf()}{head}XB vin fb out vbuf 0 TRKBUF\nIL out 0 {i}\nLfb out fb 1e6\nCfb fb ac 1e6\n"
                    "Vac ac 0 dc 0 ac 1\n.control\nset noaskquit\nac dec 40 100 3g\nlet mag = vm(out)\nlet pha = 180/pi*vp(out)\n"
                    "wrdata bac.txt mag pha\nquit\n.endc\n.end\n")
            a = run("bac", deck)
            f, mag, pha = a[:, 0], a[:, 1], np.unwrap(a[:, 3] * np.pi / 180) * 180 / np.pi
            pha = pha - pha[0]                            # 0 at DC (the loop's own sign removed)
            j = np.where((mag[:-1] >= 1) & (mag[1:] < 1))[0]
            if not len(j):
                pm.append((np.nan, np.nan, mag[0]))
                continue
            j = j[-1]
            fu = np.exp(np.interp(0, [np.log(mag[j + 1]), np.log(mag[j])], [np.log(f[j + 1]), np.log(f[j])]))
            pm.append((180 + float(np.interp(fu, f, pha)), fu / 1e6, mag[0]))
        # code steps: n = 0 <-> 255, 127 <-> 128, 85 <-> 170, 100 ns apart from 400 ns (full ladder with its drivers)
        seq = [(0, 0), (400e-9, 255), (500e-9, 0), (600e-9, 127), (700e-9, 128), (800e-9, 85), (900e-9, 170), (1000e-9, 85), (1100e-9, 127)]
        src = ""
        for b in range(8):
            pts = [f"0 {3.3 * ((seq[0][1] >> b) & 1):g}"]
            for (t0, n0), (t1, n1) in zip(seq, seq[1:]):
                if (n0 >> b) & 1 != (n1 >> b) & 1:
                    pts += [f"{t1:.5e} {3.3 * ((n0 >> b) & 1):g}", f"{t1 + 0.2e-9:.5e} {3.3 * ((n1 >> b) & 1):g}"]
            src += f"Vc{b} c{b} 0 PWL({' '.join(pts)})\nXI{b} c{b} d{b} vdd vref 0 DRVT\n"
        deck = (f"buffer steps {c}\n{libs(c)}{cells}{DRV}{head}Vvdd vdd 0 {VDD}\n{src}Vzero zero 0 0\nXIT zero dt vdd vref 0 DRVT\n"
                "XB vin vref vref vbuf 0 TRKBUF\nXD dt d0 d1 d2 d3 d4 d5 d6 d7 m 0 E03_DACR\nXV m vdd 0 vt E03_VTN\n"
                ".options method=gear reltol=1e-4 abstol=1e-13 vntol=1e-7\n.control\nset noaskquit\nset num_threads=1\n"
                "tran 0.05n 1200n 0 0.1n\nwrdata btr.txt v(vref) i(vin) v(m)\nquit\n.endc\n.end\n")
        y = run("btr", deck)
        t, v, ii = y[:, 0], y[:, 1], -y[:, 3]
        ts, dip = 0.0, 0.0
        for (t1, _) in seq[1:]:
            m = (t >= t1) & (t < t1 + 99e-9)
            fin = v[(t >= t1 + 90e-9) & (t < t1 + 99e-9)].mean()
            out = np.where(np.abs(v[m] / fin - 1) > 0.01)[0]
            ts = max(ts, (t[m][out[-1]] - t1) * 1e9 if len(out) else 0.0)
            dip = max(dip, np.abs(v[m] - fin).max())
        late = t > 350e-9
        di = (ii[late].max() - ii[late].min()) * 1e9
        okc = [err <= 1, min(q[0] for q in pm) >= 45, ts <= 60, di < 2.4]
        good &= all(okc)
        res[c] = {"DAC_M_uV": st[0], "INL": st[2], "DNL": st[3], "err_pct": err, "pm": pm, "settle_ns": ts, "dip_mV": dip * 1e3, "dI_nA": di}
        print(f"{c:6s} static error {err:.2f} % (worst at n = {worst}, VREF {vr.min():.4f} .. {vr.max():.4f} V for {vin:.4f} V){'' if okc[0] else ' FAIL'}; "
              f"{st[0]:.1f} uV per code, INL {st[2]:.2f} DNL {st[3]:.2f} LSB, {st[4]} wrong; phase margin "
              + " / ".join(f"{q[0]:.0f} deg at {q[1]:.1f} MHz (DC gain {q[2]:.0f})" for q in pm) + ("" if okc[1] else " FAIL") +
              f"; steps: back in 1 % after {ts:.0f} ns{'' if okc[2] else ' FAIL'}, largest dip {dip * 1e3:.0f} mV; "
              f"VDD_VCO current changes by {di:.3f} nA{'' if okc[3] else ' FAIL'}; supply {isup.min() * 1e6:.0f} .. {isup.max() * 1e6:.0f} uA", flush=True)
    print(("BUFFER LIMITS MET" if good else "BUFFER LIMITS NOT MET") + (f" (only {ONLY})" if len(ONLY) < 4 else ""))
    if len(ONLY) == 4:
        json.dump({"P": P, "VDD": VDD, "res": res}, open(f"{D}/buf.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    {"check": check}[sys.argv[1]]()
