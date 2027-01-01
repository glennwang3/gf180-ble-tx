# E03 integration notes

For the people who integrate Chip 13. The chip file is `build/gds/A01_topcell.gds`, top cell `E03`. Details are in
[`build/README.md`](../build/README.md), and the check results are in [`signoff_record.md`](signoff_record.md).

## Needs action

1. **The block is `EV2`** (changed on 2026-12-03 to follow the organizers' DEF template and floorplan): 1005 × 605 µm,
   lower-left corner at chip (965, 1980) µm, pads N07–N14 in `info.yaml` order. The organizers' tools pick `EV2` for
   this PR boundary automatically, and every pin sits on its pad terminal, so no hand routing is needed. Earlier
   versions drawn for the v9 floorplan (`CV7`, `v_ctrl` strapped to N06) are superseded.
2. **LVS needs a magic tech fix for the two Schottky diodes** ([below](#lvs-schottky-diodes)). With the PDK's own tech file
   (open_pdks 7b70722e), LVS fails on these diodes only. In your own scripts (`extra_be_checks`) this holds since 2026-12-30, because
   `lvs_config.json` now flattens the prescaler's tap cells. If you cannot change the tech file, add `sc_diode` to `LVS_IGNORE`:
   everything else then matches uniquely, but the two diodes are not checked.

3. **Please rerun the Calibre DRC.** The layout was changed on 2026-12-25 for the 40 results your second run had in this block
   (39 MSLOT.9d_OptionB, 1 IO.0_deck). The pins, the frame and the circuit are the same ([what changed](calibre_drc.md#second-calibre-run-2026-12-25)).
   The 176 MIMTM.10 of that run are in other blocks: E03 has none.
   On 2026-12-30 the two zero-area shapes in `E03_32_33_Complete_Prescaler` were removed, the rest of the file was cleaned up, and 14 strips
   of substrate taps were tied to `vss` ([all changes](calibre_drc.md#recheck-and-clean-up-2026-12-30)). **Generate the fill again:** a new Metal3 wire crosses old
   fill squares.
   On 2026-12-31 a few devices in the VCO, the RF chain and the tuning voltage cell were [changed](extraction_correction.md#what-changed-in-the-layout), because the capacitances in the simulations had been wrong.
   The metal that the file of 2026-12-30 had around the VCO ring is gone. Since 2027-01-01 part of the
   blocks have their own supply wires (Metal5), and the VCO's regulator is changed and has a new block of capacitors ([why](vco_supply.md)). **Please use only the current file** (md5 `1e0ba2cf6d82377103f2d90a335635c8`): with any earlier one the chip sends too much noise to be received. It carries the marker `PMNDMY` (152/5) over the VCO and the RF chain; please keep it, so that no fill is placed there.
   If IO.0_deck still marks the PA on `ANT`, please tell us before adding an `io_secondary` cell there. Its 80 Ω resistor would be in
   series with the antenna and the PA's 7–9 mA.

## Pins

All pins are on the block's top edge (y = 605 µm), on Metal2, directly on the pad cells' terminals. x is the pin centre
in block coordinates; add 965 for chip coordinates.

| Pad | Cell | Pin (x in µm) |
|---|---|---|
| N07 | `dvss` | `vss` (6 terminals, 16.36–88.64) |
| N08 | `in_c` | `reset_n` (118.95), `reset_n_PD` (179.48), `reset_n_PU` (183.84) |
| N09 | `in_s` | `clk` (218.95), `clk_PD` (279.48), `clk_PU` (283.85) |
| N10 | `bi_t` | `clk_fdbk_IN` (318.95), `_OE` (319.68), `_OUT` (320.41), `_SL` (321.14), `_IE` (378.43), `_PD` (379.48), `_PDRV1` (381.99), `_PDRV0` (382.70), `_PU` (383.85), `_CS` (386.45) |
| N11 | `asig_5p0` | `v_ctrl` (8 terminals, 430.34–474.66) |
| N12 | `in_c` | `Tx` (518.95), `Tx_PD` (579.48), `Tx_PU` (583.84) |
| N13 | `asig_5p0` | `ANT` (8 terminals, 630.34–674.66) |
| N14 | `dvdd` | `vdd` (6 terminals, 716.36–788.64) |

Each input's PD and PU pins are about 60 and 65 µm from its signal pin, because that is where the pad cell has them. The
block drives every pad control input. Nothing inside the block needs any other connection. `build/layout/ev2fit.py`
places the PDK pad cells above the block and checks that each of the 23 pins joins its own pad and nothing else.

## LVS: netlists

Since 2026-12-31 all netlists in `build/spice/` are schematics, and each block can be used on its own ([where each one comes from](../build/spice/README.md)).
Before that, seven of the 18 blocks had netlists extracted from their own layouts. The digital blocks are now netlists of the PDK's standard cells, so LVS also reads
`gf180mcu_fd_sc_mcu7t5v0.spice`. Your `extra_be_checks` scripts do that by themselves; `lvs_config.json` did not change.

## LVS: Schottky diodes

The VCO has two `sc_diode` devices. The stock `gf180mcuD.tech` (open_pdks 7b70722e) extracts them as six fragments. Netgen
merges those into three devices, one with an unconnected anode. LVS then finds one device and one net too many (23,429 devices against 23,428,
12,851 nets against 12,850), and the top-level pins do not match either. Every other device count is the same.

[`schottky_import.patch`](../build/layout/lm5/tech/schottky_import.patch) changes four places in the stock file. The
result is exactly `build/layout/lm5/tech/gf180mcuD_sk.tech`. With it, LVS matches uniquely, with no property errors.
Newer PDK releases have not been tried. To see both results:

```sh
STEPS=lvs scripts/verify_e03.sh out                    # with the patch: matches
LVS_TECH=stock STEPS=lvs scripts/verify_e03.sh out     # stock tech: fails on the diodes
```

## Magic DRC and KLayout LVS: false errors

Both tools report errors that are not in the layout:

- **Magic DRC** gives a few thousand messages from six rules ([what they are](calibre_drc.md#klayout-and-magic-drc-2026-12-26)).
- **The PDK's KLayout LVS deck** shows 7 MIM capacitors as open. It needs two lines changed ([why](calibre_drc.md#two-tools-that-report-errors-here)).

## Power and current

| Pin | Expected average current | Pad rating |
|---|---|---|
| `vdd` (3.3 V) | 6–7 mA on channel 37. 14 mA was used as the worst case | 60 mA |
| `vss` | up to 26 mA as the worst case (`vdd` and PA current together) | 60 mA |
| `ANT` (from an external 1.5 V choke) | 7–9.4 mA on channel 37, highest at FF/−40. **12–13 mA when the VCO is off at FF/−40** | **10 mA** |

- **`ANT` can exceed its pad's 10 mA rating when the VCO is off.** Do not leave the 1.5 V supply on in that state.
- `ANT` also passes some on-chip metal limits; see "Still over the limit" in
  [`build/README.md`](../build/README.md#power-ground-and-pa-wiring).
- Bond wires on `vss` and `vdd` reduce the output power. Keep them short, and use several on `vss`.

## Fill and layout data

- **The block contains no fill.** The full-chip fill scripts keep 2 µm away from drawn metal on the same layer and on the
  layers directly above and below. The effect of fill on `ANT` and the VCO has not been simulated.
- There are no dummy layers, and nothing is drawn outside the block. There is one PR boundary shape on 0/0, directly in
  the top cell. The layout is hierarchical (230 cells), with one top cell and no undefined or empty cells.
- Each netlist in `lvs_config.json` defines its cells once.

## After integration

Run DRC, antenna, density and LVS on the whole chip.
