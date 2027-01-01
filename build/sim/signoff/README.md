# Corner tests that passed (earlier layout)

These runs used the layout of main **3d9ad43** (2026-11-29), **not the current chip**. The RF and loop tests connect
`vdd`, `vss` and `ANT` inside the block. They leave out the wiring to the pads, bond wires on `vdd` / `vss` (`ANT` has
1.2 nH) and the 100 pF capacitor. **They do not sign off the current layout.** New runs on the current layout
will use TT/27, FF/−40, TT/50 and SS/50. TT/125 and SS/85 below are the hot corners used until 2026-11-30.

All runs are transistor level with the gf180mcuD models. Files are in `results_3d9ad43/`.

## Passed

| Test | TT/27 | FF/−40 | TT/125 | SS/85 |
|---|---|---|---|---|
| **Monte Carlo**, device mismatch only (no process spread), 10 samples per corner: reaches channel 37 (2.402 GHz) with the prescaler at ÷33 | 10 of 10 | 10 of 10 | 10 of 10 | 10 of 10 |
| ... VDD_VCO at channel 37 (min .. max) | 2.350 .. 2.363 V | 1.819 .. 1.831 V | 2.594 .. 2.609 V | 3.067 .. 3.083 V (17 mV below the 3.10 V ceiling) |
| **Settled tuning**: channel 37 is in range and the prescaler is at ÷33 on every step | VCTRL 1.474 V | VCTRL 0.645 V | VCTRL 1.850 V | no valid run |
| ... VDD_VCO at channel 37 | 2.354 V | 1.822 V | 2.600 V | |
| ... output power near channel 37 | +5.3 dBm | +6.0 dBm | +4.4 dBm | |
| **Data**: `01010011` through the DAC drivers, ladder and VCO, decoded from the RF output | all 8 bits correct | all 8 bits correct | not finished | all 8 bits correct |
| **DC bias** from the eight pins only: `VTUNE` / `TAIL_BIAS` | 1.200 / 2.309 V | 1.210 / 2.307 V | 1.196 / 2.309 V | 1.195 / 2.310 V |

Physical checks on the 3d9ad43 GDS: DRC 0, antenna 0, LVS unique. The current GDS also passes all three; its reports
are in `build/verification/`.

How to read these results:

* **Data runs were not on channel 37.** They used the old, too high VCTRL values, so the carriers were at 2.536 GHz
  (TT/27), 2.604 GHz (FF/−40) and 2.534 GHz (SS/85), above the BLE band.
* **Only TT/27 meets the BLE modulation index** (0.45 to 0.55): 0.489. FF/−40 gives 0.671 and SS/85 gives 0.361 without
  DAC calibration. The frequency deviation ratio is at least 0.86 at all three (BLE needs 0.8). These values come from the
  FFT demodulator used until 2026-12-26, which moved the index of later runs by up to 0.011 (see `slotfreq.py`).
* **Monte Carlo used fast VCTRL sweeps.** VDD_VCO, the frequency and the prescaler ratio are usable. The VCTRL, power and
  harmonics in the raw files are not: the regulator lags, and the carrier moves during each 40 ns window.
  `mc_sum.py` leaves them out.
* **FF/−40 settles at VCTRL 0.645 V**, below the ~0.7 V where the regulator's input buffer starts to turn off. The steps
  still control the frequency down to 0.55 V, but this is a thin margin.
* **DC runs** are used for the bias voltages only. Latch states such as the prescaler mode are arbitrary in a DC solution.

## Not passed or not finished (3d9ad43)

| Test | Status |
|---|---|
| Lock | **Not passed at any corner.** Each 100 µs run moves toward channel 37 but is still settling. At the end it is +9.2 (TT/27), +1.5 (FF/−40), +13.5 (TT/125) and +6.5 MHz (SS/85) off. One or two cycles are lost in the first 40 µs (the count starts at 4 µs), none after that. |
| Settled tuning, SS/85 | No valid run: the regulator was saturated (VDD_VCO 3.24–3.25 V) at every step |
| Data on channel 37 | No finished run at any corner |
| Data, TT/125 | Not finished |

## Checks of the previous layout (main 4b021ff, v9 frame, `CV7`)

* `strap_pad.py`, `strap_pad_results.txt`: `clk_fdbk` with the real pad cell, both modes at TT/27, FF/−40, TT/50 and SS/50
  (8 of 8 pass)
* `v9_checks.sh`: the pad fit tests, channel 37, and the ground, supply and `ANT` paths compared with 28af651; results
  in `../bars/v9_results.txt`

These are short checks, not the full sign-off. `slotrun.sh` limits the number of simulations that run at once, and
`rreduce.py` (used by `../bars/bars.py`) removes resistor-only nodes exactly, for speed.

## Scripts

**89f8fb5 (2026-12-31), right capacitances** ([results](../../../docs/extraction_correction.md#tests-on-89f8fb5)): `tx6.sh` with `mkstream.py` (data transmission), `so_h.sh`
with `vcotab.py` (prescaler over the VCO's range, power-up, cold-start lock), `../lock/lockstream.py` (lock results to disk, used at SS/50), `../lock/coldx.py` (lock time, lost
cycles), `../lock/dnup.py` (phase detector pulses per cycle), `mmH.sh`, `mmHfull.py` and `dacmm_plot.py` (DAC mismatch).

**3d9ad43 and later:** `stair.py` (settled tuning), `tx_corner.py`, `fmdemod.py` and `slotfreq.py` (data), `mc_sum.py` (Monte Carlo summary; the runs use
`../tx_tt/rframp.py` with `MC_MODE=m`), `slips.py` (lost cycles), `../chip5/chip_tb.py` with `MODE=op` (DC).
`queue.sh` and `queue2.sh` are the queues as they were run, with the old hot corners. `results_3d9ad43/` has the
settled tuning and data results from the current analysis scripts, run on the same waveforms. The first output files
gave the TT/27 and FF/−40 settled power about 6 dB too high and decoded the data unreliably.
