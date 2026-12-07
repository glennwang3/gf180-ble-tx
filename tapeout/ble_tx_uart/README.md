# ble_tx_uart layout

The signed-off layout of `ble_tx_uart`: the BLE advertising modulator (`ble_tx`)
with its one-pin UART front end (`ble_uart`), on gf180mcuD,
`gf180mcu_fd_sc_mcu7t5v0`, 5 metal layers, 3.3 V supply. The RTL is the
clock-gated design V3 (`power_exp/SUMMARY.md`), without the V7 debug UART. This is
a block for the chip's top level, not a full chip: it has no pad ring and no metal
fill.

| | |
|---|---|
| Die | 285 x 300 um (85,500 um2) |
| Standard cells | 69,408 um2, 90.7% utilisation (2,677 cells, 426 sequential cells, 44 clock gates) |
| Supply, corners | 3.3 V: tt_025C_3v30, ss_125C_3v00, ff_n40C_3v60, each with nom/min/max RC (9 corners) |
| Clock | 8 MHz (`clk`, 125 ns) |
| Power | 127 uW average at one packet per 100 ms (131 uW at 20 ms); 0.305 mW while transmitting, 0.126 mW idle, 0.155 mW while loading over `uart_rx`; about 2.1 uW at 100 ms if the clock is stopped between packets |
| Setup / hold slack, worst of 9 corners | +95.2 ns (max_ss_125C_3v00) / +0.296 ns (min_ff_n40C_3v60) |
| GDS sha256 (first 16) | `b47d6ba0a220f456` |

Slack per corner (ns):

| corner | setup nom / min / max RC | hold nom / min / max RC |
|---|---|---|
| tt_025C_3v30 | 107.4 / 107.5 / 107.3 | 0.734 / 0.697 / 0.780 |
| ss_125C_3v00 | 96.4 / 97.3 / 95.2 | 1.661 / 1.595 / 1.737 |
| ff_n40C_3v60 | 109.6 / 109.7 / 109.5 | 0.320 / 0.296 / 0.349 |

Power is OpenSTA at tt_025C_3v30 on the final netlist with the nominal SPEF and
switching activity from a gate-level VCD of that netlist (`power_exp/power/`): a
39-byte PDU loaded over `uart_rx` (458 us), the packet (389 us), then idle. Idle is
almost all of the average.

## Pins

| Pin | Dir | |
|---|---|---|
| `clk` | in | 8 MHz clock |
| `rst_n` | in | reset, active low |
| `uart_rx` | in | 8N1 serial from the controller at clk/8 (1 Mbaud): the only controller connection |
| `fine_code[7:0]` | out | signed Gaussian-filtered frequency code, one per clock (to the analog modulation input) |
| `code_valid` | out | high while `fine_code` belongs to a packet |
| `air_bit` | out | the raw bit on air (test) |
| `sym_strobe` | out | first clock of each 1 us symbol (test) |
| `VDD`, `VSS` | power | 3.3 V |

These are the same ports as the 270 um 5 V layout in the E03 chip (75747e5), but
the pin positions on the block edge are different (LEF): `fine_code` and `clk` are on
the east edge in Metal3, `uart_rx` on the north edge at x = 199.6 um. A top level
built for the 270 um block needs its routes to this block redone.

There is no `busy` pin. A packet's air time is fixed by its length: once the start
byte has been sent, the controller waits `(10 + len) x 8 + 10` us, or 400 us for any
packet, before loading the next PDU (`digital/README.md`). The UART commands
`11xx_xxe0` (debug UART) do nothing here.

## Where it came from

- RTL: `digital/rtl/ble_uart.v`, `ble_tx.v`, `ble_gauss_lut.v` = `power_exp/v3/rtl`
  (V3, commit be0a732).
- Flow: `digital/agent`, design `designs/ble_tx_uart`, whose `config.yaml` is the
  3.3 V V3 recipe at 285 um. Lay it out again with

  ```sh
  cd digital/agent
  PD_NO_FIX_BUFFER=1 ./venv/bin/python -m pd.baseline --design designs/ble_tx_uart
  ```

  The recipe: weak 1x cells (`buf_1`, `nor3_1`, `nor4_1`) excluded, repair after
  global routing on, detailed placement may move cells 300 um vertically, hold
  margin 0.25 ns. 280 um left 9 slow-corner slew violations (`power_exp/SUMMARY.md`).
- Signoff fix passes upsized 12 drivers in 3 passes (`upsized_drivers.txt`).
- The same files, with the power reports, are in `power_exp/layout_v3_285/`.

## What it passed

- Foundry KLayout DRC deck (`libs.tech/klayout/tech/drc`, variant D, 63 rule tables,
  front and back end): 0 (`power_exp/layout_v3_285/klayout_drc.txt`). The `mslot`
  table crashes on a known deck bug. Magic DRC 0, routing DRC 0, antenna 0.
- Netgen LVS 0; KLayout vs Magic GDS XOR 0.
- Setup and hold: 0 violations at all 9 corners. Max slew (3 ns at every corner),
  capacitance and fanout: 0 at every corner. IR drop 0.06 mV worst.
- `metrics.json` lists 2 `timing__drv__floating__nets` from the repair step after
  placement, and 10 unannotated nets per corner: the outputs of the clock tree's
  `clkload` dummy cells, unused by design.
- On `nl/ble_tx_uart.nl.v` with unit delay: `digital/test/test_ble_tx_uart.py`
  (9 tests) and the 2 clock-stop/restart tests (`power_exp/tune/test_clock_stop.py`).
  No SDF gate-level run was made for this layout.

## Files

| Folder | |
|---|---|
| `gds/` | the layout |
| `def/`, `lef/` | placement and routing; abstract for the top level |
| `lib/` | timing models at the 9 corners (3v30 / 3v00 / 3v60) |
| `nl/` | netlist (`.nl.v`), black-box header (`.vh`) |
| `sdc/` | constraints |
| `spef/` | parasitics, nominal corner |
| `spice/` | extracted netlist used for LVS |
| `metrics.json` | every signoff figure |
| `upsized_drivers.txt` | the signoff fix passes' changes |

## V7 (with the debug UART)

V7 is V3 plus the debug UART output `dbg_tx` (330 x 300 um, 140 uW at 100 ms, clean
at all 9 corners). It was this folder's design from 2026-11-25 (d24378d) until it was
replaced by V3. Its layout is in `power_exp/layout_v7_330/`, its RTL in
`power_exp/v7/rtl`, and its SDF, power-pin netlist and render are in git at d24378d.
