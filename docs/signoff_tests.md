# E03 sign-off tests

Every sign-off test that has been run on E03: what it checks, which layout it ran on, its result and its limit. The
chip file is [`build/gds/A01_topcell.gds`](../build/gds/A01_topcell.gds), md5 `1e0ba2cf6d82377103f2d90a335635c8`.
The checksums, tool versions and open items are in the [sign-off record](signoff_record.md).

**All post-layout results on this page were simulated with wrong capacitances and do not count for the submitted file**
([what was wrong, what changed, what has been repeated](extraction_correction.md); the [last change](vco_supply.md) is newer). They are kept for reference. The layout checks in section 1 are not affected.

Corners: TT/27 °C, FF/−40 °C, TT/50 °C and SS/50 °C. Supplies: `vdd` 3.3 V, PA from 1.5 V through the choke on
`ANT`. Channel: BLE channel 37 (2402 MHz).

**The submitted file has a new supply for the VCO since 2027-01-01** ([what changed and what was tested](vco_supply.md)). It also has the Calibre DRC fixes of 2026-12-19 and 2026-12-25 ([what changed and what was tested](calibre_drc.md)).
On 2026-12-30 the file was [cleaned up](calibre_drc.md#recheck-and-clean-up-2026-12-30) and 14 strips of substrate taps were tied to `vss`. Sections 2 – 6 ran on the
layout before the fixes, ad94b28, which has the same circuit.

## Summary

**Submitted file:**

| Area | Result |
|---|---|
| [Layout checks](#1-layout-checks) (DRC, antenna, LVS, pad fit, salicide, connectivity) | **Pass** on the submitted file |
| [Calibre DRC errors of the organizers' run](calibre_drc.md) | Two runs so far. The layout is changed for every rule they reported in this block, and our look-alike checks find nothing left; **Calibre has not been run on the current file** |
| [Submitted file](vco_supply.md#tests-on-this-file) | RF output **passes** at all four corners. **Power-up and PLL lock are still running** |
| [Simulations with the right capacitances](extraction_correction.md#tests-on-89f8fb5) ([plots](plots/README.md)), on 89f8fb5 | RF output, data transmission (index 0.49 – 0.51, every bit right), prescaler range, power-up, PLL lock from a cold start, DAC mismatch (190 of 190 chips) and RF mismatch (40 of 40) **pass** at all four corners |
| [Digital](#7-digital) (GitHub Actions, static timing at 3.3 V) | **Pass** |

**Older layouts, simulated with wrong capacitances** (for reference only):

| Area | Result |
|---|---|
| [PLL and RF](#2-pll-and-rf) (channel search, prescaler, cold-start lock, RF, power-up, Monte Carlo, DC point) | **Pass** at all four corners, on ad94b28 |
| [Supply range, DC point at 3.0 and 3.6 V](#2-pll-and-rf) (full chip, from the pins) | **SS/50 at 3.0 V cannot reach channel 37**: VDD_VCO reaches 2.79 V of the 2.93 V needed; about 3.15 V of `vdd` is enough. The other corners have ≥ 0.43 V to spare |
| [Full chip from the pins only, 6 µs start-up](#2-pll-and-rf) | **Pass** at all four corners, on ad94b28: biases, regulator, VCO, reference and divider start by themselves |
| [Data transmission, full RF transient](#3-data-transmission) | **Pass** at all four corners, on ad94b28 (index 0.492 – 0.520) |
| [Modulation index from the extracted DAC](#3-data-transmission) | **Pass** at all four corners (0.483 – 0.518) |
| [DAC mismatch Monte Carlo](#4-dac-mismatch-monte-carlo) | 258 of 260 dies pass, 0 bit errors. Two TT/27 dies reach index 0.5517 / 0.5515 |
| [Pad to pad, TT/27](#5-pad-to-pad-tt27) | **Pass**: the whole packet from the pins, 1024 of 1024 codes, 128 of 128 bits, CRC correct; packet start and end decoded at `ANT` |
| [Supply current](#6-supply-current) | **Pass**: at most 7.34 mA on `vdd` and 15.8 mA on `vss` (limit 60 mA each). `ANT` uses 88 % of its 10 mA |

**E03 is not signed off yet.** [Section 8](#8-not-done-failed-or-open) lists what failed, what was not run and what
is still open.

## Which layout each test ran on

| Layout | What it is | Tests on it |
|---|---|---|
| c029088 (first Calibre fix, 2026-12-19) | ad94b28 with the MIM contacts, one Metal1 plate and the PA's position and guard rings changed. Same circuit | One TT/27 data run and two RF runs ([results](calibre_drc.md#tests-of-the-first-fix-c029088)) |
| a70d889 (second Calibre fix, 2026-12-25) | c029088 with Metal5 over every MIM top plate and a marker layer on the PA. Same circuit | One TT/27 data run ([result](calibre_drc.md#second-calibre-run-2026-12-25)) |
| a652886 (2026-12-30) | a70d889 without two shapes that had no area. Same masks | Layout checks |
| 6f4cb78 (2026-12-30) | a652886 with the file [cleaned up](calibre_drc.md#recheck-and-clean-up-2026-12-30) and 14 strips of substrate taps tied to `vss`. **Misses its specification with the right wiring capacitance** | Layout checks |
| d0cd1e3 (2026-12-30) | 6f4cb78 with metal around the VCO ring, a wider RF driver and shorter feedback resistors in the RF chain. **Its VCO is [too slow](extraction_correction.md#what-it-did-to-the-chip); do not use it** | Layout checks, RF runs that lacked two junctions |
| **Submitted file** (2027-01-01) | 6c7ca60 with eight [Metal3 strips](calibre_drc.md#metal3-strips-wider-than-30-µm) in `E03_REG_CAPS` made 0.6 µm narrower, and a [wider gap](calibre_drc.md#space-next-to-wide-metal5) in the UART's Metal5. Same circuit | Layout checks (section 1) |
| 6c7ca60 (2027-01-01) | 89f8fb5 with [separate supply wires and a quieter regulator](vco_supply.md). **Do not use this file:** the eight strips are wider than 30 µm | [noise, supply current and RF output](vco_supply.md#tests-on-this-file). Power-up and lock are still running |
| 89f8fb5 (2026-12-31) | 6f4cb78 with the [changes for the right capacitances](extraction_correction.md#what-changed-in-the-layout): higher tuning voltage, a wider RF driver, wider first stages and shorter feedback resistors in the RF chain | Layout checks, [RF, data, prescaler, power-up, lock, DAC mismatch, RF mismatch and supply range at four corners](extraction_correction.md#tests-on-89f8fb5) |
| ad94b28, md5 `8cf84dbb…` (DAC mismatch fix) | `EV2` frame; `E03_DACR4` / `E03_VTN4` with segmented resistors | Every test in sections 2 – 6 |
| a93fc7e | `EV2` frame, tracking DAC with `E03_DACR2` / `E03_VTN` | None (layout checks only, repeated here) |
| 23bd0ec | v9 frame (`CV7`), tracking DAC with `E03_DACR2` / `E03_VTN` | The first PLL, RF and data runs (run letter T), kept for comparison |

The last three have the same circuit below the pin band:

- **a93fc7e:** only the pin band, the supply straps and the `ANT` strap were redrawn for the `EV2` pads.
- **ad94b28:** compared with a93fc7e shape by shape (`build/layout/trk/xor_res4.py`). Only two areas differ, and both
  lie inside `E03_DACR4` and `E03_VTN4`. Their resistors have the same values and the same corner behaviour.

The PLL, RF and data tests were repeated on ad94b28, with its `EV2` supply and `ANT` wiring
(`build/sim/signoff/so_res4.sh`, run letter R, finished 2026-12-07).

## 1. Layout checks

On the submitted file, except the rows that name another layout. `scripts/verify_e03.sh` repeats the first four rows.

| Check | Result | Status |
|---|---|---|
| DRC, KLayout variant D, October 2025 rules | 0 errors | Pass |
| Antenna, October 2025 rules | 0 errors | Pass |
| LVS, Magic + Netgen, our tech file (`gf180mcuD_sk.tech`) | Circuits match uniquely, 23,428 devices, 12,850 nets, no property errors | Pass |
| Salicide shorts (`buttedchk.py`) | No n+ / p+ diffusion shorted; the check's five control layouts give the right answers | Pass |
| DRC and antenna, newest rules (`gf180mcu_fd_pv` `b3eb7dd8`, 2026-12-15) and `0df548b2`, all rule decks | The same with both: 0 layout and 0 antenna errors. 33 fill and density violations (26 DCF.1a, one each of DCF.1b, M1.4–M5.4, MT.3). The control layouts' planted errors are all found | Pass |
| Magic DRC (8.3.636, full rules) | Six rules reported, none of them an error in the drawn layout ([details](calibre_drc.md#klayout-and-magic-drc-2026-12-26)). The control layout's two planted errors are found | Pass |
| Density (whole-chip rules) | Not met by the block alone; the organizers add fill | Organizers |
| LVS with the PDK's own Magic tech file | Fails on the two Schottky diodes only: one device too many ([why](integration_notes.md#lvs-schottky-diodes)) | Open |
| Pad fit with the PDK pad cells (`ev2fit.py`) | 23 of 23 pins join their own pad; no opens or shorts | Pass |
| DRC of the block with its pad cells | 609 violations, all CUP.3 inside the PDK pad cells | Organizers |
| Blocks on their own (`PLL_C5`) | DRC 0, LVS unique | Pass |
| Differences of 89f8fb5 from ad94b28 (`calfix/xor_cal.py`) | All inside the 12 areas of the Calibre fixes, the 14 substrate ties and the areas of the [changes for the right capacitances](extraction_correction.md#what-changed-in-the-layout) | Pass |
| The organizers' Calibre rules (`calibre_checks.py`) | 0 in the block; 40 findings on c029088, as in Calibre | Pass here, Calibre not rerun |
| Raw file: shapes without area or drawn twice, points off the 5 nm grid, empty labels and cells (`calibre_checks.py`) | Nothing left ([clean-up](calibre_drc.md#recheck-and-clean-up-2026-12-30)) | Pass |
| Organizers' project audit and project DRC options | No errors, 0 violations ([details](calibre_drc.md#recheck-and-clean-up-2026-12-30)) | Pass |
| Organizers' LVS scripts ([how to run](reproduce.md#the-organizers-lvs-scripts)) | Circuits match uniquely with our tech file; with the PDK's own only the two Schottky diodes differ | Pass / open |
| Second implementation of the design rules; dimensions against c029088 | 172 values within the limits; nothing tighter than what Calibre accepted, except one Via4 that is within its limit ([details](calibre_drc.md#recheck-and-clean-up-2026-12-30)) | Pass |
| Substrate taps and n-well taps joined by metal | All 2,240 substrate taps on `vss`; the taps of each n-well on one net | Pass |
| Latch-up (LU.1 – LU.4) and Schottky (SK.1 – SK.17) rules, own scripts | 0 violations ([details](calibre_drc.md#recheck-2026-12-21)) | Pass |
| Circuit of 6f4cb78 against ad94b28, extracted with the PDK's KLayout LVS deck ([corrected](calibre_drc.md#two-tools-that-report-errors-here)) | The same: 25,462 devices (before merging), 12,978 nets, all sizes equal | Pass |
| Only the DAC cells changed (`xor_res4.py`, ad94b28 against a93fc7e) | 2 areas differ, both inside `E03_DACR4` / `E03_VTN4` | Pass |
| Connectivity of 89f8fb5 (`build/verification/audit/erc2.py` on a flat extraction) | All 23 pins connect to circuitry, and every pad-control output is driven. No undriven gate, no net with only one connection, no node without a DC path to a supply or pin, no floating well. Nine gates are tied straight to `vdd` or `vss` as drawn (three in the charge pump) | Pass |
| Same-name labels of 89f8fb5 (`ext_unique.sh`, Magic `extract unique`) | The netlist is identical to the plain extraction, so no two wires are joined only by their name | Pass |
| Simulation netlist against ad94b28 (`lvs2.sh`) | The full-chip netlist of the pins-only simulations matches: 23,425 devices, 12,850 nets, all 23 pins on the right nets (5 under other names, such as `ANT` = `PA_DRAIN`). Netgen reports a pin mismatch only because that netlist brings out 52 internal nodes as probe ports | Pass |

## 2. PLL and RF

On ad94b28 (`build/sim/signoff/so_res4.sh`, run letter R; the log is `so_res4_results.txt`). These use extracted
partitions:

- **RF:** VCO, regulator, bias, prescaler, driver chain, PA and VTUNE node, with 1.2 nH bond wires.
- **Loop:** every MOS capacitor with the PDK's C(V).
- **Full chip:** used for the DC points and the pins-only transient.

The limits are the same as for the 791335c sign-off and the 23bd0ec runs.

| Test | What passes | FF/−40 | TT/27 | TT/50 | SS/50 |
|---|---|---|---|---|---|
| Channel-37 search (`tune37_trk.py`) | converges on channel 37 | VCTRL 0.6415 V (VDD_VCO 1.803 V) | 1.4890 V (2.335 V) | 1.5800 V (2.396 V) | 2.3775 V (2.928 V) |
| Prescaler over the VCO range (`bars2c.py`, `pmap2.py`) | divides by 33 over the range | 1.60 – 3.20 V | 1.65 – 3.20 V | 1.67 – 3.20 V | 1.63 – 3.19 V |
| Cold-start lock (`lock.py`) | locks with no lost cycles | 2.401925 GHz at 590 µs | 2.401964 GHz at 1190 µs | 2.401970 GHz at 1190 µs | 2.401980 GHz at 1490 µs |
| RF, 400 ns (`bars.py`) | ÷33, output follows the VCO | 2.3970 GHz, +3.4 dBm, H2 −21.3 dBc | 2.4172 GHz, +2.0 dBm, H2 −25.0 dBc | 2.4189 GHz, +1.8 dBm, H2 −25.5 dBc | 2.4029 GHz, +0.5 dBm, H2 −31.2 dBc |
| Power-up, 3 µs (`bars3.py`) | output follows the VCO at the end | follows (VDD_VCO dips to 0.90 V at 1.53 µs, recovers to 1.802 V) | follows | follows | follows |
| Monte Carlo, 10 seeds (`mcR_*`) | every seed follows the VCO | 10 / 10 | 10 / 10 | 10 / 10 | 10 / 10 |
| DC point, full chip from the pins (`chip_tb.py`) | expected levels | VTUNE 1.2114 V | VTUNE 1.2008 V | VTUNE 1.1993 V | VTUNE 1.1976 V |
| DC point at `vdd` 3.0 / 3.6 V, full chip from the pins (`chip5/dcv_run.sh`) | VDD_VCO can reach the channel-37 value | 2.79 / 3.39 V (needs 1.80) | 2.81 / 3.40 V (needs 2.33) | 2.83 / 3.42 V (needs 2.40) | **2.79** / 3.37 V (needs 2.93) |
| Full chip from the pins only, 6 µs (`chip5/pins_run.sh`, clock follows `vdd`) | biases, regulator, VCO and divider start by themselves | Starts (VDD_VCO 1.70 V, VTUNE 1.21 V; clock at a fixed 3.3 V) | Starts (1.71 V, 1.20 V) | Starts (1.69 V, 1.20 V) | Starts (1.76 V, 1.20 V) |

All four corners pass every finished row at 3.3 V.

- **Lock:** every corner locks within 75 kHz of 2402 MHz.
- **RF runs:** they hold VCTRL at the search value, so their frequency is that of the held voltage, not of the lock.
- **Against 23bd0ec:** the same VCTRL at every corner. The RF frequencies agree within 1.7 MHz, power within 0.1 dB.
- **Monte Carlo SS/50, seed 5:** the first attempt's DC operating point did not converge. It was rerun with ngspice
  `abstol` 1e-10 instead of 1e-12 (`rerun_mc_abstol.sh`) and follows the VCO.
- **Supply range:** the regulator's output stops about 0.21 V below `vdd`. SS/50 needs 2.93 V for channel 37, so it
  needs `vdd` ≥ about 3.15 V. That figure is estimated from the 0.21 V, not simulated at 3.15 V. Supplies other than 3.3 V
  are characterization in the [test plan](test_plan.md) (T11). At 3.6 V the full chip draws at most 17.1 mA in this DC
  point (FF/−40, VCO supply at its highest).

**What the partition runs drive.**

- **TAIL_BIAS and CP_IBIAS:** no run drives them.
  - TAIL_BIAS is 0.70 × `vdd` from a resistor divider: 2.31 V at 3.3 V.
  - CP_IBIAS comes from a PMOS mirror referenced to an on-chip resistor.
  - Both are made inside the RF partition and the full chip.
  - There is no bandgap, so both scale with `vdd`.
- **RF partition:**
  - VCTRL is held at a fixed value.
  - DAC_M is driven through 1 kΩ.
  - The prescaler mode MC is held high.
  - Two start-up aids: a 1.5 ns current preload on VDD_VCO and start voltages on the VCO ring.
- **Lock runs:** use a behavioural VCO and divider, made from the transistor-level runs.
- **Pins only:** only the DC points and the 6 µs full-chip transient are driven from the pins alone.

A transistor-level lock of the whole chip (250 – 1,400 µs at a 2.4 GHz VCO) is not feasible in ngspice.

**Limits of the pins-only transient.**

- **No wire resistance:** the full-chip netlist has the extracted capacitances (15,822) but no wire resistance. Its VCO
  runs 15 – 30 % fast. So this run checks start-up, biases, reset, the clock path and the PFD and charge-pump polarity. It
  does not check the channel-37 frequency or lock; the RC partition runs above do.
- **Solver settings checked:** the RF partition at the pins-only settings (25 ps step, `reltol` 1e-3,
  `sim/bars/bars_numtest.py`) gives 2.3945 GHz at FF/−40, against 2.3970 GHz at the sign-off settings (−0.1 %).
- **Full chip with wire resistance:** extracted (`chip5/chip_rc/ext_rc.sh`; 151,390 resistors). It runs at
  about 150 s per simulated ns, so 6 µs would take about 10 days. It was stopped at 8.4 ns.
- **Clock pin during the supply ramp:** with the 8 MHz clock at a fixed 3.3 V, the clock pin sits above the ramping `vdd`
  (0.25 V above at 924 ns). The TT/27, TT/50 and SS/50 runs stopped there with "timestep too small" (924 / 930 ns). With
  the clock's high level following `vdd`, as from an oscillator on the same supply (`CLKTRK=1`), all three run to the end.
  On the board, a clock that is present before `vdd` drives current into the clock pad's protection diode to `vdd`.

**Results of the pins-only transient** (supply ramp of 1 µs, `reset_n` held low until 2 µs, finished 2026-12-08):

- **Biases:** TAIL_BIAS follows 0.70 × `vdd` from the start. CP_IBIAS forms at about 1.4 V of `vdd`.
- **VCO:** it starts by itself.
- **Reference and divider:** the 1 MHz reference starts at 2.41 µs, and the divider runs at every corner. The loop then raises VCTRL at TT/27, TT/50 and SS/50. At FF/−40 it stays
  at 0 V, because the VCO of this netlist runs too fast there (see the limits above).
- **VDD_VCO overshoot:**
  - In these runs every node starts at 0 V, including the regulator's 15 pF compensation capacitor. VDD_VCO follows `vdd`
    and is still 3.23 V at 1.5 µs at FF/−40, with VCTRL at 0 V.
  - So the VCO runs at about 5.8 GHz, and the prescaler keeps counting.
  - The PA draws about 11 mA through `ANT` during this time.
- **Lock runs, for comparison:** `vdd` ramps over 10 µs, and VDD_VCO is 1.71 V at VCTRL 0 V when the ramp ends.

## 3. Data transmission

**Full RF transient, 8 bits** (`tx_trk.py`, ad94b28, run letter R). The extracted DAC partition drives the RF partition, and
the output is FM-demodulated at the RF pin. Limits: index 0.45 – 0.55, df2/df1 ≥ 0.8, all bits decoded.

Each run starts at a VCTRL that puts the carrier on 2.402 GHz. A 1.5 µs check run (`chkR_*`) found that VCTRL, as the lock
would.

| Corner | Run | Index | df2/df1 | Carrier | Bits | Status |
|---|---|---|---|---|---|---|
| FF/−40 | `txR_ff-40` | 0.492 | 0.91 | 2.40230 GHz | 01010011 decoded | **Pass** |
| TT/27 | `txR_tt27` | 0.518 | 0.91 | 2.40278 GHz | 01010011 decoded | **Pass** |
| TT/50 | `txR_tt50` | 0.515 | 0.92 | 2.40252 GHz | 01010011 decoded | **Pass** |
| SS/50 | `txR_ss50` | 0.520 | 0.91 | 2.40214 GHz | 01010011 decoded | **Pass** |

**The index values were corrected on 2026-12-26, and no result changed between pass and fail.** The demodulator used until then band-passed the output with an FFT, which
wraps around at the end of the record. The last 125 ns slot came out up to about 130 kHz wrong, and the drift fit carried that into the index. `fmdemod.py`
now takes the frequency from the zero crossings (`slotfreq.py`). The same waveforms give:

| Run | Index before | Index now |
|---|---|---|
| `txR_ff-40`, `txR_tt27`, `txR_tt50`, `txR_ss50` (ad94b28) | 0.496, 0.528, 0.515, 0.525 | 0.492, 0.518, 0.515, 0.520 |
| `txC_tt27` (c029088) | 0.516 | 0.522 |
| `txD_tt27` (a70d889) | 0.533 | 0.522 |
| 23bd0ec: SS/50, TT/27, TT/50 off channel | 0.502, 0.521, 0.562 | 0.494, 0.517, 0.572 |
| 791335c: FF/−40, SS/50 | 0.597, 0.366 | 0.592, 0.370 |
| Pad to pad, bits 118–127 (ad94b28) | 0.527 | 0.533 |

The DAC checks below and the Monte Carlo use an RF gain from the 791335c runs at FF/−40 and SS/50. The correction changes that gain by about 0.1 %, so they were not redone.

**The earlier runs on 23bd0ec (run letter T):**

- **Passed:** SS/50 (0.494) and TT/27 (0.517).
- **FF/−40:** stopped at 275 ns. Two DAC_M points were 0.4 ps apart; `tx_trk.py` now keeps them at least 5 ps apart.
- **TT/50:** stopped by a host reboot. Its off-channel run, at 2.4211 GHz, failed with index 0.572.

![SS/50 data run on 23bd0ec](img/tx_ss50_plot.png)

**Modulation index from the extracted DAC of ad94b28** (`trkpex.py`, a post-layout check, not a full RF run):

- **What it simulates:** the same 8-bit data drive the extracted DAC partition (`E03_TRKDAC`, `E03_TRKSEN`, `E03_DACR4`,
  `E03_VTN4` and routing), with VDD_VCO held at each corner's channel-37 value.
- **How the index is calculated:** DAC_M(t) times the RF gain at DAC_M, using the same demodulation as the data runs.
- **RF gain:** the FF/−40 and SS/50 values come from data runs. The TT values are estimates, marked rough.

| Corner | Index | df2/df1 | Bits | Status |
|---|---|---|---|---|
| FF/−40 | 0.483 | 0.92 | decoded | Pass |
| TT/27 | 0.518 (rough; 0.505 with the alternative gain) | 0.92 | decoded | Pass |
| TT/50 | 0.516 (rough; 0.503) | 0.92 | decoded | Pass |
| SS/50 | 0.510 | 0.92 | decoded | Pass |

## 4. DAC mismatch Monte Carlo

ad94b28's extracted DAC (`dacmm.py`, `dacmm_eval.py`). Every resistor and transistor gets mismatch.

- **Transistors:** the PDK's own mismatch model.
- **Poly resistors:** the PDK has no mismatch model for `ppolyf_u_1k`, so 6 %·µm is assumed. That is pessimistic; the
  PDK's chart gives about 2.1 %·µm for `ppolyf_u`.

Each die is checked for:

- the index on the data run and on BLE's 11110000 pattern (both 0.45 – 0.55);
- df2/df1 ≥ 0.8;
- df2 ≥ 185 kHz;
- 0 errors in 4000 random bits.

| Corner | Dies | Pass | Gain spread (σ) | Index range (data run) | Bit errors |
|---|---|---|---|---|---|
| FF/−40 | 100 | 100 | 1.8 % | 0.463 – 0.506 | 0 |
| SS/50 | 30 | 30 | 2.0 % | 0.489 – 0.534 | 0 |
| TT/27 | 100 | **98** | 1.8 % | 0.497 – 0.544 | 0 |
| TT/50 | 30 | 30 | 2.0 % | 0.495 – 0.541 | 0 |

- **The two TT/27 failures:** dies 8 and 85 reach 0.5517 and 0.5515 on the 11110000 pattern, against the limit of 0.55.
  Both pass on the data run, and their bits are correct.
- **Expected yield** (normal fit, worst corner TT/27): 99.5 % at 6 %·µm and about 100 % at 3 %·µm or better.
- **Before the resistor fix:** the gain spread was 2.9 – 3.1 % and 253 of 260 dies passed (100 dies at FF/−40 and SS/50, 30 at TT/27 and TT/50).

![DAC mismatch](img/dac_mismatch_gain_res4.png)

## 5. Pad to pad, TT/27

ad94b28, driven only from its pins. The run has two parts:

- **Part 1** (`p2p_dig.py`, `p2p_check.py`) covers the digital side and the DAC:
  - Supplies, the 8 MHz clock, `reset_n`, and the packet bytes sent as UART on `Tx`.
  - Then the extracted UART, modulator, glue logic and DAC, transistor level, through to DAC_M and VTUNE.
- **Part 2** (`p2p_rf.py`) feeds part 1's DAC_M into ad94b28's extracted RF partition, with bond wires and board, and
  FM-demodulates the output at the `ANT` pin. A whole packet at RF would take about 4 days, so part 2 runs the first
  10 and the last 10 bits.

| Check | Result | Status |
|---|---|---|
| Packet (advertising PDU `4206010018eeffc0`) | Starts 3.1 µs after the UART start byte and runs to the end | Pass |
| Modulator codes against the golden model | 1024 of 1024 correct | Pass |
| Bits demodulated from DAC_M | 128 of 128 correct; CRC correct; decoded PDU matches | Pass |
| Index / df2/df1 at DAC_M | 0.532 / 0.872 | Pass |
| `ANT`, bits 0–9 (preamble and the start of the access address) | 10 of 10 correct; deviation ±224 – 240 kHz on alternating bits; 2.109 kHz per code | Pass |
| `ANT`, bits 118–127 (end of the CRC) | 10 of 10 correct (1001110001); index from the 3-bit runs 0.533; smallest symbol average 156 kHz; 2.129 kHz per code | Pass |

- **Why `p2p_check.py` reports `pass: false`:** it flags six non-zero codes outside the packet: −1, −2, −6, −15,
  −30 and −51.
  - They are the modulator's Gaussian lead-in of the first bit, 0.75 µs before the golden model's first slot. The model
    convolves with `mode="same"`, so its trajectory has no lead-in.
  - This is correct GFSK and happens before the preamble.
  - The criterion was left as written.
- **Carrier:** the RF windows hold VCTRL at the channel-37 value instead of running the loop, so their carrier
  (2.4019 GHz) does not test channel accuracy. The cold-start locks do.

![Pad to pad, TT/27](img/p2p_tt27_packet.png)

## 6. Supply current

While transmitting. All values in mA.

| | TT/27 | FF/−40 | TT/50 | SS/50 |
|---|---|---|---|---|
| RF part: VCO, regulator, bias, prescaler, driver chain, VTUNE divider (`rfR_*`, ad94b28) | 6.40 | 6.89 | 6.49 | 5.86 |
| Digital + DAC during the packet (pad to pad, ad94b28, TT/27) | 0.350 | (0.350) | (0.350) | (0.350) |
| Divider at 37 MHz, glue_b, PFD, charge pump (`rest.py`, TT/27) | 0.040 | (0.040) | (0.040) | (0.040) |
| Pad cells (PDK I/O cells, 10 pF on `clk_fdbk`, TT/27) | 0.067 | (0.067) | (0.067) | (0.067) |
| **`vdd`** | **6.86** | **7.34** | **6.95** | **6.32** |
| PA through `ANT`, 1.5 V | 7.70 | 8.44 | 7.53 | 7.04 |
| **`vss`** = `vdd` + PA | **14.56** | **15.78** | **14.48** | **13.36** |
| Power (mW) | 34.2 | 36.9 | 34.2 | 31.4 |

Values in brackets come from TT/27 and are reused at the other corners. The 23bd0ec runs (`rfT_*`) gave the same
currents within 0.03 mA.

| Pad | Rating | While transmitting | Status |
|---|---|---|---|
| `vdd` (dvdd) | 60 mA | ≤ 7.34 mA (7.45 with Monte Carlo on 23bd0ec) | Pass |
| `vss` (dvss) | 60 mA | ≤ 15.8 mA (16.3 with Monte Carlo on 23bd0ec) | Pass |
| `ANT` (asig_5p0) | 10 mA | 7.0 – 8.4 mA (8.8 with Monte Carlo on 23bd0ec) | Pass, 12 % margin |

**With the VCO not running** (before lock), the PA draws 12 – 13 mA at FF/−40. That is over `ANT`'s 10 mA rating
([open item](#8-not-done-failed-or-open)).

**Pad capacitance:** each pF on `clk_fdbk` (1 MHz) costs 3.3 µA. `ANT`'s 1.5 pF is inside the RF runs.

## 7. Digital

| Test | Result | Status |
|---|---|---|
| GitHub Actions `model` and `sim` (golden model, RTL, UART and full-chain tests) | Passed on every commit up to 3988876 | Pass |
| `ble_tx_uart` static timing at 3.3 V (`build/sim/sta_uart/sta33.sh`) | setup ≥ +88.6 ns, hold ≥ +0.40 ns over SS/125 3.0 V … FF/−40 3.6 V | Pass |

## 8. Not done, failed or open

| Item | State |
|---|---|
| Lock of the full chip from the pins only | The 6 µs start-up runs pass at every corner (section 2). A transistor-level lock of the whole chip is not feasible; the lock runs use a behavioural VCO |
| `vdd` below about 3.15 V at SS/50 | VDD_VCO cannot reach channel 37 (2.79 of 2.90 V at 3.0 V). The other corners are fine at 3.0 V ([results](extraction_correction.md#supply-range)) |
| DAC mismatch at TT/27 | On ad94b28, 2 of 100 dies are just over 0.55 at 6 %·µm. With the DAC of the submitted file all 190 chips pass ([results](extraction_correction.md#dac-mismatch)) |
| `ANT` current with the VCO off | 12 – 13 mA at FF/−40, over the pad's 10 mA |
| FF/−40 power-up | VDD_VCO dips to 0.90 V at 1.5 µs before it recovers (0.91 V on the submitted file); the output follows the VCO at the end |
| LVS with the PDK's own tech file | Fails on the Schottky diodes; the fix has to be agreed with the organizers |
| Latch-up, Appendix B, ESD review | Not run. The connectivity check is done (section 1); see the [sign-off record](signoff_record.md#status-of-the-final-gate) |
| Pad to pad | Not repeated with the right capacitances. On ad94b28 only TT/27 was run |
| Power-up and PLL lock on the submitted file | Still running ([state](vco_supply.md#tests-on-this-file)). 89f8fb5 passes at all four corners |
| Data transmission on the submitted file | Not repeated with the new supply yet. 89f8fb5 passes at all four corners, with ideal supplies and without noise |
| Noise of the VCO | Half of the 128-bit packets at FF/−40 and 1 – 8 % at the other corners would have a wrong bit in a simple receiver ([estimate](vco_supply.md)) |

## 9. Scripts

All in [`build/sim`](../build/sim). They use paths on the build machine (`/foss/designs/pll_compact`), so they do
not run from a fresh clone ([details](reproduce.md#rebuilding-the-chip-and-the-simulations)).

| Test | Scripts |
|---|---|
| Submitted file: supply current, noise, RF output, power-up, lock | [`vco_supply/`](../build/sim/vco_supply/README.md) |
| 89f8fb5, right capacitances | `signoff/mcH.sh`, `mcHeval.py` (RF mismatch, supply range); `signoff/tx6.sh`, `mkstream.py` (data transmission); `so_h.sh`, `vcotab.py` (prescaler, power-up, lock), `lock/lockstream.py`, `coldx.py`, `dnup.py` (lock); `mmH.sh`, `mmHfull.py`, `dacmm_plot.py` (DAC mismatch); `barsv.py` and the netlists: `build/pex/single_count/` |
| PLL and RF | `signoff/so_res4.sh` (log `so_res4_results.txt`), `rerun_mc_abstol.sh`; 23bd0ec: `so_trk.sh`. Both use `tune37_trk.py`, `tvT.py`, `pmap2.py`, `pupchk.py`, `pup5chk.py`, `slips.py`, `bars/bars.py`, `bars2c.py`, `bars3.py`, `quickres.py`, `speccmp.py`, `lock/lock.py`, `moscap_series.py`, `strap_eval.py` |
| Full chip from the pins | `chip5/chip_tb.py`, `pins_run.sh`, `dcv_run.sh` (results `dcv_results.txt`); wire-resistance extraction `chip5/chip_rc/ext_rc.sh`; solver-settings check `bars/bars_numtest.py` |
| Data transmission | `signoff/tx_trk.py` (run by `so_res4.sh`), `tx_trk_queue.sh`, `tt27_fix.sh`, `tt50_fix.sh`, `fmdemod.py`, `slotfreq.py`, `tx_plot.py`, `trkpex.py` |
| DAC mismatch | `signoff/dacmm.py`, `dacmm_eval.py`, `dacmm_sens.py`, `dacmm_tran.py`, `dacmm_plot.py` |
| Pad to pad | `signoff/p2p_dig.py`, `p2p_check.py`, `p2p_rf.py`, `p2p_queue.sh`; extraction `build/layout/trk/extract_p2p.py` |
| Supply current | `power/budget/rest.py`, `power/budget/p2p_cur.py` |
| Layout | `scripts/verify_e03.sh`; `build/layout/trk/export_trk_res4.sh`, `xor_res4.py`; connectivity and the simulation netlist: `build/verification/audit/` (`flat.py`, `ext_unique.sh`, `erc2.py`, `lvs2.sh`, with their reports) |
