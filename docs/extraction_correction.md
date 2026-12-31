# Correction of the post-layout capacitance (2026-12-30 and 2026-12-31)

**Every post-layout simulation in this repository before 2026-12-31 used wrong capacitances.** Three things were wrong: the wiring, the VCO's varactors and the well
under the Schottky diodes. The layout was changed for the first one on 2026-12-30 (main d0cd1e3) and for all three on 2026-12-31. This page says what was wrong,
what changed and what has been tested since. **Please do not use d0cd1e3 or 18b3856 (md5 `46c00442…`):** their VCO is too slow.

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
| **Field solver, this file** | **11.5** | **12.4** | **6.3** | **6.2** | **8.0** | **6.5** | **5.8** | **6.8** | **63.6** |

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

## Tests on this file

The netlists take every wiring capacitance once, from the capacitance-only extraction, with the field solver's values on the ring. The varactors are `nfet_03v3`, and the well junction is in
([scripts](../build/pex/single_count/)). The ground is the wiring alone in the DAC part, without a path through the substrate.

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
| **Data transmission** | **Pass at all four corners** (index 0.49 – 0.51, every bit right, [table](#data-transmission)) |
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

### Not repeated yet

**The results of the older layouts in [signoff_tests.md](signoff_tests.md) are kept for reference only.** Lock, power-up, the prescaler over its whole range and
the DAC mismatch are being repeated with the right capacitances. Monte Carlo of the RF part, supply corners and pad to pad have not been repeated. The new `VTUNE` resistors are shorter, so the spread of the DAC gain from mismatch grows from about 2 % to 2.4 % (estimate).
