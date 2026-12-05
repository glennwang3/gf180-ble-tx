#!/usr/bin/env python3
"""Pad-to-pad part 1 check (p2p_dig.py's run): did the bytes sent on the Tx pin come out as the right packet?
 1. FINE_CODE (8 bits, two's complement) sampled mid-clock (falling clk edge) vs the golden model's codes
    fine_codes(frequency_trajectory(air_bits(pdu, 37), 8), 2 kHz) - the same comparison as test_ble_tx_uart.py, but on
    the extracted transistor-level circuit driven only from its pins.  Before and after the packet every code must be 0.
 2. DAC_M -> frequency with the corner's RF gain (trkpex.py's MHz/V; TT ROUGH, as there), per clock slot as
    trackgfsk.index: f = -gain * mean(DAC_M over the slot); carrier = constant + 2nd-order drift, fitted together with
    the code gain over the packet.  Bits = sign of the deviation averaged over each symbol (an FM discriminator with an
    integrate-and-dump), compared with air_bits; then de-whitened and decoded (ble_adv.decode): PDU + CRC24.
    Index = 2 x mean |deviation| at the centre of bits inside runs of >= 3 equal bits (BLE df1-style), df2/df1 =
    mean |deviation| at the centre of alternating bits (x !x x) over that.  Limits (as trkpex.py): index 0.45 .. 0.55,
    df2/df1 >= 0.8, every bit right, CRC OK.
    python3 p2p_check.py TAG          -> p2p/<tag>/check.json, p2p/<tag>/p2p_data.png"""
import json
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
sys.path.insert(0, "/foss/designs/pll_compact/sim/signoff")
sys.path.insert(0, "/foss/designs/pll_compact/sim/tx/model")
from rawread import read_raw  # noqa: E402
from ble_adv import air_bits, frequency_trajectory, fine_codes, decode, ADV_CHANNEL_FREQ_MHZ  # noqa: E402

S = "/foss/designs/pll_compact/sim/signoff"
SPS, TC, T_RISE0, CH = 8, 125e-9, 31.5e-9, 37
GAIN = {"ff-40": 9.854, "ss50": 6.764, "tt27": 8.508, "tt50": 8.294}   # MHz/V at DAC_M (trkpex.py)


