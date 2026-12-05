#!/usr/bin/env python3
"""Effect of DAC mismatch (dacmm.py samples) on the data transmission.     python3 dacmm_eval.py [AR_DIR]
Per sample: the static error of the extracted DAC partition, e(code) = (VTUNE_mc - VTUNE_nom) / (dVTUNE/dDAC_M nominal),
i.e. the change of the VCO's fine-tune input referred to DAC_M (includes the ladder, the drivers, the buffer and VTN).
  A) the data run's check (trkpex.py): DAC_M(t) of the nominal extracted transient (trkpex/<c>/dac.raw) + e(code(t)),
     then trackgfsk.index (fmdemod.py's method) with the corner's MHz/V at DAC_M: index, df2/df1, 8 bits.
  B) BLE test patterns through the golden modulator (sim/tx/model/ble_adv.py, bit-exact with the RTL), each 125 ns
     slot settled at f = S x DAC_M(code), carrier = f(code 0) (the loop locks at the idle code):
     11110000 x 12 -> df1avg; 10 x 48 -> df2avg, df2 min; 4000 random bits -> bit errors, smallest |deviation| at a
     symbol centre (eye), largest frequency error against the same DAC without mismatch.
LIMITS (written before any mismatch result was read): index 0.45 .. 0.55 (A, and B's 2 df1avg / 1 MHz), df2/df1 >= 0.8
(A and B), all 8 bits (A), df2 min >= 185 kHz (B, BLE's df2max limit), 0 errors in 4000 random bits (B)."""
import glob
import json
import os
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
sys.path.insert(0, "/foss/designs/pll_compact/sim/signoff")
sys.path.insert(0, "/foss/designs/pll_compact/sim/tx/model")
from rawread import read_raw  # noqa: E402
import trackgfsk as tg  # noqa: E402
from ble_adv import gaussian_taps, fine_codes  # noqa: E402

S = "/foss/designs/pll_compact/sim/signoff"
AD = sys.argv[1] if len(sys.argv) > 1 else f"{S}/dacmm/ar6"
SLOPE = {"ff-40": 9.854, "ss50": 6.764, "tt27": 8.508, "tt50": 8.294}     # MHz/V at DAC_M, as trkpex.py (TT: rough)
code_run = np.loadtxt(f"{S}/../bars/tx4_ff-40/codes.txt").astype(int)
SPS = 8


def codes_for(bits):
    nrz = np.concatenate([np.zeros(3), np.repeat(2 * np.array(bits) - 1, SPS), np.zeros(1)])
    return fine_codes(250e3 * np.convolve(nrz, gaussian_taps(SPS), mode="same"), 2e3).astype(int)


rng = np.random.default_rng(12345)
PAT = {"p1": [int(x) for x in "11110000" * 12], "p2": [int(x) for x in "10" * 48], "rnd": list(rng.integers(0, 2, 4000))}
PC = {k: codes_for(v) for k, v in PAT.items()}
assert (codes_for([int(x) for x in "01010011"]) == code_run).all()


def centres(bits, f):
    """deviation at each symbol centre (mean of slots 3 and 4 of the symbol), first / last 2 symbols dropped"""
    k = 3 + SPS * np.arange(len(bits)) + SPS // 2
    return (0.5 * (f[k - 1] + f[k]))[2:-2], np.array(bits)[2:-2]


def static(mfun, s):
    f0 = -s * 1e6 * mfun(np.array([0]))[0]
    out = {}
    for k in PAT:
        f = -s * 1e6 * mfun(PC[k]) - f0
        dv, b = centres(PAT[k], f)
        out[k] = (dv, b, f)
    df1 = np.abs(out["p1"][0]).mean()
    df2 = np.abs(out["p2"][0])
    dv, b, _ = out["rnd"]
    return {"index_B": 2 * df1 / 1e6, "df1avg_kHz": df1 / 1e3, "df2avg_kHz": df2.mean() / 1e3, "df2min_kHz": df2.min() / 1e3,
            "df2_df1_B": df2.mean() / df1, "errors": int(((dv > 0) != (b == 1)).sum()), "eye_kHz": np.abs(dv).min() / 1e3,
            "f_rnd": out["rnd"][2]}


