# Bench test tools

Scripts for the [test plan](../docs/test_plan.md). They use the golden model in [`model/`](../model) for the packet
format. `model/test_bringup_tools.py` tests them, and the CI runs it with the model tests (`cd model && pytest -q`).

| Script | Used in | What it does |
|---|---|---|
| `send_packet.py` | T8, T10 | Sends BLE advertising packets to the chip's `Tx` pin over a USB-serial adapter (1 Mbaud, 8N1). Needs `pyserial`. `--dry-run` prints the bytes without a port |
| `sdr_decode.py` | T8, T10 | Finds the packets in an SDR recording, checks the CRC and contents, and measures carrier offset, deviation and drift. Needs only `numpy` |
| `t10_payloads.py` | T10 | Advertising data that puts `11110000` or `10101010` on air **after** whitening |

```sh
pip install numpy pyserial
python test/send_packet.py --port COM5 --count 1000              # T8: "GF180-BLE"
python test/send_packet.py --port COM5 --pattern 11110000        # T10: full deviation
python test/sdr_decode.py capture.cf32 --rate 8e6 --pdu <hex>    # the PDU printed by send_packet.py
```

`sdr_decode.py` reads raw IQ files: `cf32` (GNU Radio, default), `cs16` or `cu8`. The recording must be centred near
2402 MHz, at 4 Msample/s or more (8 recommended). It has been tested on simulated signals only, not on a recording
from a real SDR: first check it on a known BLE transmitter. Its measurements are for comparing chips. They are not a
certified BLE RF-PHY test.

Put results in [`results/`](results/README.md).
