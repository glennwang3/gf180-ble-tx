# Calibre DRC errors and their fixes (2026-12-19 and 2026-12-25)

The organizers have run Calibre on this chip twice. The team has no Calibre licence, so
[`calibre_checks.py`](../build/verification/calibre_checks.py) re-creates the reported rules in KLayout. **Calibre has not been run on the
current file.** The circuit never changed: the LVS netlists in `build/spice/` are the same throughout, and LVS matches them uniquely.

Results inside `E03`. The numbers of the first run come from its marker database, those of the second run from its totals and picture:

| Rule | First run, ad94b28 | Second run, c029088 | `calibre_checks.py`, ad94b28 / c029088 / **this file** |
|---|---|---|---|
| MIMTM.10 | 910 | 0 | 910 / 0 / **0** (on the plate's whole net: 1087 / 0 / **0**) |
| MSLOT.1_M1 | 1 | 0 | 1 / 0 / **0** |
| IO.1a1 | 1 | 0 | 1 / 0 / **0** |
| IO.1a2 | 1 | 0 | 1 / 0 / **0** |
| IO.1b | 24 | 0 | 15 (counted per PMOS) / 0 / **0** |
| MSLOT.9d_OptionB | 0 | 39 | 0 / 39 / **0** |
| IO.0_deck | not listed | 1 | – / 1 / **0** |

## Second Calibre run (2026-12-25)

The second run lists 236 results for the whole chip: 176 MIMTM.10, 47 MSLOT.9d_OptionB and 13 IO.0_deck. **40 of them are in `E03`.** The rest
are in other blocks, at the places of the first run's marker database: its 1086 MIMTM.10 were 910 in `E03` and 176 elsewhere, and all 8 of
its MSLOT.9d were elsewhere.

### MSLOT.9d_OptionB: 39 in `E03`

Metal5 may not end inside the MIM top plate (FuseTop, 75/0). The first fix caused these errors: to make room for the new
bottom-plate contacts it pulled Metal5 back by 0.3 µm along one edge of 39 of the 40 capacitors. The 40th kept its Metal5 and
was not reported.

Metal5 now reaches the FuseTop edge on every side of all 40, as it did in ad94b28, where Calibre reported none. The bottom-plate contacts
moved outwards: the Metal5 patch starts 0.60 µm from FuseTop, the Via4 0.64 µm, and the Metal4 plate ends at 1.30 µm. In the two
5 µm gaps between plate rows, the contacts of the lower and the upper row now alternate. The C1 row moved by another 0.14 µm and the regulator's
plates by another 0.16 µm. The capacitor sizes are unchanged.

### IO.0_deck: 1 in `E03`

The design manual (IO.0) asks for the layer `Latchup_MK` (137/5) exactly on diffusion that is wired directly to a pad. The PDK's
`asig_5p0`, `bi_t` and `in_c` pad cells do this on their own diodes. In `E03` only the PA on `ANT` is such a diffusion, and it had no marker. It has
one now. Its guard rings (IO.1, IO.2) were added on 2026-12-19.

**This one is a reading of the rule, not a reproduced result.** It fits the counts: the 13 results are the 13 diffusions that the first run
listed under IO.1a2 (5) and IO.3a2 (8), and the marked pad cells are not among them.

The organizers suggest an `io_secondary` cell for signals on analog pads. It is not used on `ANT`: its resistor (4 × 16 µm unsalicided poly,
about 80 Ω) would be in series with the 2.4 GHz output and the PA's 7–9 mA. `v_ctrl` already has 100 kΩ in series.

### Tests on this file

| Test | Result |
|---|---|
| DRC and antenna, October 2025 rules | 0 errors |
| DRC, current rules (`0df548b2`) | 0 layout errors, 0 antenna errors, 35 fill and density violations (the same as c029088) |
| LVS | Matches uniquely: 23,425 devices, 12,850 nets, no property errors, against unchanged netlists |
| Pad fit | 23 of 23 pins |
| `calibre_checks.py` with the pad cells | 0 in the block |
| Differences from c029088 | Only at the capacitor contacts and the PA marker |
| Extracted capacitance against c029088 | Signal nets within 0.25 fF, `vdd` and `vss` +9 fF |
| **Data transmission, TT/27** (same bits and settings as before) | **Pass** (2026-12-26). Modulation index 0.522 (limits 0.45 – 0.55), df2/df1 0.92 (limit 0.8), bits 01010011 all decoded, 2.4042 GHz, +2.19 dBm, second harmonic −24.7 dBc, prescaler divides by 33. c029088 in the same test: 0.522, 0.92, 2.4041 GHz, +2.19 dBm, −24.7 dBc |

**Not repeated on this file:** the data runs at the other three corners, lock, prescaler, power-up, Monte Carlo, DAC mismatch and pad to pad. They passed on
ad94b28 ([sign-off tests](signoff_tests.md)), which has the same circuit.

# First fix (2026-12-19, rechecked 2026-12-21)

The rest of this page was written for the first fix. "This file" and "the new file" there mean c029088 (md5 `e0ea7c68…`), and the counts of the first run
are those of the whole chip.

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

The picture marks the 910 Via3 of ad94b28 that touch a MIM bottom plate. `calibre_checks.py` also counts 177 that are only wired to
a plate, 160 of them in one array at about (642 – 666, 222) µm. None of those has its own marker. In this file no bottom plate is
wired to a Via3 except through Metal5, so both kinds are gone.

## What each rule checks, and the change

### MIMTM.10: MIM bottom plates

The Metal4 bottom plate of a MIM capacitor may only be contacted from above (Via4). Calibre reports every Via3 that touches a plate (910 in
ad94b28). `calibre_checks.py` is stricter: with the connectivity built only up to Metal4, it allows no Via3 on the plate's whole net (1087 in
ad94b28).

