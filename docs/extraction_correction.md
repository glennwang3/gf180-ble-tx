# Correction of the post-layout capacitance (2026-12-30 and 2026-12-31)

**Every post-layout simulation in this repository before 2026-12-31 used wrong capacitances.** Three things were wrong: the wiring, the VCO's varactors and the well
under the Schottky diodes. The layout was changed for the first one on 2026-12-30 (main d0cd1e3) and for all three on 2026-12-31. This page says what was wrong,
what changed and what has been tested since. **Please do not use d0cd1e3 or 18b3856 (md5 `46c00442…`):** their VCO is too slow.

**The layout was changed once more on 2027-01-01** ([supply wires and regulator of the VCO](vco_supply.md)). The tests on this page ran on the file before that, 89f8fb5 (md5 `518dbb59…`).

## What was wrong

### 1. Wiring

The RC netlists came from Magic 8.3.636 with `extresist` and `ext2spice extresist on`. For the wiring capacitance this gives:

| Nets | Error |
|---|---|
| Nets that keep their name, such as the eight outputs of the VCO ring | The capacitance to other wires is counted twice: once between the wires and once more to ground |
| Nets inside a cell | The capacitance to the substrate is missing. 65 of 89 nets in the RF part were more than 5 % too low, the stages of the RF chain by 20 to 60 % |

A layout of two parallel wires shows the double counting: each has 14.2 fF, and the netlist gives 23.0 fF. The capacitance-only extraction of the
same tool does not have the error. On the VCO ring it was compared with a 3-D field solver (FasterCap):

| Wiring capacitance (fF) | O1P | O1N | O2P | O2N | O3P | O3N | O4P | O4N | Sum |
|---|---|---|---|---|---|---|---|---|---|
| RC netlist used until 2026-12-30 | 17.0 | 17.9 | 9.4 | 8.4 | 10.5 | 9.1 | 8.8 | 9.7 | 90.7 |
| Field solver, layout 6f4cb78 | 11.7 | 12.6 | 6.4 | 6.3 | 8.1 | 6.6 | 5.9 | 6.9 | 64.4 |
| Capacitance-only extraction, layout 6f4cb78 | 10.7 | 11.4 | 5.5 | 5.5 | 7.0 | 5.7 | 5.3 | 6.2 | 57.2 |
| **Field solver, 89f8fb5 and later** | **11.5** | **12.4** | **6.3** | **6.2** | **8.0** | **6.5** | **5.8** | **6.8** | **63.6** |

### 2. Varactors

The eight varactors of the ring are NMOS structures of 1 × 1 µm: the gate is on `VTUNE`, the n+ regions are on the ring, and the bulk is the substrate. The netlists used the
PDK's capacitor model `cap_nmos_03v3`. It has two terminals and holds only while the n+ regions and the bulk are at the same voltage. On the ring this misses the junction of the n+
regions (0.88 µm²), the overlap of the gate, and the threshold's dependence on the ring voltage, the corner and the temperature.

The transistor model `nfet_03v3` has all of this. With source, drain and bulk connected, the two models agree within 0.4 fF of 4 fF above 0.8 V. As used in the ring, each output sees 3.5 fF on
average over the swing, not 1.2 fF.

### 3. Well under the Schottky diodes

The cathode of the frequency doubler's two Schottky diodes is a deep n-well of 23.7 µm² with an edge of 20.1 µm. Its junction to the substrate (`diode_dw2ps` in the PDK) is about 16 fF at the
doubler's output, three times the wiring there. No netlist had it: the PDK's `sc_diode` has two terminals, and the extraction leaves junctions to the device models.

## What it did to the chip

With all three right, on the layouts so far:

| | FF/−40 | TT/27 | TT/50 | SS/50 |
|---|---|---|---|---|
| VDD_VCO for channel 37, 6f4cb78 | 1.77 V | 2.28 V | 2.34 V | 2.84 V |
| Modulation index, estimate, 6f4cb78 | 0.56 | 0.47 | 0.47 | **0.35** |
| VDD_VCO for channel 37, d0cd1e3 | 1.89 V | 2.47 V | 2.54 V | **3.11 V** |
| Modulation index, estimate, d0cd1e3 | 0.51 | **0.41** | **0.41** | **0.30** |

