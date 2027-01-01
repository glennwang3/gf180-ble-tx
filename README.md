# gf180-ble-tx

A transmit-only Bluetooth Low Energy (1M PHY, 2.4 GHz GFSK) beacon on the
GF180MCU open PDK, built with open-source tools.

The chip sends legacy advertising packets that a phone BLE scanner can see.
An integer-N PLL generates the carrier. A 1 MHz reference drives a phase
detector, charge pump and RC loop filter. A differential VCO runs at half the
RF frequency, and a ×2 doubler brings its output to 2.402–2.480 GHz. A 32/33
prescaler and an integer-N divider close the feedback loop. A 6-bit `CFG` word
selects the BLE channel. The digital block receives packets over a 1 Mbaud
UART and produces a signed GFSK modulation word for the DAC.

The tapeout top cell, `E03` (Chipathon 2026 team E03), is in [build/](build/README.md)
as `build/gds/A01_topcell.gds`, on **gf180mcuD** with the shuttle's 5-metal stack (MIM-B on Metal4/Metal5). It is
the 1005 × 605 µm block `EV2` of the organizers' padframe template (pads N07–N14), with eight pins. It holds the PLL with the low-cap Schottky-doubler VCO,
the VCO supply regulator, on-chip bias, the loop filter, the on-chip 1 MHz reference and channel select, the VTUNE
DAC, an RF buffer chain with the PA device, and the UART/modulator. The PLL block layouts are in
[analog/pll_blocks/](analog/pll_blocks/README.md). See [docs/plan.md](docs/plan.md) for the original project plan.

## Tapeout documents

| Document | Contents |
|---|---|
| [docs/signoff_record.md](docs/signoff_record.md) | Checksums, versions, check results, device list and open items. **E03 is not signed off yet** |
| [docs/signoff_tests.md](docs/signoff_tests.md) | Every sign-off test (layout, PLL and RF, data transmission, DAC mismatch, pad to pad, supply current), the layout it ran on and its result |
| [docs/plots/](docs/plots/README.md) | Plots as PNG and PDF: data transmission, prescaler and divider, VCO, phase detector and charge pump, PLL cold start, DAC and the chip layout. Also the earlier GLayout VCO designs |
| [docs/vco_supply.md](docs/vco_supply.md) | The last change of the layout (2027-01-01): supply wires and noise of the VCO's regulator, with the tests |
| [docs/integration_notes.md](docs/integration_notes.md) | For the Chip 13 integrator: block `EV2`, pads, the LVS fix and currents |
| [docs/reproduce.md](docs/reproduce.md) | How to repeat the chip checks from a clone (`scripts/verify_e03.sh`) |
| [docs/test_plan.md](docs/test_plan.md) | Chip test plan. Its tools are in [test/](test/README.md) |
| [docs/pa_tank.md](docs/pa_tank.md) | Board network for `ANT`: off-chip tank and 7th-order Chebyshev harmonic filter, with the checks on the real PA |
| [build/README.md](build/README.md) | Design, pins, results and known issues |
| `info.yaml`, `lvs_config.json` | Submission files |

## Layout

| Folder     | Contents |
|------------|----------|
| `model/`   | Python golden model: packet build, CRC24, whitening, GFSK trajectory, decode |
| `em/`      | Empty. Planned for inductor and passive EM models |
| `analog/`  | xschem schematics, ngspice/Xyce testbenches, layouts for DCO, PA, dividers |
| `digital/` | Verilog modulator and UART; cocotb tests; synthesis, timing and LibreLane config |
| `analog/pll_blocks/` | Current PLL block layouts, extracted netlists and Xschem sheets |
| `build/`   | `E03` tapeout integration: GDS, [schematic netlists](build/spice/README.md) of all blocks, build and export scripts, verification, post-PEX sims |
| `tapeout/` | Place-and-route results of the UART / modulator block, a later version than [the one in the chip](build/macros/ble_tx_uart/README.md). The chip's tapeout files are in `build/` |
| `test/`    | Bench tools for the test plan, and the test results |
| `docs/`    | Sign-off record, integration notes, test plan and project plan |
| `scripts/` | `verify_e03.sh` (chip checks) and the CI result check |
| `board/`   | Empty. The test board has not been designed yet |

## PLL analog blocks (`analog/pll_blocks/`)

This folder holds the current layouts and schematics for the PLL blocks. Each
block has a GDS and an extracted SPICE netlist. Details are in
[analog/pll_blocks/README.md](analog/pll_blocks/README.md).

| Folder | Block | Contents | Footprint |
|---|---|---|---:|
| [`vco/`](analog/pll_blocks/vco) | Differential VCO, RF doubler and feedback buffer | Routed GDS, full-RC PEX | 41 × 30.175 µm |
| [`prescaler/`](analog/pll_blocks/prescaler) | 32/33 dual-modulus prescaler | GDS, capacitance extraction | 33.195 × 21.74 µm |
| [`integer_n_divider/`](analog/pll_blocks/integer_n_divider) | Integer-N feedback divider (digital, place-and-route) | GDS, LEF, DEF, RTL, routed Verilog, extracted SPICE, BLE channel table | 51.84 × 63.04 µm |
| [`phase_detector/`](analog/pll_blocks/phase_detector) | Tri-state phase-frequency detector (`TS_PFD`, the one in the chip) | GDS (5-metal, as placed), LVS netlist, cell layouts and Xschem sheets in `cells/` | 67 × 26 µm |
| [`charge_pump/`](analog/pll_blocks/charge_pump) | Charge pump | GDS, capacitance extraction | 9.42 × 10.76 µm |
| [`schematics/`](analog/pll_blocks/schematics) | Xschem sheets and symbols | Block sheets, standard-cell models, legacy `PLL.sch` | — |