The PDK's KLayout deck only looks for Via3 under FuseTop, so it found nothing.

All 40 MIM capacitors were contacted from below. Each plate now goes Via4 → Metal5 patch → a separate Metal4 island at least
1.2 µm away → Via3 → the same Metal3 wire as before. The capacitor sizes are unchanged. To make room, the loop filter's C1 row moved up by
0.32 µm and the regulator's five plates moved by 0.16 µm.

### MSLOT.1: Metal1 wider than 30 µm

The Metal1 plate over the tracking DAC's 32 × 32 µm output capacitor was 31.0 × 32.9 µm. It now has a 2 × 27 µm opening. The plate's
contacts are along its top and bottom edges, so none were removed. The largest square that fits in Metal1 is now 21.3 µm.

### IO.1a1, IO.1a2, IO.1b: latch-up rules for diffusion on a pad

n+ diffusion wired directly to a pad needs a closed p+ ring (IO.1a1) and a closed n-well ring on `vdd` within 15 µm (IO.1a2). Every
PMOS within 15 µm needs its n-well tap within 2 µm (IO.1b). Only one device in the block is wired directly to a signal pad: the PA
transistor, whose drain is `ANT` (`v_ctrl` has 100 kΩ in series). It had neither ring, and 15 PMOS were within 15 µm.

- **IO.1a2 = 5:** one result is the PA. The marker database shows the other four in another block.
- **IO.1b = 24 is not reproduced either, but the picture shows what Calibre measures.** Marking the p+ source and drain strips within
  15 µm of the PA's drains (33 strips) gives the picture with 1 wrong pixel of 744. Measuring from the whole transistor, or to or from
  implant edges, leaves at least 7.

The PA moved by (−1.4, +13.95) µm, under the same `ANT` strap. It has a closed 0.6 µm p+ ring on `vss` and a closed n-well ring with
2 µm wide n+ on `vdd` (IO.2 asks for 2 µm). The transistor itself is the same. One substrate tap of the bias block was removed to make
room; its neighbours are 3 µm apart.

No PMOS is left within 15 µm, so the fix does not depend on Calibre's count. The nearest p+ diffusion is 15.2 µm from the drains, a margin
of 0.2 µm. Between implant edges it is 14.4 µm. That would fail if Calibre measured there, but the picture says it does not.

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

## Tests of the first fix (c029088)

