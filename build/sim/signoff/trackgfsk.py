#!/usr/bin/env python3
"""Design study (NOT sign-off): modulation index with the tracking DAC.
    python3 trackgfsk.py dac      schematic DAC (tracking drivers + transistor buffer) driven by the data runs' codes: DAC_M(t)
    python3 trackgfsk.py index    index from DAC_M(t) and the measured MHz/V at DAC_M (sgain.json)
The frequency is S * DAC_M (static gain; VTUNE settles in a few ns), averaged per 125 ns code slot as fmdemod.py does, and
the index is worked out as there.  Set before the run: the method is used only if, with the as-built DAC_M(t) of the data
runs, it gives their index within 5 % at both corners that have one (FF/-40 0.597, SS/50 0.366).
Layout effect: the as-built DAC gives 3 to 4 % more per code extracted than at schematic level; the new one is scaled
by the same factor (TT/50: TT/27's)."""
import json
import os
import sys
import numpy as np
import trackbuf as tb
sys.path.insert(0, "/foss/designs/pll_compact/sim/lock")
from moscap_series import NAME, SUBCKT
from trackdac import CORNERS, D, DRV, VDDVCO, dacr, libs, run, vtn

S = "/foss/designs/pll_compact/sim"
B = f"{S}/bars"
BITS = "01010011"
TS, TC, SPS, LEAD = 0.15e-6, 125e-9, 8, 3
INDEX = {"ff-40": 0.597, "ss50": 0.366}
SIZES = {"WS": 4.0, "LZ": 5.0, "NF": 10.0, "CF": 22.0}
STRIPS = [3.2, 3.2]


def dac():
    tb.P.update(SIZES)
    code = np.loadtxt(f"{B}/tx4_ff-40/codes.txt").astype(int)
    n = 127 - code
    T = TS + len(code) * TC
    for c in CORNERS:
        src = ""
        for b in range(8):
            pts = [f"0 {3.3 * ((n[0] >> b) & 1):g}"]
            for k in range(1, len(n)):
                if (n[k - 1] >> b) & 1 != (n[k] >> b) & 1:
                    t0 = TS + k * TC
                    pts += [f"{t0:.5e} {3.3 * ((n[k - 1] >> b) & 1):g}", f"{t0 + 0.2e-9:.5e} {3.3 * ((n[k] >> b) & 1):g}"]
            src += f"Vc{b} c{b} 0 PWL({' '.join(pts)})\nXI{b} c{b} d{b} vdd vref 0 DRVT\n"
        deck = (f"tracking DAC, data codes, {c}\n{libs(c)}{dacr(STRIPS)}{vtn}{tb.buf()}{DRV}Vvdd vdd 0 {tb.VDD}\nVsup vbuf 0 {tb.VDD}\n"
                f"Vin vin 0 {VDDVCO[c]:.6f}\n{src}Vzero zero 0 0\nXIT zero dt vdd vref 0 DRVT\nXB vin vref vref vbuf 0 TRKBUF\n"
                "XD dt d0 d1 d2 d3 d4 d5 d6 d7 m 0 E03_DACR\nXV m vdd 0 vt E03_VTN\n"
                ".options klu method=gear reltol=2e-4 abstol=1e-12 vntol=1e-7\n.control\nset noaskquit\nset num_threads=1\n"
                f"tran 0.2n {T * 1e9:.1f}n 0 0.4n\nwrdata gfsk_{c}.txt v(m) v(vref)\nquit\n.endc\n.end\n")
        # the PDK capacitor stops at t = 0 ("timestep too small"): moscap_series.py instead (same C(V), tested)
        head, rest = deck.split("\n", 1)
        deck = head + "\n" + SUBCKT + rest.replace(" cap_nmos_03v3 ", f" {NAME} ")
        x = run(f"gfsk_{c}", deck, timeout=500)
        ok = x[-1, 0] > 0.999 * T
        print(f"{c}: {'done' if ok else 'STOPPED'} at {x[-1, 0] * 1e6:.2f} of {T * 1e6:.2f} us, VREF {x[:, 3].min():.3f} .. {x[:, 3].max():.3f} V "
              f"for {VDDVCO[c]:.3f} V", flush=True)


