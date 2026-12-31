# ble_tx_uart: the version in the chip

`E03_ble_tx_uart` in `build/gds/A01_topcell.gds` is the 270 × 300 µm layout of 2026-11-18 (commit 75747e5). [`tapeout/ble_tx_uart/`](../../../tapeout/ble_tx_uart)
now holds a later version, which is **not** in the chip. The files here belong to the version in the chip:

| File | What |
|---|---|
| `ble_tx_uart.nl.v` | Gate-level netlist from place and route: 4,072 standard cells, the same cells as in the GDS |
| `rtl/` | The RTL it was made from (`digital/rtl/` in 75747e5) |

Everything else of this version (GDS, LEF, DEF, timing models, parasitics) is in the git history: `git show 75747e5:tapeout/ble_tx_uart/README.md`.
[`build/spice/digital.sh`](../../spice/digital.sh) turns the netlist into `build/spice/macros/E03_ble_tx_uart.spice`.
