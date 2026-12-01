# E03 integration notes

For the people who integrate Chip 13. The chip file is `build/gds/A01_topcell.gds`, top cell `E03`. Details are in
[`build/README.md`](../build/README.md), and the check results are in [`signoff_record.md`](signoff_record.md).

## Needs action

1. **The block is `CV7`, not `EV2`.** E03 is drawn for the Chip 13 padring floorplan v9: 705 × 1110 µm, lower-left corner at
   chip (965, 1475) µm, with pads N07–N13 and `v_ctrl` on N06. `blocks.data` has no `CV7`, and the public floorplan
   (`floorplan-chipathon2026.json`, 2026-11-30) still places E03 as `EV2` (1005 × 605 µm, pads N07–N14). In `EV2`,
   `v_ctrl`, `Tx`, `ANT` and `vdd` would be on the wrong pads, and the block would not fit.
2. **`v_ctrl` needs a strap** from the block's top-left corner to pad N06, drawn by hand ([below](#v_ctrl-strap)).
3. **LVS needs a magic tech fix for the two Schottky diodes** ([below](#lvs-schottky-diodes)). With the PDK's own tech file
   (open_pdks 7b70722e), LVS fails on these diodes only.

## Block-table entry

These follow the rules in `block_data.py` and `ChatGPT_spec.md` (branch `agent/project-padframe-makefile`, commit bdabf48).
They were checked by hand, not with the integration tools. Columns are separated by tabs.

| | Option A | Option B |
|---|---|---|
| Blocks | `CV7` | `CV7` |
| Pin order | `N07-N10,N06-N06,N11-N13` | `N06-N13` |
| Placement | `965, 1475` | `965, 1475` |
| Pin count | 8 | 8 |
| width / height / Area | 705 / 1110 / 782,550 | 705 / 1110 / 782,550 |
| `info.yaml` | as it is now | `v_ctrl` moved to the first place |
| Break cell west of the project | between N06 and N07 | between N05 and N06 |
| N06's supply rails | not E03's | E03's `vdd` / `vss` |

- The PR boundary is exactly 705 × 1110 µm, so the tools would pick `CV7` automatically.
- Both options put every signal on its v9 pad.
- **With option A, check N06's ESD rails.** A13 uses W12–N03, so its break is between N03 and N04. N04–N06 would then
  be a section with no `dvdd` pad, and the `DVDD` rail of N06 (`v_ctrl`) would float.
- **Option B avoids that**, but it changes `info.yaml`, so the DEF has to be generated again. Agree on it with the
  team first.
- A13 does not use N04–N06 (14 of its 17 pads are used), but the `v_ctrl` strap crosses the top edge of its area.

## Pins

All pins are on the block's top edge (y = 1110 µm), on Metal2, directly on the pad cells' terminals. x is the pin centre
in block coordinates; add 965 for chip coordinates.

| Pad | Cell | Pin (x in µm) |
|---|---|---|
| N06 | `asig_5p0` | `v_ctrl` (1.5): 3 × 3 µm in the block's top-left corner, joined by the strap |
| N07 | `dvss` | `vss` (6 terminals, 16.36–88.64) |
| N08 | `in_c` | `reset_n` (118.95), `reset_n_PD` (179.48), `reset_n_PU` (183.84) |
| N09 | `in_s` | `clk` (218.95), `clk_PD` (279.48), `clk_PU` (283.85) |
| N10 | `bi_t` | `clk_fdbk_IN`, `_OUT`, `_OE`, `_IE`, `_PU`, `_PD`, `_CS`, `_SL`, `_PDRV0`, `_PDRV1` ([positions](../build/README.md#pins-on-the-frames-top-edge-y--1110-µm-x-from-its-west-edge)) |
| N11 | `in_c` | `Tx` (418.95), `Tx_PD` (479.48), `Tx_PU` (483.85) |
| N12 | `asig_5p0` | `ANT` (8 terminals, 530.34–574.66) |
| N13 | `dvdd` | `vdd` (6 terminals, 616.36–688.64) |

Each input's PD and PU pins are about 60 and 65 µm from its signal pin, because that is where the pad cell has them. The
block drives every pad control input. Nothing inside the block needs any other connection.

### `v_ctrl` strap

Two Metal2 rectangles, in chip µm:

- (937.12, 2582.5) to (939.66, 2586.0)
- (937.12, 2582.5) to (968.0, 2584.5)

`build/layout/padfit.py` tests this with the PDK pad cells: without the strap `v_ctrl` is open, and with it `v_ctrl`
connects to N06 and nothing else.

## LVS: Schottky diodes

The VCO has two `sc_diode` devices. The stock `gf180mcuD.tech` (open_pdks 7b70722e) extracts them as six fragments. Netgen
merges those into three devices, one with an unconnected anode. LVS then finds 23,376 devices against 23,375 and
12,826 nets against 12,825, and the top-level pins do not match either. Every other device count is the same.

[`schottky_import.patch`](../build/layout/lm5/tech/schottky_import.patch) changes four places in the stock file. The
result is exactly `build/layout/lm5/tech/gf180mcuD_sk.tech`. With it, LVS matches uniquely, with no property errors.
Newer PDK releases have not been tried. To see both results:

```sh
STEPS=lvs scripts/verify_e03.sh out                    # with the patch: matches
LVS_TECH=stock STEPS=lvs scripts/verify_e03.sh out     # stock tech: fails on the diodes
```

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
  the top cell. The layout is hierarchical (236 cells), with one top cell and no undefined cells.
- One empty cell, `E03_pfet$1`, comes from the prescaler layout. It has no shapes.
- Each netlist in `lvs_config.json` defines its cells once.

## After integration

Run DRC, antenna, density and LVS on the whole chip. Check that `v_ctrl` connects only to N06, and that nothing else
crosses the `v_ctrl` strap.
