#!/usr/bin/env python3
"""Advertising data that puts a fixed bit pattern on air AFTER the chip's whitening (test plan T10).

    python test/t10_payloads.py [--channel 37]

BLE modulation tests use 11110000 (full deviation) and 10101010 (single bits).  The chip whitens every bit of the
header, address, data and CRC, so the 31 bytes of advertising data here are the pattern XOR the whitening sequence of
this channel: on air all 248 data bits are the pattern.  Header, address and CRC stay normal.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model"))
from ble_adv import adv_nonconn_pdu, air_bits, bits_to_bytes, whiten_bits  # noqa: E402

DATA_BYTES = 31
DATA_START = (2 + 6) * 8                               # whitened bits before the data: header (2 bytes) + address (6)
AIR_START = 40 + DATA_START                            # + preamble and access address, which are not whitened


def pattern_data(pattern, channel=37):
    """31 bytes of advertising data that are `pattern` (repeated, first bit first) on air"""
    if not pattern or set(pattern) - {"0", "1"}:
        raise ValueError("the pattern must be a string of 0 and 1")
    n = DATA_BYTES * 8
    want = [int(pattern[i % len(pattern)]) for i in range(n)]
    white = whiten_bits([0] * (DATA_START + n), channel)[DATA_START:]      # the whitening sequence itself
    return bits_to_bytes([a ^ b for a, b in zip(want, white)])


def check(pattern, channel=37, address=bytes.fromhex("C0FFEE000001")):
    """True if the packet's data bits on air are the pattern"""
    pdu = adv_nonconn_pdu(address, pattern_data(pattern, channel))
    air = air_bits(pdu, channel)[AIR_START: AIR_START + DATA_BYTES * 8]
    return air == [int(pattern[i % len(pattern)]) for i in range(DATA_BYTES * 8)]


def main(argv=None):
    p = argparse.ArgumentParser(description="Advertising data for the BLE modulation tests")
    p.add_argument("--channel", type=int, default=37)
    a = p.parse_args(argv)
    good = True
    for pat in ("11110000", "10101010"):
        ok = check(pat, a.channel)
        good &= ok
        print(f"{pat} on channel {a.channel}: data {pattern_data(pat, a.channel).hex()}  "
              f"({'on air: 248 of 248 bits right' if ok else 'WRONG'})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
