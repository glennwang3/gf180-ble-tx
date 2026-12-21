# Calibre DRC errors and their fix (2026-12-19)

The organizers' Calibre run on `E03` (commit ad94b28, GDS md5 `8cf84dbb…`) reported five rules that the open KLayout decks do not
check, or check differently. The layout is changed for all five. The circuit is not changed: every LVS netlist in
`build/spice/` is the same as before, and LVS matches them uniquely.

**Calibre has not been run on the fixed file.** The team has no Calibre licence, so
[`calibre_checks.py`](../build/verification/calibre_checks.py) re-creates the five rules in KLayout. It was first matched to the
organizers' counts on the old file.

| Rule | Calibre, old file | `calibre_checks.py`, old file | `calibre_checks.py`, this file |
|---|---|---|---|
| MIMTM.10 | 1086 | 1087 | **0** |
| MSLOT.1_M1 | 1 | 1 (same place) | **0** |
| IO.1a1 | 1 | 1 | **0** |
| IO.1a2 | 5 | 1 (see below) | **0** |
| IO.1b | 24 | 15 in the block, 4 in the pad cells | **0** in the block, 4 in the pad cells |

## Where the errors were

![Calibre markers on the old layout and the same places in this file](img/calibre_error_locations.png)

The organizers' Calibre view shows `E03` flipped top to bottom, because their chip places the block mirrored. Flipped back, each of
its 12 red markers lands on a finding of [`calibre_checks.py`](../build/verification/calibre_checks.py) in ad94b28 (left). The same
places in this file (right) have none.

| Marker | What is there | Rule |
|---|---|---|
| 1 | Tracking DAC: the wide Metal1 plate and the 22 × 22 µm MIM capacitor | MSLOT.1, MIMTM.10 |
| 2 | The PA on `ANT`, the PMOS near it, and one small coupling capacitor | IO.1a1 / a2 / b, MIMTM.10 |
| 3, 8 | Loop filter C1 and C2 | MIMTM.10 |
| 4, 5 | Small coupling capacitors of the VCO and the RF chain | MIMTM.10 |
| 6, 7, 9, 10, 11 | The regulator's five capacitors | MIMTM.10 |
| 12 | The 100 pF decoupling capacitor | MIMTM.10 |

`calibre_checks.py` also counts 167 Via3 of ad94b28 that have no marker, most of them in one array at about (642 – 670, 222) µm. In this
file no MIM bottom plate connects to anything through Via3, so they are no longer on a plate's net either.

## What each rule checks, and the change

### MIMTM.10: MIM bottom plates

The Metal4 bottom plate of a MIM capacitor may only be contacted from above (Via4). Calibre appears to check the whole net: with the
connectivity built only up to Metal4, a net that holds a bottom plate may have no Via3 at all. That reading gives 1087 on the old
file. Counting only the Via3 on the plates gives 910. The PDK's KLayout deck only looks for Via3 under FuseTop, so it found nothing.

All 40 MIM capacitors were contacted from below. Each plate now goes Via4 → Metal5 patch → a separate Metal4 island at least
1.2 µm away → Via3 → the same Metal3 wire as before. The capacitor sizes are unchanged. To make room, the loop filter's C1 row moved up by
0.32 µm and the regulator's five plates moved by 0.16 µm.

### MSLOT.1: Metal1 wider than 30 µm

The Metal1 plate over the tracking DAC's 32 × 32 µm output capacitor was 31.0 × 32.9 µm. It now has a 2 × 27 µm opening. The plate's
contacts are along its top and bottom edges, so none were removed.

### IO.1a1, IO.1a2, IO.1b: latch-up rules for diffusion on a pad

n+ diffusion wired directly to a pad needs a closed p+ ring (IO.1a1) and a closed n-well ring on `vdd` within 15 µm (IO.1a2). Every
PMOS within 15 µm needs its n-well tap within 2 µm (IO.1b). Only one device in the block is wired directly to a signal pad: the PA
transistor, whose drain is `ANT` (`v_ctrl` has 100 kΩ in series). It had neither ring, and 15 PMOS were within 15 µm.

