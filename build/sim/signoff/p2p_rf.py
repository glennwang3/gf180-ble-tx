#!/usr/bin/env python3
"""Pad-to-pad simulation, part 2: the ANT pin.  Part 1 (p2p_dig.py: Tx / clk / reset_n pins -> UART -> modulator ->
DAC -> DAC_M, extracted, transistor level) gives DAC_M(t) for the whole packet.  A window of it drives the RF partition
of the same layout (layout/trk/out_res4/pex_rf: VCO, chain, PA, VTN, TRKSEN at the pins: vdd / vss / ANT, RC extracted)
through sim/bars/bars.py exactly as the data runs (tx_trk.py) do: 1.2 nH bond wires, board capacitors, VCTRL held at
the corner's channel-37 value.  The RF output at the ANT pin is FM-demodulated as fmdemod.py does it (band-pass around
the carrier, analytic signal, phase difference per 125 ns code slot, carrier + 2nd-order drift fitted with the
deviation per code), each symbol averaged over its 1 us, and compared with the packet's air bits for that window.
A whole packet (128 us) at ~2.8 s per ns is ~4 days, so the RF part runs on windows (bits B0 .. B0+N-1).
    python3 p2p_rf.py PART1_TAG WTAG B0 N        env VCTRL (1.4684), IPRE (0.505), ICS (1.0), TS_US (1.0), TMAX (4p),
                                                    CASE (bond), BOARD (1), RFNET (out_res4/pex_rf)
    -> sim/bars/<WTAG>/ (wave.raw, codes.txt, dac_m.txt, meta.json), sim/signoff/p2p/<PART1_TAG>/rf_<WTAG>.json"""
import json
import os
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
sys.path.insert(0, "/foss/designs/pll_compact/sim/tx/model")
from rawread import read_raw  # noqa: E402
from ble_adv import air_bits, frequency_trajectory, fine_codes  # noqa: E402

S = "/foss/designs/pll_compact/sim"
SPS, TC, T_RISE0, CH, STEP = 8, 125e-9, 31.5e-9, 37, 2e3
LEAD, TAIL = 3, 1


def part1(tag):
    d = f"{S}/signoff/p2p/{tag}"
    meta = json.load(open(f"{d}/meta.json"))
    raw = f"{d}/p2p.raw" if os.path.exists(f"{d}/p2p.raw") else f"{d}/p2p_part.raw"
    w = read_raw(raw)
    t = w["time"]
    bits = air_bits(bytes.fromhex(meta["pdu"]), CH)
    want = fine_codes(frequency_trajectory(bits, SPS), STEP)
    nclk = int((t[-1] - T_RISE0) / TC) - 1
    ts = T_RISE0 + 62.5e-9 + np.arange(nclk) * TC
    raw8 = sum((np.interp(ts, t, w[f"v(fc{i})"]) > 1.65).astype(int) << i for i in range(8))
    got = np.where(raw8 > 127, raw8 - 256, raw8)
    nz = np.nonzero(got)[0]
    if not len(nz):
        print(f"part 1 at {t[-1] * 1e6:.2f} us: no packet yet")
        sys.exit(3)
    k0 = max(range(max(0, nz[0] - 2 * SPS), nz[0] + 2 * SPS + 1),
             key=lambda k: np.sum(got[k:k + len(want)] == want[:len(got[k:k + len(want)])]))
    return meta, w, bits, want, k0


def demod(run, code, bits, ts_, lead, tfrom):
    """fmdemod.py's method for any bit pattern: per-slot frequency, carrier + drift fit, symbol averages"""
    w = read_raw(f"{run}/wave.raw")
    t = w["time"]
    dt = 4e-12
    tg = np.arange(0, t[-1], dt)
    x = np.interp(tg, t, w["v(out)"])
    x = x - x.mean()
    X = np.fft.rfft(x)
    fq = np.fft.rfftfreq(len(x), dt)
    band = (fq > 1.5e9) & (fq < 3.5e9)
    fc = fq[band][np.argmax(np.abs(X[band]))]
    H = np.zeros(len(fq))
    H[(fq > fc - 60e6) & (fq < fc + 60e6)] = 2.0
    z = np.fft.irfft(X * H, n=len(x)) + 1j * np.fft.irfft(-1j * X * H, n=len(x))
    ph = np.unwrap(np.angle(z))
    slots = ts_ + np.arange(len(code)) * TC
    i0 = ((slots + 5e-9) / dt).astype(int)
    i1 = ((slots + TC - 5e-9) / dt).astype(int)
    ok = i1 < len(ph)
    fs = np.full(len(code), np.nan)
    fs[ok] = (ph[i1[ok]] - ph[i0[ok]]) / (2 * np.pi * (i1[ok] - i0[ok]) * dt)
    sel = (slots >= tfrom) & np.isfinite(fs)
    xn = (slots - slots[sel].mean()) / 4e-6
    A = np.column_stack([code, np.ones(len(code)), xn, xn ** 2])
    c = np.linalg.lstsq(A[sel], fs[sel], rcond=None)[0]
    df = fs - A[:, 1:] @ c[1:]
    nb = len(bits)
    sav = np.array([df[lead + SPS * i: lead + SPS * (i + 1)].mean() for i in range(nb)])
    bc = lead + SPS * np.arange(nb) + SPS // 2
    cen = 0.5 * (df[bc - 1] + df[bc])
    b = np.array(bits)
    run3 = [i for i in range(1, nb - 1) if b[i - 1] == b[i] == b[i + 1]]
    alt = [i for i in range(1, nb - 1) if b[i - 1] != b[i] != b[i + 1]]
    rx = [int(v > 0) for v in sav]
    res = {"carrier_GHz": c[1] / 1e9, "spectral_peak_GHz": fc / 1e9, "kHz_per_code": c[0] / 1e3,
           "drift_kHz_per_us": c[2] / 4.0 / 1e3, "symbol_avg_kHz": [round(v / 1e3, 1) for v in sav],
           "symbol_centre_kHz": [round(v / 1e3, 1) for v in cen], "bits_sent": "".join(map(str, bits)),
           "bits_rx": "".join(map(str, rx)), "bits_wrong": int(sum(p != q for p, q in zip(rx, bits))),
           "residual_kHz_rms": float(np.nanstd((df - c[0] * code)[sel]) / 1e3)}
    if run3:
        res["index_runs3"] = 2 * float(np.abs(cen[run3]).mean()) / 1e6
    if run3 and alt:
        res["df2_df1"] = float(np.abs(cen[alt]).mean() / np.abs(cen[run3]).mean())
    res["eye_min_kHz"] = float(min(abs(v) for v in sav) / 1e3)
    return res


