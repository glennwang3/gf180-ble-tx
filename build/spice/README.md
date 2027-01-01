# Netlists of E03

These are schematic netlists: they describe the circuit as designed, and none of them is extracted from the layout. They are the source for LVS
([`lvs_config.json`](../../lvs_config.json) lists them), and each block can be used on its own.

`E03_lvs.spice` connects the 19 blocks in `macros/`. Every block has the name of its GDS cell.

| Blocks (`macros/E03_….spice`) | Where the netlist comes from |
|---|---|
| `32_33_Complete_Prescaler` | Xschem sheet [`32_33_Prescaler.sch`](../../analog/pll_blocks/schematics/32_33_Prescaler.sch), with the final sizes |
| `Charge_Pump_FE` | Xschem sheet [`Charge_Pump_FE.sch`](../../analog/pll_blocks/schematics/Charge_Pump_FE.sch), with the final sizes |
| `Differential_VCO_LC` | Xschem sheet [`Differential_Ring_Oscillator_DAC_MOSCAP.sch`](../../analog/pll_blocks/schematics/Differential_Ring_Oscillator_DAC_MOSCAP.sch) and its sub-sheets, with the final sizes and the later circuit changes (listed in the file) |
| `TS_PFD` | Exported from the Xschem sheets of its flip-flops ([`phase_detector/cells/`](../../analog/pll_blocks/phase_detector/cells)), plus its gates |
| `ble_feedback_divider`, `e03_glue_a`, `e03_glue_b`, `ble_tx_uart` | Gate-level netlists from place and route, converted by [`digital.sh`](digital.sh) and [`nl2spice.py`](nl2spice.py). Each file names its Verilog netlist and its RTL |
| `RF_CHAIN_PA`, `VCO_REG_L`, `PLL_BIAS`, `PLL_LF_L10`, `TRKDAC`, `TRKSEN`, `DACR4`, `VTN4`, `VCR`, `DECAP_100P`, `REG_CAPS` | Written by the scripts that draw these blocks (`build/layout/`). `VCO_REG_L` and `REG_CAPS` belong together: the regulator needs its three capacitors, connected at `REF` and `FB` |

The transistor sizes in the Xschem sheets are older than the chip. The sizes in these files are the ones in the chip.

## Use a block on its own

- **Models:** `design.ngspice` and `sm141064.ngspice` of the PDK, with `ngbehavior=hsa` in `.spiceinit`.
- **Digital blocks** also need the PDK's cell netlists, `libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice`.
- **Junction areas** (`ad`, `as`, `pd`, `ps`) are left out except in `TS_PFD`, because they belong to the layout. Without them and without the wiring, fast
  circuits run too fast: the VCO reaches 2.2 GHz here with a 2.0 V supply, about twice the frequency it has in the chip.
- **Examples:** [`test_blocks.py`](test_blocks.py) tests seven blocks. It runs in the IIC-OSIC-TOOLS container in about a minute:
  `python3 build/spice/test_blocks.py /tmp/blocks`.

| Test (typical models, 27 °C, 3.3 V) | Result |
|---|---|
| Prescaler at 1.2 GHz | Divides by 32 with `MC` low and by 33 with `MC` high |
| Charge pump, 20 µA bias | +20.08 µA and −20.11 µA at 1.65 V, no current when off |
| VCO | Starts; `RF_DRV1` has twice the frequency of `CORE_CLK` |
| Phase detector, feedback 2 ns late / early | Asks the charge pump for 2.03 ns up / 1.99 ns down |
| Feedback divider with channel setting 17 | N = 1201, which is 2402 MHz (channel 37) |
| `glue_a` | Reference = clock / 8. Code 100 gives the ladder 127 − 100 = 27 |
| `glue_b` | Takes the feedback from the divider or from the `clk_fdbk` pin, as strapped at reset. Channel setting 17 |

## LVS

| Check of `build/gds/A01_topcell.gds` (md5 `1e0ba2cf…`) | Result |
|---|---|
| `scripts/verify_e03.sh`, flat | Matches uniquely: 23,428 devices, 12,850 nets, no property errors |
| [The organizers' LVS scripts](../../docs/reproduce.md#the-organizers-lvs-scripts), cell by cell | Matches uniquely, exit code 0 |
| Six mistakes planted in the netlists (on the file of 2026-12-31): a wrong gate, a wrong width, a reversed varactor, crossed ring inputs, a wrong channel bit, a wrong switch gate | All six are found |

**Until 2026-12-30, seven of these files were extractions of the blocks' own layouts:** the prescaler, the charge pump, the VCO and the four digital blocks. LVS
compared these blocks with themselves, so it could not have found an error inside them. It does now, and it finds none. The layout did not change.

The prescaler, the charge pump and the VCO also have shorter port lists now, because nodes that are only used inside a block are no longer ports.