| Test | Result |
|---|---|
| DRC, October 2025 rules | 0 errors |
| DRC, current rules (`0df548b2`) | 0 layout errors, 0 antenna errors. 35 fill and density violations, which the organizers' fill handles (36 before) |
| Antenna | 0 errors |
| LVS | Matches uniquely: 23,425 devices, 12,850 nets, no property errors, against unchanged netlists |
| Pad fit | 23 of 23 pins |
| Differences from ad94b28 (`build/layout/calfix/xor_cal.py`) | All inside the 12 intended areas |
| **Data transmission, TT/27** (`tx_cal.sh`, same bits and settings as `txR_tt27`) | **Pass.** Modulation index 0.522 (limits 0.45 – 0.55; [corrected](signoff_tests.md#3-data-transmission) from 0.516), df2/df1 0.92 (limit 0.8), bits 01010011 all decoded, +2.19 dBm, second harmonic −24.7 dBc, prescaler divides by 33. ad94b28 in the same test: 0.518, 0.91, +2.22 dBm, −24.7 dBc. The control voltage is fixed in this test, so the carrier shows the VCO's small shift: 2.4041 GHz (ad94b28: 2.4028 GHz). In the chip the PLL corrects it |
| RF, 400 ns, SS/50 and FF/−40 (`rf_cal.sh`) | Pass. SS/50: 2.4042 GHz, +0.38 dBm, second harmonic −31.3 dBc (ad94b28: 2.4029 GHz, +0.50 dBm, −31.2 dBc). FF/−40: 2.3981 GHz, +3.36 dBm, −21.2 dBc (ad94b28: 2.3970 GHz, +3.35 dBm, −21.3 dBc). The prescaler divides by 33 and the output follows the VCO in both |

**Not repeated on this file:** lock, prescaler, power-up, Monte Carlo, DAC mismatch, pad to pad, and the data runs at the other three
corners. They passed on ad94b28 ([sign-off tests](signoff_tests.md)).

## Recheck, 2026-12-21

A fresh download of this file (md5 `e0ea7c68…`) was checked again: the five rules more strictly, the rules of the design manual that the
KLayout decks do not contain, and two more tools. **Nothing in the block needs a change.** The extra checks used one-off scripts that are
not in this repository.

| Check | Result |
|---|---|
| DRC with both rule versions, antenna, LVS, salicide | Same results as [above](#tests-of-the-first-fix-c029088) |
| MIMTM.10: space around the bottom plates | The nearest Via3 is 1.28 µm away and the nearest other Metal4 1.2 µm. No Via3 touches the `CAP_MK` marker |
| MSLOT.1 on every metal | No 30 µm square fits in Metal1 – Metal4. In Metal5 one fits in 8 places (largest 31.85 µm). The same 8 are in ad94b28, and Calibre did not report them |
| The PA's guard rings (IO.1, IO.2) | Both are closed, and every edge of the transistor is within 3 µm of them. The n+ in the n-well ring is 2.00 µm wide, and contacts cover 13.9 % of it (IO.2: 2 µm, more than 5 %). The rings are in the same order as in the PDK's own pad cells |
| Latch-up: distance to the taps (LU.1 – LU.4) | Pass. Every p+ in an n-well is within 15 µm of its tap. 59 MOS capacitors are 15 – 34 µm from a substrate tap, and their limit is 50 µm. The only deep n-well holds the two Schottky diodes and no transistor |
| Schottky diodes (SK.1 – SK.17) | Pass |
| Changed shapes against ad94b28, where Calibre reported only the five rules: width, space, enclosure, area | Three dimensions are tighter than any of their kind in ad94b28, none of them near a limit: n-well to substrate tap 0.36 µm (DF.17: 0.12 µm), area enclosed by Pplus 65 µm² (PP.8b: 0.35 µm²), and a 1.19 µm² opening in Metal3 (no rule) |
| Circuit against ad94b28, extracted with the PDK's KLayout LVS deck ([corrected](#two-tools-that-report-errors-here)) | The same: 25,462 devices (before merging), 12,978 nets, all sizes equal |

### Two tools that report errors here

These messages come from the tools, not from the layout.

- **Magic DRC** (the PDK's tech file, full rules) gives 2,793 messages at the new bottom-plate contacts: 2,093 for MIMTM.3 and 700 for
  Via4 width. Magic wants 0.6 µm between these vias and FuseTop, but the manual asks for 0.4 µm (MIMTM.5). It also ignores Via4 inside
  `CAP_MK`. All 736 vias keep 0.4 µm, and every plate extends at least 0.6 µm beyond FuseTop (MIMTM.3). KLayout DRC reports neither.
  Magic's other 1,100 messages are for three rules (PP.8a, NP.8a, HRES.7) that it also reports on ad94b28.
- **KLayout LVS:** the PDK's deck drops every Via2 and Via3 under a MIM capacitor. That is wrong for MIM option B, where the capacitor is
  above Metal4. It shows the bottom plates of 7 capacitors as open (6 in ad94b28). With `via2_n_cap = via2` and `via3_n_cap = via3` in
  its `rule_decks/general_derivations.lvs`, all 40 are connected.

### What Calibre may still report

- **IO.1b:** one result in each `asig_5p0` pad cell. A PMOS there is within 15 µm of an ESD diode and more than 2 µm from its tap.

This would be inside the PDK's pad cells, outside the outline of `E03`.

## Repeat the checks

```sh
cd build/layout
python3 ev2fit.py ../gds/A01_topcell.gds                                    # block + PDK pad cells -> lm5/ev2fit.gds
python3 ../verification/calibre_checks.py ../gds/A01_topcell.gds lm5/ev2fit.gds
```

The layout edit is [`build/layout/calfix/eco_cal.py`](../build/layout/calfix/eco_cal.py). `export_cal.sh` runs LVS, the export and all
checks.