- **IO.1a2 = 5:** the `ANT` pad net has five n+ shapes, the PA and the four ESD diodes inside the `asig_5p0` cell. The diodes have
  their own rings.
- **IO.1b = 24:** how Calibre counts this was not reproduced. So the fix does not depend on the count: no PMOS is left within 15 µm.

The PA moved by (−1.4, +13.95) µm, under the same `ANT` strap. It has a closed 0.6 µm p+ ring on `vss` and a closed n-well ring with
2 µm wide n+ on `vdd` (IO.2 asks for 2 µm). The nearest PMOS is now 15.2 µm away. The transistor itself is the same. One substrate tap of
the bias block was removed to make room; its neighbours are 3 µm apart.

The organizers suggested the `io_secondary_5p0` cells for these errors. They were not used on `ANT`: their series resistor would carry
the PA's 7–9 mA and its 2.4 GHz output.

## Effect on the circuit

| Extracted | ad94b28 | This file |
|---|---|---|
| PA gate net `D1` | 20.3 fF | 24.1 fF |
| `ANT` net | 110.0 fF | 107.1 fF |
| Doubler nodes `DOUBLER_K` / `MIM_TOP` | 7.1 / 6.1 fF | 8.3 / 6.6 fF |
| Every other signal net of the RF partition | | within 1.3 fF |
| PA drain to the `ANT` pin / PA source to the `vss` pin (`solve5.py`) | 1.55 / 1.34 Ω | 1.47 / 1.33 Ω |
| Highest current in an `ANT` via at 7.7 mA (limit 0.18 mA) | 0.166 mA | 0.169 mA |

## Tests on this file

| Test | Result |
|---|---|
| DRC, October 2025 rules | 0 errors |
| DRC, current rules (`0df548b2`) | 0 layout errors, 0 antenna errors. 35 fill and density violations, which the organizers' fill handles (36 before) |
| Antenna | 0 errors |
| LVS | Matches uniquely: 23,425 devices, 12,850 nets, no property errors, against unchanged netlists |
| Pad fit | 23 of 23 pins |
| Differences from ad94b28 (`build/layout/calfix/xor_cal.py`) | All inside the 12 intended areas |
| **Data transmission, TT/27** (`tx_cal.sh`, same bits and settings as `txR_tt27`) | **Pass.** Modulation index 0.516 (limits 0.45 – 0.55), df2/df1 0.92 (limit 0.8), bits 01010011 all decoded, +2.19 dBm, second harmonic −24.7 dBc, prescaler divides by 33. ad94b28 in the same test: 0.528, 0.90, +2.22 dBm, −24.7 dBc. The control voltage is fixed in this test, so the carrier shows the VCO's small shift: 2.4041 GHz (ad94b28: 2.4028 GHz). In the chip the PLL corrects it |
| RF, 400 ns, SS/50 and FF/−40 (`rf_cal.sh`) | Pass. SS/50: 2.4042 GHz, +0.38 dBm, second harmonic −31.3 dBc (ad94b28: 2.4029 GHz, +0.50 dBm, −31.2 dBc). FF/−40: 2.3981 GHz, +3.36 dBm, −21.2 dBc (ad94b28: 2.3970 GHz, +3.35 dBm, −21.3 dBc). The prescaler divides by 33 and the output follows the VCO in both |

**Not repeated on this file:** lock, prescaler, power-up, Monte Carlo, DAC mismatch, pad to pad, and the data runs at the other three
corners. They passed on ad94b28 ([sign-off tests](signoff_tests.md)).

## Repeat the checks

```sh
cd build/layout
python3 ev2fit.py ../gds/A01_topcell.gds                                    # block + PDK pad cells -> lm5/ev2fit.gds
python3 ../verification/calibre_checks.py ../gds/A01_topcell.gds lm5/ev2fit.gds
```

The layout edit is [`build/layout/calfix/eco_cal.py`](../build/layout/calfix/eco_cal.py). `export_cal.sh` runs LVS, the export and all
checks.