- **VCO:** main DRC and LVS passed. The extracted VCO runs at 1.3072 GHz, and the doubler output is 2.6148 GHz.
- **Schematics:** open the sheets with Xschem, using the GF180MCU D symbol libraries and `schematics/` as the working directory. Device sizes in the schematics can differ from the extracted layouts.
- **Legacy sheet:** `PLL.sch` shows an earlier ring-oscillator and fractional-N architecture. The routed differential VCO and integer-N divider above replace it.

## Top-level integration (`build/`)

`build/gds/A01_topcell.gds` (top cell `E03`) integrates:

- the low-cap Schottky-doubler VCO;
- a graded self-biased buffer chain and the 50 µm class-C PA device;
- the A01 prescaler, divider and charge pump;
- a three-state TSPC PFD with frequency detection (`TS_PFD`, Centurelli et al., Fig. 4);
- the 3.3 V VCO supply regulator (VDD_VCO = 1.40 V + 0.65·VCTRL);
- a bias block;
- a stacked loop filter (440 kΩ, 143.6 pF, C1 10 pF);
- the on-chip glue: the 1 MHz reference (`clk` / 8), the channel word (BLE channel 37), the VTUNE DAC and the pad
  control ties;
- the BLE UART/modulator.

- **Process:** gf180mcuD, five metals (Metal1..Metal5, 11 kÅ top metal), MIM-B between Metal4 and Metal5, KLayout DRC
  variant D. There is no MetalTop or Via5.
- **Frame:** a 0/0 layer rectangle covers (0, 0)..(1005, 605) µm (`EV2`). Every pin on N07–N14 sits on its pad cell's
  Metal2 terminal. All other cells carry the `E03_` prefix.
- **Pins:** the `info.yaml` pins (`vdd`, `vss`, `reset_n`, `clk`, `clk_fdbk`, `v_ctrl`, `Tx`, `ANT`) and the pad
  control ties, all on the top edge. `v_ctrl` carries VTUNE through 100 kΩ. `clk_fdbk` selects the phase
  detector's feedback when `reset_n` rises: low or open = the on-chip divider (the pin then outputs the 1 MHz
  divider clock), held high = the pin itself drives the feedback input.
- **Checks:** DRC (variant D) finds no layout or antenna errors with the October 2025 rules or with the newest ones
  (`b3eb7dd8`, 2026-12-15), and Magic DRC shows no real errors. Fill and density are left to the organizers. With this repository's magic tech file, LVS against the schematic netlists in [`build/spice/`](build/spice/README.md) matches uniquely (23,428 devices, 12,850 nets). The PDK's
  own file does not read the two Schottky diodes correctly ([details](docs/integration_notes.md#lvs-schottky-diodes)). The root [`lvs_config.json`](lvs_config.json) points at `build/gds/A01_topcell.gds`.
- **Calibre DRC:** the organizers' second run (on c029088) left 40 results in this block, from two rules. The layout is changed for both, and our
  look-alike checks find nothing left. Calibre has not been run on the current file yet ([docs/calibre_drc.md](docs/calibre_drc.md)).
- **Sign-off simulations:** **the post-layout results before 2026-12-31 are not valid** ([docs/extraction_correction.md](docs/extraction_correction.md)). With the right capacitances, RF output,
  data transmission, prescaler range, power-up, PLL lock, DAC mismatch and RF mismatch passed at all four corners on the file of 2026-12-31. That file still had too much noise on the VCO's supply. On
  2027-01-01 the supply wires and the VCO's regulator were changed ([docs/vco_supply.md](docs/vco_supply.md)). RF output was repeated and passes: +0.1 dBm (SS/50) to
  +3.5 dBm (FF/−40) into 100 Ω. Power-up and PLL lock were repeated and pass at all four corners. Data transmission and pad to pad have not been repeated on the new file.
- **After PEX (earlier layouts):** BLE channel 37 is reached at TT/27 (+3.7 dBm), FF/−40 (+0.2 dBm), TT/125 (+3.8 dBm) and SS/85
  (+3.3 dBm). A pins-only DC run of the whole extracted chip gives VTUNE 1.20 V. With the on-chip 1 MHz reference
  the TT loop locks onto channel 37 without lost cycles, within 3.2 MHz at 160 µs (±50 kHz projected at ~365 µs),
  in both the original layout and the `clk_fdbk`-strap layout.
- **Open:** the tuning margin is small at both ends (SS/85 needs VDD_VCO 25 mV under the regulator ceiling, FF/−40
  settles at VCTRL 0.645 V on an earlier layout, below the ~0.7 V where the regulator buffer starts to turn off). The harmonics need an off-chip low-pass filter.
  Details are in [build/README.md](build/README.md).

Earlier integrations on a six-metal stack (superseded): commits a347b34, ac855a7, f8b50d8 and b418248.

## Golden model

```sh
cd model
pip install -r requirements.txt
python ble_adv.py      # build and decode a "GF180-BLE" advertisement
pytest -q
```

## Tools

IIC-OSIC-TOOLS container with the `gf180mcuD` PDK, xschem, ngspice, Xyce,
KLayout, Magic, Netgen, OpenEMS, LibreLane, cocotb, Icarus Verilog.

## License

Apache-2.0