def main():
    tag1, wtag, b0, nb = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    corner_args = (os.environ.get("VCTRL", "1.4684"), os.environ.get("IPRE", "0.505"))
    meta, w, bits, want, k0 = part1(tag1)
    corner = meta["corner"]
    TS = float(os.environ.get("TS_US", "1.0")) * 1e-6
    s0 = k0 + b0 * SPS - LEAD                        # part-1 clock slot of the window's first code slot
    nsl = LEAD + nb * SPS + TAIL
    code = np.array([want[s - k0] if 0 <= s - k0 < len(want) else 0 for s in range(s0, s0 + nsl)])
    tA = T_RISE0 + s0 * TC - TS                      # part-1 time of the RF run's t = 0
    T = TS + nsl * TC
    t, m = w["time"], w["v(dac_m)"]
    if t[-1] < tA + T:
        print(f"part 1 has reached {t[-1] * 1e6:.2f} us, the window needs {(tA + T) * 1e6:.2f} us")
        sys.exit(3)
    if os.environ.get("DRY") == "1":                 # readiness check for p2p_queue.sh
        print(f"{wtag}: part 1 ready ({t[-1] * 1e6:.2f} us >= {(tA + T) * 1e6:.2f} us)")
        sys.exit(0)
    sel = (t >= tA - 5e-9) & (t <= tA + T + 5e-9)
    tt, mm = t[sel] - tA, m[sel]
    keep, last = [0], 0
    for i in range(1, len(tt)):
        if abs(mm[i] - mm[last]) > 5e-6 or tt[i] - tt[last] > 20e-9:
            keep.append(i)
            last = i
    tt, mm = tt[keep], mm[keep]
    tt[0] = 0.0
    run = f"{S}/bars/{wtag}"
    os.makedirs(run, exist_ok=True)
    np.savetxt(f"{run}/codes.txt", code, fmt="%d")
    open(f"{run}/dac_m.txt", "w").write("\n".join(f"{a:.6e} {b:.7f}" for a, b in zip(tt, mm)))
    wb = bits[b0:b0 + nb]
    json.dump({"TS": TS, "lead": LEAD, "tail": TAIL, "tfrom": max(0.2e-6, TS), "bits": "".join(map(str, wb)),
               "corner": corner, "VCTRL": float(corner_args[0]), "part1": tag1, "bits_from": b0,
               "part1_time_of_t0_us": tA * 1e6, "layout": "DAC fix res4 (layout/trk/out_res4)"},
              open(f"{run}/meta.json", "w"), indent=1)
    print(f"{wtag}: bits {b0}..{b0 + nb - 1} of the packet ({''.join(map(str, wb))}), part-1 time {tA * 1e6:.3f} .. "
          f"{(tA + T) * 1e6:.3f} us, {len(tt)} DAC_M points, RF run of {T * 1e6:.3f} us", flush=True)
    if not os.path.exists(f"{run}/wave.raw"):
        env = dict(os.environ, DACPWL=f"{run}/dac_m.txt", IPRE=corner_args[1], TFIRST=f"{T * 1e6:.4f}",
                   NET_PADS=os.environ.get("RFNET", "/foss/designs/pll_compact/layout/trk/out_res4/pex_rf"),
                   BOARD=os.environ.get("BOARD", "1"), ICS=os.environ.get("ICS", "1.0"),
                   TMAX=os.environ.get("TMAX", "4p"))
        r = subprocess.run(["python3", "bars.py", wtag, os.environ.get("CASE", "bond"), corner, "0", corner_args[0]],
                           cwd=f"{S}/bars", env=env, capture_output=True, text=True)
        print(r.stdout[-2000:], r.stderr[-1500:], flush=True)
    res = demod(run, code, wb, TS, LEAD, max(0.2e-6, TS))
    res.update({"window": wtag, "bits_from": b0, "n_bits": nb, "corner": corner, "part1": tag1})
    json.dump(res, open(f"{S}/signoff/p2p/{tag1}/rf_{wtag}.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