def index(t, m, code, s):
    """as in fmdemod.py: slot means, deviation from the fitted carrier (constant + slope), symbol centres"""
    slots = TS + np.arange(len(code)) * TC
    ig = np.concatenate([[0], np.cumsum(0.5 * (m[1:] + m[:-1]) * np.diff(t))])
    f = -s * 1e6 * np.array([(np.interp(a + TC - 5e-9, t, ig) - np.interp(a + 5e-9, t, ig)) / (TC - 10e-9) for a in slots])
    sel = slots >= 0.2e-6
    xn = (slots - slots[sel].mean()) / 4e-6
    A = np.column_stack([code, np.ones(len(code)), xn, xn ** 2])
    q = np.linalg.lstsq(A[sel], f[sel], rcond=None)[0]
    df = f - A[:, 1:] @ q[1:]
    bc = LEAD + SPS * np.arange(len(BITS)) + SPS // 2
    sc = 0.5 * (df[bc - 1] + df[bc])
    av = np.array([df[LEAD + SPS * i: LEAD + SPS * (i + 1)].mean() for i in range(len(BITS))])
    r2 = np.abs(sc[[5, 7]]).mean()
    return 2 * r2 / 1e6, np.abs(sc[:4]).mean() / r2, q[0] / 1e3, "".join("1" if v > 0 else "0" for v in av) == BITS


def evaluate():
    sg = json.load(open(f"{S}/signoff/sgain.json"))
    old = json.load(open(f"{D}/ideal.json"))["old"]
    code = np.loadtxt(f"{B}/tx4_ff-40/codes.txt")
    from rawread import read_raw
    good, lay = True, {}
    for c in ("ff-40", "ss50", "tt27"):
        w = read_raw(f"{B}/tx4_{c}/dac.raw")
        t, m = w["time"], w["v(dac_m)"]
        ts = TS + (np.arange(len(code)) + 0.9) * TC
        lay[c] = -np.polyfit(code, np.interp(ts, t, m), 1)[0] * 1e6 / old[c][0]
        s = abs(sg[c]["MHz_per_V"]) if c in sg else np.nan
        h, d21, k, ok = index(t, m, code, s)
        e = ""
        if c in INDEX:
            good = good and abs(h / INDEX[c] - 1) < 0.05
            e = f"; data run {INDEX[c]:.3f}: {100 * (h / INDEX[c] - 1):+.1f} %"
        else:
            e = "; PREDICTION, its data run is still going"
        print(f"as built  {c:6s} index {h:.3f}, df2/df1 {d21:.2f}, {k:.3f} kHz per code, bits {'OK' if ok else 'WRONG'} "
              f"(extracted / schematic DAC {lay[c]:.3f}){e}")
    lay["tt50"] = lay["tt27"]
    if "tt50" in sg:
        s = abs(sg["tt50"]["MHz_per_V"])
        print(f"as built  tt50   about {0.5 * (0.597 / 2.501 + 0.366 / 1.557) * s * old['tt50'][0] * lay['tt50'] / 1e3:.3f} "
              "(from the slope only: no DAC waveform yet)")
    print("METHOD OK" if good else "METHOD NOT GOOD ENOUGH (do not use)")
    allin = True
    for c in CORNERS:
        x = np.loadtxt(f"{D}/gfsk_{c}.txt")
        h, d21, k, ok = index(x[:, 0], x[:, 1] * lay[c], code, abs(sg[c]["MHz_per_V"]))
        inside = 0.45 <= h <= 0.55 and d21 >= 0.8 and ok
        allin = allin and inside
        print(f"tracking  {c:6s} index {h:.3f} (0.45 .. 0.55), df2/df1 {d21:.2f} (>= 0.8), {k:.3f} kHz per code, bits "
              f"{'OK' if ok else 'WRONG'}   {'inside' if inside else 'OUTSIDE'}")
    print("ALL FOUR INSIDE THE LIMITS" if allin else "NOT ALL INSIDE THE LIMITS")


if __name__ == "__main__":
    sys.path.insert(0, S)
    {"dac": dac, "index": evaluate}[sys.argv[1]]()