res = {}
for cdir in sorted(glob.glob(f"{AD}/*/")):
    c = os.path.basename(cdir.rstrip("/"))
    if not os.path.exists(f"{cdir}/s0.npz"):
        continue
    nom = np.load(f"{cdir}/s0.npz")
    cd, dm0, vt0 = nom["codes"], nom["dac_m"], nom["vtune"]
    r = np.polyfit(dm0, vt0, 1)[0]
    w = read_raw(os.environ.get("TRKPEX_DIR", f"{S}/trkpex") + f"/{c}/dac.raw")
    t, m = w["time"], w["v(dac_m)"]
    slot = np.clip(np.floor((t - tg.TS) / tg.TC).astype(int), 0, len(code_run) - 1)
    s = SLOPE[c]
    rows = []
    for f in sorted(glob.glob(f"{cdir}/s*.npz"), key=lambda x: int(os.path.basename(x)[1:-4]) if os.path.basename(x)[1:-4].isdigit() else -1):
        sd = os.path.basename(f)[1:-4]
        if not sd.isdigit():
            continue
        x = np.load(f)
        e = (x["vtune"] - vt0) / r                                  # error referred to DAC_M, per code
        em = x["dac_m"] - dm0                                       # DAC_M alone (no VTN)
        mfun = lambda q, e=e: np.interp(q, cd, dm0 + e)             # noqa: E731
        st = static(mfun, s)
        h, d21, kpc, ok = tg.index(t, m + np.interp(code_run[slot], cd, e), code_run, s)
        lin = np.polyfit(cd, x["dac_m"], 1)
        dnl = np.diff(x["dac_m"]) / lin[0] - 1
        row = {"seed": int(sd), "index_A": h, "df2_df1_A": d21, "bits_ok": bool(ok), "gain_pct": 100 * (np.polyfit(cd, dm0 + e, 1)[0] / np.polyfit(cd, dm0, 1)[0] - 1),
               "gain_dacm_only_pct": 100 * (lin[0] / np.polyfit(cd, dm0, 1)[0] - 1), "dnl_min": dnl.min(), "dnl_max": dnl.max(),
               "inl_max": np.abs((x["dac_m"] - np.polyval(lin, cd)) / lin[0]).max(), "wrong_way_steps": int((dnl <= -1).sum()),
               **{k: v for k, v in st.items() if k != "f_rnd"}}
        if int(sd) == 0:
            fnom = st["f_rnd"]
        else:
            row["max_ferr_kHz"] = np.abs(st["f_rnd"] - fnom).max() / 1e3
        row["pass"] = (0.45 <= row["index_A"] <= 0.55 and 0.45 <= row["index_B"] <= 0.55 and row["df2_df1_A"] >= 0.8 and
                       row["df2_df1_B"] >= 0.8 and row["bits_ok"] and row["df2min_kHz"] >= 185 and row["errors"] == 0)
        rows.append(row)
    res[c] = rows
    mc = [q for q in rows if q["seed"] > 0]
    n0 = rows[0]
    print(f"== {c}: {len(mc)} mismatch samples (+ nominal), {sum(q['pass'] for q in mc)} pass all limits")
    for k, lab in [("index_A", "index, data run (A)"), ("df2_df1_A", "df2/df1, data run (A)"), ("index_B", "index, 11110000 (B)"),
                   ("df2min_kHz", "df2 min kHz (B)"), ("df2_df1_B", "df2/df1 (B)"), ("eye_kHz", "random-data eye kHz (B)"),
                   ("errors", "bit errors / 4000 (B)"), ("max_ferr_kHz", "max freq error kHz (B)"), ("gain_pct", "gain change %"),
                   ("gain_dacm_only_pct", "  of it DAC_M %"), ("dnl_min", "DNL min LSB"), ("dnl_max", "DNL max LSB"), ("inl_max", "|INL| max LSB"),
                   ("wrong_way_steps", "wrong-way steps")]:
        v = np.array([q[k] for q in mc], float)
        nv = n0.get(k, float("nan"))
        if len(v):
            print(f"  {lab:28s} nominal {nv:9.4f}   MC mean {v.mean():9.4f}  sd {v.std(ddof=1) if len(v) > 1 else 0:8.4f}  min {v.min():9.4f}  max {v.max():9.4f}")
    print(f"  bits OK (A): {sum(q['bits_ok'] for q in mc)} / {len(mc)}")
json.dump(res, open(f"{AD}/eval.json", "w"), indent=1, default=float)