- The regulator reaches 3.07 – 3.11 V at SS/50 with 3.3 V. **d0cd1e3 could not reach channel 37 there.** The metal added around its ring made up for the wiring error, but the varactors had already done most of that.
- The limits of the modulation index are 0.45 – 0.55. The tuning sensitivity at `VTUNE` = 1.20 V depended on where the varactors' threshold lies, so it changed a lot over the corners.
- The well took 3 to 4 dB off the 2.4 GHz signal. At SS/50 the RF chain then gave −4.5 dBm, with the half-frequency line only 5 dB below the carrier (sizes of d0cd1e3).

## What changed in the layout

Compared with 6f4cb78:

| Change | Where | Why |
|---|---|---|
| `VTUNE` is 1.74 V, before 1.20 V: resistor to `vdd` 6.65 → 3.25 µm, the five to the DAC 11.23 → 8.30 µm | `E03_VTN4` (`tunebias.py`) | The varactors now switch in the middle of the ring's swing, so the tuning sensitivity is nearly the same at every corner. The DAC gain at `VTUNE` stays (−2 %) |
| The inverter that drives the RF chain is twice as wide: NFET 1 → 2 µm, PFET 2 → 4 µm | VCO cell (`driver2x.py`) | More 2.4 GHz signal |
| Stages 1 and 2 of the RF chain are as strong as stage 3: NFET 1 and 1.6 → 2.5 µm, PFET 2 and 3.2 → 5 µm | RF chain (`chain12.py`) | The first stage mostly drove its own wiring |
| The 22 strips of the chain's feedback resistors are half as long | RF chain (`chainres.py`) | The chain amplified half the carrier frequency too much |
| Marker `PMNDMY` (152/5) over the VCO and the RF chain | (`nofill.py`) | Keeps metal fill 6 µm away, so fill cannot change the capacitance |

The metal that d0cd1e3 had around the ring is gone. The outline, the pins and the pads are the same. The scripts are in `build/layout/calfix/` and run as part of `eco_cal.py`.

## Tests on 89f8fb5

