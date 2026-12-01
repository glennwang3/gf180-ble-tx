#!/usr/bin/env python3
"""Find and check BLE advertising packets in an SDR recording (test plan T8, T10).

    python test/sdr_decode.py capture.cf32 --rate 8e6 [--offset HZ] [--channel 37] [--pdu HEX] [--format cf32|cs16|cu8]

The recording must be centred near the channel (2402 MHz for channel 37); --offset is the signal's offset from the
centre in Hz.  --rate must be at least 4 Msample/s (8 recommended).  For every packet it prints the time, the CRC
result, the carrier offset, the deviation and the drift, then a summary.  With --pdu only packets with exactly that
PDU count as right.  Exit code: 0 if at least one packet was found and all of them were right, else 1.

The measurements are for comparing chips and spotting problems.  They are not a certified BLE RF-PHY test.
Uses the golden model (model/ble_adv.py) for the packet format; needs only numpy.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model"))
from ble_adv import ADV_ACCESS_ADDRESS, SYMBOL_RATE, bytes_to_bits, decode  # noqa: E402

AA_BITS = np.array(bytes_to_bits(ADV_ACCESS_ADDRESS.to_bytes(4, "little")))
PREAMBLE = 8
MAX_BITS = PREAMBLE + 32 + (2 + 37 + 3) * 8        # preamble, access address, header + 37 bytes + CRC


def read_iq(path, fmt="cf32"):
    """complex samples of a raw IQ file: cf32 (GNU Radio), cs16 or cu8 (rtl_sdr)"""
    if fmt == "cf32":
        return np.fromfile(path, dtype=np.complex64)
    if fmt == "cs16":
        x = np.fromfile(path, dtype=np.int16).astype(np.float32)
    elif fmt == "cu8":
        x = np.fromfile(path, dtype=np.uint8).astype(np.float32) - 127.5
    else:
        raise ValueError(fmt)
    x = x[: len(x) // 2 * 2]
    return x[0::2] + 1j * x[1::2]


def channel_filter(iq, rate, offset=0.0, half_bw=0.8e6):
    """shift the signal to 0 Hz and keep +-half_bw (windowed-sinc low-pass, no delay)"""
    n = np.arange(len(iq))
    x = iq * np.exp(-2j * np.pi * offset / rate * n)
    taps = int(rate / 1e6 * 4) | 1
    k = np.arange(taps) - taps // 2
    h = np.sinc(2 * half_bw / rate * k) * np.blackman(taps)
    return np.convolve(x, h / h.sum(), mode="same")


def find_packets(iq, rate, channel=37, offset=0.0):
    """list of dicts, one per packet whose access address was found (CRC right or not)"""
    if rate < 4 * SYMBOL_RATE:
        raise ValueError("the sample rate must be at least 4 Msample/s")
    x = channel_filter(np.asarray(iq), rate, offset)
    freq = np.angle(x[1:] * np.conj(x[:-1])) * rate / (2 * np.pi)
    sps = rate / SYMBOL_RATE
    # average frequency over 60 % of a symbol, at any sample position
    w = max(1, int(round(0.6 * sps)))
    f = np.convolve(freq, np.ones(w) / w, mode="same")
    # access address: correlate the frequency with the 32 known symbols (a constant offset cancels out)
    t = np.arange(32) * sps
    ref = 2.0 * AA_BITS - 1
    ref = ref - ref.mean()
    last = len(f) - int(np.ceil((32 - 1) * sps)) - 1
    if last <= 0:
        return []
    idx = np.round(t).astype(int)
    seg = np.stack([f[i: i + last] for i in idx])
    mean = seg.mean(axis=0)
    corr = (ref[:, None] * (seg - mean)).sum(axis=0)
    norm = np.sqrt((ref ** 2).sum() * ((seg - mean) ** 2).sum(axis=0)) + 1e-9
    score = corr / norm
    out, skip = [], -1
    for i in np.nonzero(score > 0.8)[0]:
        if i < skip:
            continue
        j = i + int(np.argmax(score[i: i + int(2 * sps)]))          # best position around the first hit
        if j + int(MAX_BITS * sps) > len(f) and j + int((32 + 16) * sps) > len(f):
            break
        # mean of the zero and the one level over the access address: carrier offset and slicing level
        levels = f[j + idx]
        mid = 0.5 * (levels[AA_BITS == 1].mean() + levels[AA_BITS == 0].mean())
        nsym = min(MAX_BITS - PREAMBLE, int((len(f) - j - 1) / sps))
        pos = np.round(j + np.arange(nsym) * sps).astype(int)
        syms = f[pos]
        bits = [0] * PREAMBLE + [int(s > mid) for s in syms]         # decode() skips the preamble and access address
        try:
            pdu, ok = decode(bits, channel)
        except (IndexError, AssertionError):
            skip = j + int(32 * sps)
            continue
        n = min((len(pdu) + 3) * 8 + 32, nsym)                        # access address + PDU + CRC
        s = syms[:n]
        b = np.array(bits[PREAMBLE: PREAMBLE + n])
        # the middle one of three equal bits has the full deviation, a single bit between two others a smaller one
        run3 = np.r_[False, (b[1:-1] == b[:-2]) & (b[1:-1] == b[2:]), False]
        iso = np.r_[False, (b[1:-1] != b[:-2]) & (b[1:-1] != b[2:]), False]
        dev = np.abs(s - mid)
        k = max(8, n // 8)
        centre = lambda q: 0.5 * (np.mean(q[0][q[1] == 1]) + np.mean(q[0][q[1] == 0]))     # noqa: E731
        first, end = (s[:k], b[:k]), (s[-k:], b[-k:])
        ok_lvl = all(0 < q[1].sum() < len(q[1]) for q in (first, end))
        out.append({"time_s": j / rate, "crc_ok": bool(ok), "pdu": pdu, "offset_hz": float(mid + offset),
                    "dev_run_hz": float(dev[run3].mean()) if run3.any() else float("nan"),
                    "dev_alt_hz": float(dev[iso].mean()) if iso.any() else float("nan"),
                    "drift_hz": float(centre(end) - centre(first)) if ok_lvl else float("nan"), "score": float(score[j])})
        skip = j + int((n if ok else 32) * sps)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Find and check BLE advertising packets in an IQ recording")
    p.add_argument("file")
    p.add_argument("--rate", type=float, required=True, help="sample rate in samples/s (>= 4e6)")
    p.add_argument("--offset", type=float, default=0.0, help="signal offset from the recording's centre, Hz")
    p.add_argument("--channel", type=int, default=37)
    p.add_argument("--format", default="cf32", choices=("cf32", "cs16", "cu8"))
    p.add_argument("--pdu", help="expected PDU in hex: only identical packets count as right")
    a = p.parse_args(argv)
    want = bytes.fromhex(a.pdu) if a.pdu else None
    pk = find_packets(read_iq(a.file, a.format), a.rate, a.channel, a.offset)
    good = 0
    for q in pk:
        right = q["crc_ok"] and (want is None or q["pdu"] == want)
        good += right
        print(f"{q['time_s'] * 1e3:10.3f} ms  {'OK   ' if right else 'WRONG'}  CRC {'ok ' if q['crc_ok'] else 'BAD'}  "
              f"carrier {q['offset_hz'] / 1e3:+7.1f} kHz  deviation {q['dev_run_hz'] / 1e3:5.0f} kHz (runs) / "
              f"{q['dev_alt_hz'] / 1e3:5.0f} kHz (single bits)  drift {q['drift_hz'] / 1e3:+6.1f} kHz  {len(q['pdu'])} bytes")
    if pk:
        print(f"{good} of {len(pk)} packets right ({100 * good / len(pk):.1f} %)")
        dev = [q["dev_run_hz"] for q in pk if q["crc_ok"]]
        if dev:
            print(f"deviation of runs: mean {np.mean(dev) / 1e3:.0f} kHz -> modulation index {2 * np.mean(dev) / SYMBOL_RATE:.3f} "
                  "(BLE: 0.45 to 0.55)")
    else:
        print("no packets found")
    return 0 if pk and good == len(pk) else 1


if __name__ == "__main__":
    sys.exit(main())
