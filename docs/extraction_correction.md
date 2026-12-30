# Correction of the post-layout capacitance (2026-12-30)

**Every post-layout simulation in this repository before 2026-12-30 used wrong wiring capacitance.** With the right values the chip file up to
6f4cb78 misses its specification. The layout was changed for that. This page says what was wrong, what changed and what has been
tested since.

## What was wrong

The RC netlists came from Magic 8.3.636 with `extresist` and `ext2spice extresist on`. For the wiring capacitance this gives:

| Nets | Error |
|---|---|
| Nets that keep their name, such as the eight outputs of the VCO ring | The capacitance to other wires is counted twice: once between the wires and once more to ground |
| Nets inside a cell | The capacitance to the substrate is missing. 65 of 89 nets in the RF part were more than 5 % too low, the stages of the RF chain by 20 to 60 % |

A layout of two parallel wires shows the double counting: each has 14.2 fF, and the netlist gives 23.0 fF. The capacitance-only extraction of the
same tool does not have the error. On the VCO ring it was compared with a 3-D field solver (FasterCap):

| Wiring capacitance (fF) | O1P | O1N | O2P | O2N | O3P | O3N | O4P | O4N | Sum |
|---|---|---|---|---|---|---|---|---|---|
| RC netlist used until now | 17.0 | 17.9 | 9.4 | 8.4 | 10.5 | 9.1 | 8.8 | 9.7 | 90.7 |
| Field solver, layout 6f4cb78 | 11.7 | 12.6 | 6.4 | 6.3 | 8.1 | 6.6 | 5.9 | 6.9 | 64.4 |
| Capacitance-only extraction, layout 6f4cb78 | 10.7 | 11.4 | 5.5 | 5.5 | 7.0 | 5.7 | 5.3 | 6.2 | 57.2 |
| **Field solver, this file** | **16.7** | **17.6** | **8.9** | **8.9** | **10.1** | **9.5** | **8.9** | **9.1** | **89.8** |

## What it did to the chip (6f4cb78)

- **The VCO was about 12 % faster than simulated.** Channel 37 needed VDD_VCO = 2.15 V at TT/27 instead of 2.34 V. At FF/−40 it needed 1.68 V, and the
  regulator goes down to about 1.70 V, so the loop could not reach the channel.
- **The modulation index would have been about 0.57 – 0.59** at TT/27, TT/50 and SS/50 (estimate from the tuning sensitivity; limit 0.55).
- **The RF chain had about 6 dB less gain and got a smaller signal from the VCO.** At SS/50 the output was about −4 dBm, with the half-frequency line
  only 4 dB below the carrier. At TT/27 the output still followed the VCO, at about +1.9 dBm.

## What changed in the layout

| Change | Where | Why |
|---|---|---|
| Grounded Metal2 – Metal4 at 0.32 µm from the wires of the ring, and short branches (1.4 – 11 µm) on six of its eight outputs. No device changes | VCO, 20.5 × 25.8 µm (`ringload.py`) | Puts the missing capacitance on the ring, equal on both sides of each stage. VDD_VCO and the tuning sensitivity at channel 37 are back within 1 % of the old simulation |
| The inverter that drives the RF chain is twice as wide: NFET 1 → 2 µm, PFET 2 → 4 µm | VCO cell (`driver2x.py`) | Brings back the 6 dB of gain |
| The 22 strips of the chain's feedback resistors are 30 % shorter | RF chain (`chainres.py`) | The chain amplified half the carrier frequency too much at SS/50 (−10 dBc in the output, now −14.5 dBc) |
| Marker `PMNDMY` (152/5) over the VCO and the RF chain | | Keeps metal fill 6 µm away, so fill cannot change the capacitance |

The outline, the pins and the pads are the same. The scripts are in `build/layout/calfix/` and run as part of `eco_cal.py`.

## Tests on this file

The netlists now take every capacitance once, from the capacitance-only extraction, and the field solver's values on the ring (91.0 fF, from a version
that differs in a few details)
([scripts](../build/pex/single_count/)). The ground is the wiring alone in the DAC part, without a path through the substrate.

RF runs at channel 37 (`barsv.py`, 200 ns, vdd 3.3 V, with bond wires and board). Limits: ÷33, output locked to the VCO.

| Corner | VDD_VCO | Output frequency | Output | Half-frequency line | Strongest other line | PA current | Prescaler |
|---|---|---|---|---|---|---|---|
| FF/−40 | 1.79 V | 2.4059 GHz | +3.40 dBm | −33.8 dBc | −32.5 dBc | 8.4 mA | 33 |
| TT/27 | 2.33 V | 2.4232 GHz | +2.03 dBm | −26.8 dBc | −30.1 dBc | 7.6 mA | 33 |
| TT/50 | 2.39 V | 2.4212 GHz | +1.73 dBm | −26.2 dBc | −29.3 dBc | 7.4 mA | 33 |
| SS/50 | 2.91 V | 2.4134 GHz | −0.18 dBm | −14.5 dBc | −33.0 dBc | 6.1 mA | 33 |

| Check | Result |
|---|---|
| VCO alone, channel 37 | VDD_VCO 1.80 / 2.33 / 2.38 / 2.91 V and −228 / −196 / −192 / −163 MHz/V at VTUNE (FF/−40, TT/27, TT/50, SS/50). The old simulations gave 1.80 / 2.34 / 2.40 / 2.93 V and −226 / −195 / −190 / −161 MHz/V |
| Modulation index, estimate from these | about 0.49 – 0.53 at the four corners (limits 0.45 – 0.55) |
| **Data transmission, TT/27** | **Running** (started 2026-12-30) |
| Layout checks | All pass ([list](signoff_record.md#checks-on-this-file)); the organizers' Calibre has not run on this file |

**The results of the older layouts in [signoff_tests.md](signoff_tests.md) are kept for reference only.** Not repeated yet with the right capacitance: lock, power-up,
Monte Carlo, the prescaler over its whole range, supply corners, pad to pad, and the data runs at the other three corners.