The RF part, the DAC and the loop filter are the same in the current file, so these results still hold, except where the VCO's supply matters: RF output was
[repeated on the current file](vco_supply.md#tests-on-this-file), and power-up and PLL lock are still running on it.

The netlists take every wiring capacitance once, from the capacitance-only extraction, with the field solver's values on the ring. The varactors are `nfet_03v3`, and the well junction is in
([scripts](../build/pex/single_count/)). The ground is the wiring alone in the DAC part, without a path through the substrate.

| Test | FF/−40 | TT/27 | TT/50 | SS/50 |
|---|---|---|---|---|
| [RF output](#rf-output) | **Pass** | **Pass** | **Pass** | **Pass** |
| [Data transmission](#data-transmission) | **Pass** | **Pass** | **Pass** | **Pass** |
| [Prescaler over the VCO's range](#prescaler) | **Pass** | **Pass** | **Pass** | **Pass** |
| [Power-up](#power-up) | **Pass** | **Pass** | **Pass** | **Pass** |
| [DAC mismatch](#dac-mismatch), chips that pass | **30 of 30** | **100 of 100** | **30 of 30** | **30 of 30** |
| [PLL lock from a cold start](#pll-lock) | **Pass** | **Pass** | **Pass** | **Pass** |
| [Mismatch of the RF part](#mismatch-of-the-rf-part), chips that pass | **10 of 10** | **10 of 10** | **10 of 10** | **10 of 10** |
| [Supply from 3.0 to 3.6 V](#supply-range) | **Pass** | **Pass** | **Pass** | needs 3.15 V |

### RF output

RF runs at channel 37 (`barsv.py`, 200 ns, vdd 3.3 V, with bond wires and board). Limits: ÷33, output locked to the VCO.

| Corner | VDD_VCO | Output frequency | Output | Half-frequency line | Strongest other line | PA current | Prescaler |
|---|---|---|---|---|---|---|---|
| FF/−40 | 1.84 V | 2.4102 GHz | +3.37 dBm | −32.1 dBc | −32.6 dBc | 8.5 mA | 33 |
| TT/27 | 2.37 V | 2.4236 GHz | +2.06 dBm | −27.9 dBc | −31.6 dBc | 7.6 mA | 33 |
| TT/50 | 2.43 V | 2.4225 GHz | +1.73 dBm | −28.0 dBc | −32.0 dBc | 7.4 mA | 33 |
| SS/50 | 2.91 V | 2.4042 GHz | −0.38 dBm | −14.5 dBc | −32.4 dBc | 7.2 mA | 33 |

The loop is not in these runs, so the frequency is a little off the channel. The output's phase follows the VCO within 3.1° at every corner. The 3.3 V current is 6.4 – 8.2 mA.

| Check | Result |
|---|---|
| VCO alone, channel 37 | VDD_VCO 1.84 / 2.36 / 2.42 / 2.91 V (FF/−40, TT/27, TT/50, SS/50), inside the regulator's range of 1.70 V (FF/−40) to 3.07 V (SS/50) |
| Tuning sensitivity at `VTUNE` | −237 / −195 / −190 / −154 MHz/V |
| Modulation index, estimate from these | 0.52 / 0.52 / 0.51 / 0.49 (limits 0.45 – 0.55) |
| Layout checks | All pass ([list](signoff_record.md#checks-on-this-file)); the organizers' Calibre has not run on this file |

### Data transmission

The extracted DAC drives the RF part for 9.5 µs with the bits 01010011 at 1 Mb/s (vdd 3.3 V, PA supply 1.5 V, with bond wires and board,
[`tx6.sh`](../build/sim/signoff/tx6.sh)). `VCTRL` is held at the channel, because the loop needs hundreds of µs to lock. Limits: index 0.45 – 0.55, Δf2/Δf1 ≥ 0.80, every bit right, ÷33.

| Corner | Modulation index | Δf2/Δf1 | Bits | Output | Half-frequency line | PA current | 3.3 V current | Result |
|---|---|---|---|---|---|---|---|---|
| FF/−40 | 0.512 | 0.91 | all right | +3.39 dBm | −32.2 dBc | 8.4 mA | 8.2 mA | **Pass** |
| TT/27 | 0.510 | 0.92 | all right | +2.25 dBm | −28.5 dBc | 7.5 mA | 7.3 mA | **Pass** |
| TT/50 | 0.510 | 0.91 | all right | +1.81 dBm | −28.3 dBc | 7.4 mA | 7.4 mA | **Pass** |
| SS/50 | 0.488 | 0.91 | all right | −0.47 dBm | −14.2 dBc | 7.2 mA | 6.4 mA | **Pass** |

Each dot is the output frequency in one 125 ns slot, relative to the carrier. All plots are also available as PDF ([plots](plots/README.md)).

![Data transmission on channel 37 at all four corners](plots/ch37_data_transmission.png)

### Prescaler

`VDD_VCO` is swept from 1.6 to 3.2 V in 0.9 µs, so the VCO runs from far below channel 37 to far above it. The transistor-level prescaler has to count 33 VCO cycles in every
period ([`so_h.sh`](../build/sim/signoff/so_h.sh), `pmap2.py`).

| Corner | VDD_VCO | Output frequency | Channel 37 at | Periods with 33 cycles | Result |
|---|---|---|---|---|---|
| FF/−40 | 1.60 – 3.20 V | 1.90 – 4.54 GHz | 1.83 V | 43 of 43 | **Pass** |
| TT/27 | 1.62 – 3.19 V | 1.29 – 3.37 GHz | 2.35 V | 30 of 30 | **Pass** |
| TT/50 | 1.61 – 3.18 V | 1.25 – 3.24 GHz | 2.41 V | 29 of 29 | **Pass** |
| SS/50 | 1.63 – 3.19 V | 0.91 – 2.66 GHz | 2.90 V | 23 of 23 | **Pass** |

### Power-up

`vdd` rises from 0 to 3.3 V in 100 ns, and `VCTRL` goes from 0 to its channel-37 value between 150 and 300 ns. Every node starts at 0 V. The run passes if the output follows the VCO
at the end of 3 µs and the prescaler divides by 33.

| Corner | Output follows the VCO from | VDD_VCO at the end | Output frequency | Output | Result |
|---|---|---|---|---|---|
| FF/−40 | 1.6 µs | 1.83 V | 2.407 GHz | +3.7 dBm | **Pass** |
| TT/27 | 1.9 µs | 2.35 V | 2.403 GHz | +2.7 dBm | **Pass** |
| TT/50 | 1.8 µs | 2.42 V | 2.414 GHz | +2.2 dBm | **Pass** |
| SS/50 | 0.1 µs | 2.92 V | 2.414 GHz | −0.9 dBm | **Pass** |

- **The first 2 µs:** the regulator starts at its upper end, 3.2 V, at every corner, so the VCO first runs at its highest frequency. Except at SS/50 the RF chain is too slow for twice that
  frequency. The output then carries the VCO's own frequency instead (1.5 – 2.3 GHz).
- **After that:** at these three corners VDD_VCO dips at 1.5 – 1.9 µs (lowest at FF/−40, 0.91 V) and settles, and the output follows. ad94b28 did the same. The PLL needs hundreds of µs
  to lock, so this is over long before.

### PLL lock

`vdd` rises from 0 to 3.3 V in 10 µs and `reset_n` goes high at 12 µs. Nothing is preset. The phase detector, charge pump, bias, regulator, loop filter, reference divider and
`clk_fdbk` switch are the extracted layout, at transistor level. The VCO and the divide-by-1201 are a model made from the prescaler runs above: the VCO's frequency over VDD_VCO and
its supply current ([`so_h.sh`](../build/sim/signoff/so_h.sh), `vcotab.py`). The run passes if the output stays within ±50 kHz of 2402 MHz and no clock cycle is lost after that.
Times count from the start of `vdd`.

| Corner | Within ±1 MHz from | Within ±50 kHz from | Highest frequency | Offset at the end | `VCTRL` | VDD_VCO | Lost cycles | Result |
|---|---|---|---|---|---|---|---|---|
| FF/−40 | 165 µs | 235 µs | 2.512 GHz | 1.1 kHz | 0.665 V | 1.831 V | 0 of 114 | **Pass** |
| TT/27 | 471 µs | 599 µs | 2.486 GHz | 0.7 kHz | 1.473 V | 2.351 V | 0 of 150 | **Pass** |
| TT/50 | 445 µs | 559 µs | 2.506 GHz | 1.1 kHz | 1.569 V | 2.414 V | 0 of 190 | **Pass** |
| SS/50 | 958 µs | 1108 µs | 2.462 GHz | 0.2 kHz | 2.321 V | 2.904 V | 0 of 241 | **Pass** |

- **The lock time depends on the corner:** the pump (0.65 µA at FF/−40, 0.40 µA at SS/50) has to charge the loop filter to 0.66 V on a fast, cold chip and to 2.32 V on a slow,
  warm one.
- **The step before lock:** for the last 40 – 90 µs the output is 0.2 – 0.45 MHz high, then it drops into lock. In that time the feedback, 6 – 12 ns late at first, catches up
  with the reference. While the delay shrinks tenfold, from 5 to 0.5 ns, the pump's charge per cycle only halves (about 2.3 to 1.1 fC, [plot](plots/README.md#phase-detector-and-charge-pump)),
  so the frequency hardly changes. The charge then falls to zero within the next 1 – 1.3 ns.
- The frequency is measured at the divider's output, over 10 periods of the 1 MHz reference (`coldx.py`).

![Channel 37 PLL cold start and lock at all four corners](plots/ch37_cold_start_lock.png)

### DAC mismatch

Every resistor and transistor of the extracted DAC gets random mismatch ([`mmH.sh`](../build/sim/signoff/mmH.sh), `mmHfull.py`), with the same assumptions and limits as in the
[earlier test](signoff_tests.md#4-dac-mismatch-monte-carlo): poly resistors match to 6 %·µm, which is pessimistic. The VCO's sensitivity is set at each corner so that the chip without mismatch
gives the index of the data run.

| Corner | Chips | Pass | Gain spread (σ) | Index, data run | Index, 11110000 pattern | Bit errors |
|---|---|---|---|---|---|---|
| FF/−40 | 30 | 30 | 2.6 % | 0.485 – 0.538 | 0.493 – 0.546 | 0 |
| TT/27 | 100 | 100 | 2.4 % | 0.482 – 0.536 | 0.490 – 0.545 | 0 |
| TT/50 | 30 | 30 | 2.7 % | 0.483 – 0.536 | 0.490 – 0.545 | 0 |
| SS/50 | 30 | 30 | 2.7 % | 0.462 – 0.513 | 0.469 – 0.521 | 0 |

- **All 190 chips pass.** On ad94b28, 258 of 260 did. The gain spread is larger than there (2.4 % instead of 1.8 % at TT/27), because the new `VTUNE` resistors are shorter. The index
  without mismatch is lower at TT/27 (0.510 instead of 0.518), which leaves more room to the upper limit.
- **Expected yield** (normal fit, worst corner FF/−40): about 99 % at 6 %·µm, and about 100 % at 3 %·µm.

Each dot is one chip. Shaded: the gain changes that keep the index within 0.45 – 0.55. The [other DAC plots](plots/README.md#dac-modulation-index) show the index and the linearity of
every chip.

![DAC gain mismatch on the submitted layout](plots/dac_mismatch_gain.png)

### Mismatch of the RF part

Every transistor of the VCO, the prescaler, the RF chain, the PA, the regulator and the bias block gets random mismatch from the PDK's model ([`mcH.sh`](../build/sim/signoff/mcH.sh), 80 ns at a fixed `VCTRL`).
A chip passes if the output follows the VCO and the prescaler divides by 33.

| Corner | Chips | Pass | Frequency spread (σ) | Output | Half-frequency line, worst |
|---|---|---|---|---|---|
| FF/−40 | 10 | 10 | 14.4 MHz | +3.2 to +3.6 dBm | −26 dBc |
| TT/27 | 10 | 10 | 10.0 MHz | +2.2 to +2.6 dBm | −23 dBc |
| TT/50 | 10 | 10 | 9.2 MHz | +1.8 to +2.2 dBm | −23 dBc |
| SS/50 | 10 | 10 | 6.5 MHz | −2.4 to +0.9 dBm | −8 dBc |

The PLL removes the frequency spread. The PA draws at most 8.7 mA and the 3.3 V supply at most 8.2 mA.

### Supply range

The highest supply voltage that the regulator can give the VCO, from DC points of the whole chip, and RF runs at 3.0 and 3.6 V (SS/50: 3.15 V instead of 3.0 V):

| `vdd` | FF/−40 (needs 1.83 V) | TT/27 (2.35 V) | TT/50 (2.41 V) | SS/50 (2.90 V) |
|---|---|---|---|---|
| 3.0 V | ≥ 2.78 V | ≥ 2.78 V | ≥ 2.78 V | **2.79 V, too low** |
| 3.1 V | – | – | – | 2.88 V, too low |
| 3.15 V | – | – | – | 2.93 V |
| RF part at 3.0 V (SS/50: 3.15 V) and 3.6 V | follows, ÷33 | follows, ÷33 | follows, ÷33 | follows, ÷33 |

A slow, warm chip needs about 3.12 V or more to reach channel 37. The other corners work from 3.0 V.

### Not repeated

**The results of the older layouts in [signoff_tests.md](signoff_tests.md) are kept for reference only.** Pad to pad has not been repeated with the right capacitances.