def main(tag):
    d = f"{S}/p2p/{tag}"
    meta = json.load(open(f"{d}/meta.json"))
    c, pdu = meta["corner"], bytes.fromhex(meta["pdu"])
    import os
    raw = f"{d}/p2p.raw" if os.path.exists(f"{d}/p2p.raw") else f"{d}/p2p_part.raw"   # checkpoint while running
    w = read_raw(raw)
    t = w["time"]
    bits = air_bits(pdu, CH)
    want = fine_codes(frequency_trajectory(bits, SPS), 2e3)
    nclk = int((t[-1] - T_RISE0) / TC) - 1
    tsamp = T_RISE0 + 62.5e-9 + np.arange(nclk) * TC
    raw = sum((np.interp(tsamp, t, w[f"v(fc{i})"]) > 1.65).astype(int) << i for i in range(8))
    got = np.where(raw > 127, raw - 256, raw)
    res = {"tag": tag, "corner": c, "pdu": pdu.hex(), "n_bits": len(bits), "n_codes": len(want), "t_end_us": t[-1] * 1e6}
    nz = np.nonzero(got)[0]
    if len(nz) == 0:
        res["verdict"] = "no code ever left 0: nothing went on air"
        print(json.dumps(res, indent=1)); json.dump(res, open(f"{d}/check.json", "w"), indent=1); return
    # alignment: the offset with the most equal codes, searched around the first non-zero code
    best = max(range(max(0, nz[0] - 2 * SPS), nz[0] + 2 * SPS + 1),
               key=lambda k: np.sum(got[k:k + len(want)] == want[:len(got[k:k + len(want)])]))
    seg = got[best:best + len(want)]
    k0 = best
    t0 = T_RISE0 + k0 * TC
    res["first_code_us"] = t0 * 1e6
    res["after_start_byte_us"] = (t0 - meta["t_start_byte_end"]) * 1e6
    res["codes_compared"] = int(len(seg))
    res["codes_wrong"] = int(np.sum(seg != want[:len(seg)])) + (len(want) - len(seg))
    res["packet_complete"] = bool(len(seg) == len(want))
    res["nonzero_outside"] = int(np.count_nonzero(got[:k0])) + int(np.count_nonzero(got[k0 + len(want):]))
    res["code_range"] = [int(seg.min()), int(seg.max())]
    # DAC_M -> frequency, slot means (integral) from 5 ns after a rising edge to 5 ns before the next
    m = w["v(dac_m)"]
    ig = np.concatenate([[0], np.cumsum(0.5 * (m[1:] + m[:-1]) * np.diff(t))])
    n = len(seg)
    a = T_RISE0 + (k0 + np.arange(n)) * TC
    s = GAIN[c]
    f = -s * 1e6 * (np.interp(a + TC - 5e-9, t, ig) - np.interp(a + 5e-9, t, ig)) / (TC - 10e-9)
    xn = (a - a.mean()) / (a[-1] - a[0] + 1e-12)
    A = np.column_stack([want[:n], np.ones(n), xn, xn ** 2])
    q = np.linalg.lstsq(A, f, rcond=None)[0]
    df = f - A[:, 1:] @ q[1:]
    nb = n // SPS
    av = np.array([df[SPS * i:SPS * (i + 1)].mean() for i in range(nb)])
    rx = [int(v > 0) for v in av]
    res["bits_wrong"] = int(sum(x != y for x, y in zip(rx, bits))) + (len(bits) - nb)
    cen = 0.5 * (df[SPS * np.arange(nb) + SPS // 2 - 1] + df[SPS * np.arange(nb) + SPS // 2])
    b = np.array(bits[:nb])
    run3 = [i for i in range(1, nb - 1) if b[i - 1] == b[i] == b[i + 1]]
    alt = [i for i in range(1, nb - 1) if b[i - 1] != b[i] != b[i + 1]]
    df1, df2 = np.abs(cen[run3]).mean(), np.abs(cen[alt]).mean()
    # the same measurement on the ideal trajectory (0.5 index by construction) for reference
    fi = frequency_trajectory(bits, SPS)[:n]
    ci = 0.5 * (fi[SPS * np.arange(nb) + SPS // 2 - 1] + fi[SPS * np.arange(nb) + SPS // 2])
    res.update({"MHz_per_V": s, "kHz_per_code": q[0] / 1e3, "carrier_offset_kHz": q[1] / 1e3,
                "index": 2 * df1 / 1e6, "df2_df1": df2 / df1,
                "ideal_index_same_method": 2 * np.abs(ci[run3]).mean() / 1e6,
                "ideal_df2_df1_same_method": np.abs(ci[alt]).mean() / np.abs(ci[run3]).mean(),
                "dac_m_idle_V": float(np.interp(t0 - 1e-6, t, m))})
    try:
        rpdu, crc_ok = decode(rx, CH)
        res["decoded_pdu"], res["crc_ok"] = rpdu.hex(), bool(crc_ok)
    except Exception as e:  # noqa: BLE001
        res["decoded_pdu"], res["crc_ok"] = f"decode failed: {e}", False
    res["pdu_match"] = res["decoded_pdu"] == pdu.hex()
    res["pass"] = bool(res["packet_complete"] and res["codes_wrong"] == 0 and res["nonzero_outside"] == 0 and
                       res["bits_wrong"] == 0 and res["crc_ok"] and res["pdu_match"] and
                       0.45 <= res["index"] <= 0.55 and res["df2_df1"] >= 0.8)
    json.dump(res, open(f"{d}/check.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))
    np.savez(f"{d}/check_data.npz", a=a, f=f, df=df, want=want[:n], got=seg, rx=np.array(rx), bits=np.array(bits),
             t_dac=t, dac_m=m)
    try:
        plot(d, res, a, df, want[:n], seg, rx, bits, s)
    except Exception as e:  # noqa: BLE001
        print("plot failed:", e)


def plot(d, res, a, df, want, seg, rx, bits, s):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 1, figsize=(13, 8), sharex=True)
    tu = (a - a[0]) * 1e6
    ax[0].step(tu, want, where="post", color="#9aa5b1", lw=2.5, label="golden model code")
    ax[0].step(tu, seg, where="post", color="#1f5fbf", lw=1, label="FINE_CODE (extracted circuit, from the pins)")
    ax[0].set_ylabel("fine code"); ax[0].legend(loc="upper right", fontsize=8)
    ax[1].plot(tu, df / 1e3, color="#1f5fbf", lw=1)
    ax[1].axhline(0, color="#555", lw=0.5)
    ax[1].set_ylabel(f"deviation, kHz\n(DAC_M x {s} MHz/V)")
    nb = len(rx)
    ax[2].step(np.arange(nb + 1), list(bits[:nb]) + [bits[nb - 1]], where="post", color="#9aa5b1", lw=2.5, label="sent")
    ax[2].step(np.arange(nb + 1), list(rx) + [rx[-1]], where="post", color="#c0392b", lw=1, label="demodulated")
    ax[2].set_ylabel("bit"); ax[2].set_xlabel("time from the first code, us (1 bit = 1 us)"); ax[2].legend(fontsize=8)
    fig.suptitle(f"Pad to pad, part 1 ({res['corner']}): UART bytes on the Tx pin -> packet at DAC_M.  codes wrong "
                 f"{res['codes_wrong']}/{res['n_codes']}, bits wrong {res['bits_wrong']}/{res['n_bits']}, CRC "
                 f"{'OK' if res['crc_ok'] else 'FAIL'}, index {res['index']:.3f}", fontsize=10)
    fig.tight_layout()
    fig.savefig(f"{d}/p2p_data.png", dpi=110)


if __name__ == "__main__":
    main(sys.argv[1])
