#!/usr/bin/env python3
"""Send BLE advertising packets to the chip's Tx pin (test plan T8, T10).

    python test/send_packet.py --port COM5 [--count 1000] [--name GF180-BLE | --data HEX | --pattern 11110000|10101010]
    python test/send_packet.py --dry-run ...         prints the bytes, no serial port needed

Each packet is three UART bursts at 1 Mbaud, 8N1: 0x00 + PDU (written from address 0), 0x40 | channel, 0x81 (send).
The chip starts a new command after 20 bit times of idle line, so there is a pause after every burst.
Needs pyserial unless --dry-run is used.  The packet format comes from the golden model (model/ble_adv.py).
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
sys.path.insert(0, HERE)
from ble_adv import adv_nonconn_pdu, complete_local_name  # noqa: E402

ADDRESS = bytes.fromhex("C0FFEE000001")                # random static address (its two top bits are 1)
BAUD = 1_000_000
PAUSE = 0.002                                          # s between bursts (at least 20 us)


def make_pdu(name=None, data=None, pattern=None, channel=37):
    if pattern:
        from t10_payloads import pattern_data
        data = pattern_data(pattern, channel)
    if data is None:
        data = bytes([2, 0x01, 0x06]) + complete_local_name(name or "GF180-BLE")
    if len(data) > 31:
        raise ValueError("advertising data is at most 31 bytes")
    return adv_nonconn_pdu(ADDRESS, data)


def bursts(pdu, channel=37):
    """the three UART bursts that send one packet"""
    if not 0 <= channel < 64:
        raise ValueError("channel")
    return [bytes([0x00]) + pdu, bytes([0x40 | channel]), bytes([0x81])]


def main(argv=None):
    p = argparse.ArgumentParser(description="Send BLE advertising packets to the chip's Tx pin")
    p.add_argument("--port", help="serial port wired to the Tx pin, e.g. COM5 or /dev/ttyUSB0")
    p.add_argument("--count", type=int, default=1000)
    p.add_argument("--gap", type=float, default=0.1, help="pause between packets in s (default 0.1)")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--name", help="advertise this name (default GF180-BLE)")
    g.add_argument("--data", help="advertising data in hex, 0 to 31 bytes")
    g.add_argument("--pattern", choices=("11110000", "10101010"), help="T10: this pattern on air after whitening")
    p.add_argument("--dry-run", action="store_true", help="print the bytes and stop")
    a = p.parse_args(argv)
    pdu = make_pdu(a.name, bytes.fromhex(a.data) if a.data is not None else None, a.pattern)
    b = bursts(pdu)
    print(f"PDU ({len(pdu)} bytes): {pdu.hex()}")
    for x in b:
        print("burst:", x.hex(" "))
    if a.dry_run:
        return 0
    if not a.port:
        p.error("--port is needed (or use --dry-run)")
    import serial                                      # pyserial
    with serial.Serial(a.port, BAUD) as s:
        for i in range(a.count):
            for x in b:
                s.write(x)
                s.flush()
                time.sleep(PAUSE)
            time.sleep(a.gap)
            if (i + 1) % 100 == 0:
                print(f"{i + 1} packets sent", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
