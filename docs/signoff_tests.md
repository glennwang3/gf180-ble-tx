# E03 sign-off tests

Every sign-off test that has been run on E03: what it checks, which layout it ran on, its result and its limit. The
chip file is [`build/gds/A01_topcell.gds`](../build/gds/A01_topcell.gds), md5 `8cf84dbb3dd0e099210e8f1a608e2a5d`.
The checksums, tool versions and open items are in the [sign-off record](signoff_record.md).

Corners: TT/27 °C, FF/−40 °C, TT/50 °C and SS/50 °C. Supplies: `vdd` 3.3 V, PA from 1.5 V through the choke on
`ANT`. Channel: BLE channel 37 (2402 MHz).

## Summary

| Area | Result |
|---|---|
| [Layout checks](#1-layout-checks) (DRC, antenna, LVS, pad fit, salicide) | **Pass** on the submitted file |
| [PLL and RF](#2-pll-and-rf) (channel search, prescaler, cold-start lock, RF, power-up, Monte Carlo, DC point) | **Pass** at all four corners |
| [Data transmission, full RF transient](#3-data-transmission) | **Pass** at TT/27 and SS/50. **Not finished** at FF/−40 and TT/50 |
| [Modulation index from the extracted DAC](#3-data-transmission) | **Pass** at all four corners (0.483 – 0.518) |
| [DAC mismatch Monte Carlo](#4-dac-mismatch-monte-carlo) | 258 of 260 dies pass, 0 bit errors. Two TT/27 dies reach index 0.5517 / 0.5515 |
| [Pad to pad, TT/27](#5-pad-to-pad-tt27) | **Pass**: the whole packet from the pins, 1024 of 1024 codes, 128 of 128 bits, CRC correct; packet start and end decoded at `ANT` |
| [Supply current](#6-supply-current) | **Pass**: at most 7.35 mA on `vdd` and 15.8 mA on `vss` (limit 60 mA each). `ANT` uses 88 % of its 10 mA |
| [Digital](#7-digital) (GitHub Actions, static timing at 3.3 V) | **Pass** |

**E03 is not signed off yet.** [Section 8](#8-not-done-failed-or-open) lists what failed, what was not run and what
is still open.

## Which layout each test ran on

| Layout | What it is | Tests on it |
|---|---|---|
| **This file** (DAC mismatch fix) | `EV2` frame; `E03_DACR4` / `E03_VTN4` with segmented resistors | Layout checks, DAC index (trkpex), DAC Monte Carlo, pad to pad, supply current (digital part) |
| a93fc7e | `EV2` frame, tracking DAC with `E03_DACR2` / `E03_VTN` | None (layout checks only, repeated here) |
| 23bd0ec | v9 frame (`CV7`), tracking DAC with `E03_DACR2` / `E03_VTN` | PLL and RF, data transmission, supply current (RF part) |

The circuit below the pin band is the same in all three:

- **a93fc7e:** only the pin band, the supply straps and the `ANT` strap were redrawn for the `EV2` pads.
- **This file:** compared with a93fc7e shape by shape (`build/layout/trk/xor_res4.py`). Only two areas differ, and both
  lie inside `E03_DACR4` and `E03_VTN4`. Their resistors have the same values and the same corner behaviour.

The PLL and RF tests on 23bd0ec therefore cover this circuit, but not the `EV2` supply and `ANT` wiring. **The pad-to-pad
RF windows are the only RF simulations on the `EV2` wiring.**

## 1. Layout checks

On this file. `scripts/verify_e03.sh` repeats the first four rows.

| Check | Result | Status |
|---|---|---|
| DRC, KLayout variant D, October 2025 rules | 0 errors | Pass |
| Antenna, October 2025 rules | 0 errors | Pass |
| LVS, Magic + Netgen, our tech file (`gf180mcuD_sk.tech`) | Circuits match uniquely, 23,425 devices, 12,850 nets, no property errors | Pass |
| Salicide shorts (`buttedchk.py`) | No n+ / p+ diffusion shorted; the check's five control layouts give the right answers | Pass |
| DRC and antenna, current rules (`gf180mcu_fd_pv` `0df548b2`, all rule decks) | 0 layout and 0 antenna errors. 36 fill and density violations (28 DCF.1a, one each of DCF.1b, PL.8, M1.4–M5.4, MT.3). The control layouts' planted errors are all found | Pass |
| Density (whole-chip rules) | Not met by the block alone; the organizers add fill | Organizers |
| LVS with the PDK's own Magic tech file | Fails on the two Schottky diodes only: 23,426 against 23,425 devices ([why](integration_notes.md#lvs-schottky-diodes)) | Open |
| Pad fit with the PDK pad cells (`ev2fit.py`) | 23 of 23 pins join their own pad; no opens or shorts | Pass |
| DRC of the block with its pad cells | 609 violations, all CUP.3 inside the PDK pad cells | Organizers |
| Blocks on their own (`PLL_C5`) | DRC 0, LVS unique | Pass |
| Only the DAC cells changed (`xor_res4.py`, against a93fc7e) | 2 areas differ, both inside `E03_DACR4` / `E03_VTN4` | Pass |

## 2. PLL and RF

On 23bd0ec (`build/sim/signoff/so_trk.sh`). These use extracted partitions:

- **RF:** VCO, regulator, bias, prescaler, driver chain, PA and VTUNE node, with 1.2 nH bond wires.
- **Loop:** every MOS capacitor with the PDK's C(V).
- **Full chip:** used for the DC point.

The limits are the same as for the 791335c sign-off.

| Test | What passes | FF/−40 | TT/27 | TT/50 | SS/50 |
|---|---|---|---|---|---|
| Channel-37 search (`tune37_trk.py`) | converges on channel 37 | VCTRL 0.6415 V | 1.4890 V | 1.5800 V | 2.3775 V |
| Prescaler over the VCO range (`bars2c.py`, `pmap2.py`) | divides by 33 over the range | 1.6 – 3.2 V | 1.6 – 3.2 V | 1.6 – 3.2 V | 1.69 – 3.17 V |
| Cold-start lock (`lock.py`) | locks with no lost cycles | 2.401926 GHz at 600 µs | 2.401964 GHz at 1200 µs | 2.401969 GHz at 1200 µs | 2.401981 GHz at 1500 µs |
| RF, 400 ns (`bars.py`) | ÷33, output follows the VCO | 2.3987 GHz, +3.4 dBm, H2 −21.3 dBc | 2.4176 GHz, +2.0 dBm, H2 −25.1 dBc | 2.4192 GHz, +1.8 dBm, H2 −25.5 dBc | 2.4035 GHz, +0.5 dBm, H2 −31 dBc |
| Power-up, 3 µs (`bars3.py`) | output follows the VCO at the end | follows (VDD_VCO dips to 0.90 V at 1.5 µs, recovers to 1.803 V) | follows | follows | follows |
| Monte Carlo, 10 seeds (`mcT_*`) | every seed follows the VCO | 10 / 10 | 10 / 10 | 10 / 10 | 10 / 10 |
| DC point, full chip (`chip_tb.py`) | expected levels | VTUNE 1.2112 V | VTUNE 1.2006 V | VTUNE 1.1991 V | VTUNE 1.1975 V |

All four corners pass every row.

- **Lock:** every corner locks within 74 kHz of 2402 MHz.
- **RF runs:** they hold VCTRL at the search value, so their frequency is that of the held voltage, not of the lock.

## 3. Data transmission

**Full RF transient, 8 bits** (`tx_trk.py`, 23bd0ec). The extracted DAC partition drives the RF partition, and the output is
FM-demodulated at the RF pin. Limits: index 0.45 – 0.55, df2/df1 ≥ 0.8, all bits decoded.

| Corner | Run | Index | df2/df1 | Carrier | Bits | Status |
|---|---|---|---|---|---|---|
| SS/50 | `txtrk_ss50` | 0.502 | 0.97 | 2.40332 GHz | 01010011 decoded | **Pass** |
| TT/27 | `txtrk2_tt27` | 0.521 | 0.91 | 2.40250 GHz | 01010011 decoded | **Pass** |
| TT/50 | `txT_tt50` | 0.562 | 0.76 | 2.4211 GHz (off channel) | decoded | **Fail**, measured 19 MHz above channel 37 |
| TT/50 | `txtrk2_tt50` (on channel) | — | — | — | — | **Not finished**: stopped by a host reboot |
| FF/−40 | `txtrk_ff-40` | — | — | — | — | **Not finished**: the solver stopped at 275 of 8650 ns |

The first TT/27 run (`txtrk_tt27`) also ran off channel, at 2.4199 GHz, and failed with index 0.587. `txtrk2_tt27`
repeated it at the lock's VCTRL. That fixes the frequency, and the run passes.

![SS/50 data run](img/tx_ss50_plot.png)

**Modulation index from the extracted DAC of this file** (`trkpex.py`, a post-layout check, not a full RF run):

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

This file's extracted DAC (`dacmm.py`, `dacmm_eval.py`). Every resistor and transistor gets mismatch.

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

This file, driven only from its pins. The run has two parts:

- **Part 1** (`p2p_dig.py`, `p2p_check.py`) covers the digital side and the DAC:
  - Supplies, the 8 MHz clock, `reset_n`, and the packet bytes sent as UART on `Tx`.
  - Then the extracted UART, modulator, glue logic and DAC, transistor level, through to DAC_M and VTUNE.
- **Part 2** (`p2p_rf.py`) feeds part 1's DAC_M into this file's extracted RF partition, with bond wires and board, and
  FM-demodulates the output at the `ANT` pin. A whole packet at RF would take about 4 days, so part 2 runs the first
  10 and the last 10 bits.

| Check | Result | Status |
|---|---|---|
| Packet (advertising PDU `4206010018eeffc0`) | Starts 3.1 µs after the UART start byte and runs to the end | Pass |
| Modulator codes against the golden model | 1024 of 1024 correct | Pass |
| Bits demodulated from DAC_M | 128 of 128 correct; CRC correct; decoded PDU matches | Pass |
| Index / df2/df1 at DAC_M | 0.532 / 0.872 | Pass |
| `ANT`, bits 0–9 (preamble and the start of the access address) | 10 of 10 correct; deviation ±224 – 237 kHz on alternating bits; 2.100 kHz per code | Pass |
| `ANT`, bits 118–127 (end of the CRC) | 10 of 10 correct (1001110001); index from the 3-bit runs 0.527; smallest symbol average 157 kHz; 2.122 kHz per code | Pass |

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
| RF part: VCO, regulator, bias, prescaler, driver chain, VTUNE divider (`rfT_*`, 23bd0ec) | 6.40 | 6.89 | 6.50 | 5.87 |
| Digital + DAC during the packet (pad to pad, this file, TT/27) | 0.350 | (0.350) | (0.350) | (0.350) |
| Divider at 37 MHz, glue_b, PFD, charge pump (`rest.py`, TT/27) | 0.040 | (0.040) | (0.040) | (0.040) |
| Pad cells (PDK I/O cells, 10 pF on `clk_fdbk`, TT/27) | 0.067 | (0.067) | (0.067) | (0.067) |
| **`vdd`** | **6.86** | **7.35** | **6.96** | **6.33** |
| PA through `ANT`, 1.5 V | 7.72 | 8.47 | 7.55 | 7.06 |
| **`vss`** = `vdd` + PA | **14.58** | **15.82** | **14.51** | **13.39** |
| Power (mW) | 34.2 | 37.0 | 34.3 | 31.5 |

Values in brackets come from TT/27 and are reused at the other corners.

| Pad | Rating | While transmitting | Status |
|---|---|---|---|
| `vdd` (dvdd) | 60 mA | ≤ 7.35 mA (7.45 with Monte Carlo) | Pass |
| `vss` (dvss) | 60 mA | ≤ 15.8 mA (16.3 with Monte Carlo) | Pass |
| `ANT` (asig_5p0) | 10 mA | 7.1 – 8.5 mA (8.8 with Monte Carlo) | Pass, 12 % margin |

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
| Data run at FF/−40 (full RF transient) | **Not finished.** The solver stopped at 275 ns. The DAC-level check (section 3) passes |
| Data run at TT/50 on channel 37 | **Not finished.** The run was stopped by a host reboot. The off-channel run failed (index 0.562) |
| PLL, RF and power-up tests on the `EV2` wiring | **Not repeated.** They ran on 23bd0ec (v9 frame). Only the pad-to-pad RF windows (TT/27) ran on `EV2` |
| DAC mismatch at TT/27 | 2 of 100 dies just over 0.55 at 6 %·µm. A 1 % lower DAC gain would centre the index (about 99.9 % at every corner); not made |
| `ANT` current with the VCO off | 12 – 13 mA at FF/−40, over the pad's 10 mA |
| FF/−40 power-up | VDD_VCO dips to 0.90 V at 1.5 µs before it recovers; the output follows the VCO at the end |
| LVS with the PDK's own tech file | Fails on the Schottky diodes; the fix has to be agreed with the organizers |
| ERC / latch-up, Appendix B, ESD review | Not run (see the [sign-off record](signoff_record.md#status-of-the-final-gate)) |
| Pad to pad at other corners | Only TT/27 was run |

## 9. Scripts

All in [`build/sim`](../build/sim). They use paths on the build machine (`/foss/designs/pll_compact`), so they do
not run from a fresh clone ([details](reproduce.md#rebuilding-the-chip-and-the-simulations)).

| Test | Scripts |
|---|---|
| PLL and RF | `signoff/so_trk.sh` (`tune37_trk.py`, `tvT.py`, `pmap2.py`, `pupchk.py`, `pup5chk.py`, `slips.py`), `bars/bars.py`, `bars2c.py`, `bars3.py`, `quickres.py`, `speccmp.py`, `lock/lock.py`, `moscap_series.py`, `strap_eval.py`, `chip5/chip_tb.py` |
| Data transmission | `signoff/tx_trk.py`, `tx_trk_queue.sh`, `tt27_fix.sh`, `tt50_fix.sh`, `fmdemod.py`, `tx_plot.py`, `trkpex.py` |
| DAC mismatch | `signoff/dacmm.py`, `dacmm_eval.py`, `dacmm_sens.py`, `dacmm_tran.py`, `dacmm_plot.py` |
| Pad to pad | `signoff/p2p_dig.py`, `p2p_check.py`, `p2p_rf.py`, `p2p_queue.sh`; extraction `build/layout/trk/extract_p2p.py` |
| Supply current | `power/budget/rest.py`, `power/budget/p2p_cur.py` |
| Layout | `scripts/verify_e03.sh`; `build/layout/trk/export_trk_res4.sh`, `xor_res4.py` |
