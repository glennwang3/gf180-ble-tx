# The VCO's supply: wiring and noise (2027-01-01)

**The chip file of 89f8fb5 to ced0276 (md5 `518dbb59…`) would hardly have sent a readable packet.** The VCO turns every millivolt on its supply into 1 – 2 MHz. Two things that
move this supply were missing from all earlier simulations:

1. the supply current of the DAC and the UART, which flowed through the same wires as the current of the VCO's regulator;
2. the noise of the regulator's own transistors and resistors.

The layout is changed for both. The RF part, the PLL, the DAC and the digital blocks are the same as before.

Packets of 128 bits with at least one wrong bit, estimated from the noise of the regulator and of the VCO, with a strong signal:

| | FF/−40 | TT/27 | TT/50 | SS/50 |
|---|---|---|---|---|
| 518dbb59, simple receiver | 100 % | 100 % | 99 % | 89 % |
| **This file**, simple receiver | **50 %** | **8 %** | **6 %** | **1 %** |
| 518dbb59, receiver that follows slow frequency changes | 100 % | 99 % | 98 % | 74 % |
| **This file**, receiver that follows slow frequency changes | **25 %** | **2 %** | **1 %** | **0 %** |

Most of what remains is the noise of the VCO's own small transistors. The chip can send a packet again and again, so a receiver only needs one good copy. The estimate is probably on the
pessimistic side: it uses the PDK's 1/f noise of transistors that are always on, and in a ring oscillator they switch.

## What was wrong

### 1. Shared supply wires

The UART / modulator, the DAC, the phase detector, the charge pump and the bias block had 1.6 Ω of `vdd` wiring and 1.6 Ω of `vss` wiring in common with the regulator. The DAC's supply
current changes with every code (±24 µA rms), and the logic takes about 14 and 9 pC at the two clock edges. The regulator passes changes of `vdd` on to the VCO's supply: × 0.42 at DC,
× 2 at 1 MHz and × 5 at 8 – 30 MHz. The DAC and the RF part had always been simulated separately, each on its own ideal supply, so no run showed it.

### 2. Noise of the regulator

The regulator made 91 nV/√Hz at 1 MHz and 124 nV/√Hz at 100 kHz at the VCO's supply (TT/27). With 1.34 GHz/V this is −81 dBc/Hz at 1 MHz from the carrier. At 100 kHz the two NMOS of
the amplifier's current mirror made about two thirds of the noise power, the resistors a fifth and the PMOS input pair a tenth.

`ngspice` does not count the noise of the PDK's poly resistors, because their models are formulas. The numbers here use plain resistors of the same value.

### 3. Quick jumps of `vdd`

When `vdd` jumped by 100 mV in 10 ns, the regulator's amplifier ran out of current, and the VCO's supply swung by 1 – 2 V for about a microsecond (FF/−40 and TT/27). This was found
while testing the new regulator.

## What changed in the layout

| Change | Where |
|---|---|
| Own `vdd` and `vss` wires from the pads for the UART / modulator, the DAC, the phase detector, the charge pump and the bias block. The resistance they share with the regulator falls from 1.6 Ω to 0.08 Ω (`vdd`) and 0.15 Ω (`vss`) | Metal5 and 84 Via4 ([`starwire.py`](../build/layout/calfix/starwire.py)) |
| NMOS mirror of the amplifier: two fingers of 6 / 1.5 µm → one of 5 / 5 µm | `E03_VCO_REG_L` ([`regquiet.py`](../build/layout/calfix/regquiet.py)) |
| PMOS input pair: two fingers of 6 / 1.5 µm → ten of 8 / 1 µm each | `E03_VCO_REG_L` |
| Current source of the amplifier's second stage: one finger of 8 / 1 µm → three | `E03_VCO_REG_L` |
| New cell `E03_REG_CAPS` (260 × 116 µm) with three capacitors: 46 pF from REF to ground and 30 pF from the output to FB filter the noise above 0.1 MHz, and 49 pF at the output keep the regulator stable | In the empty corner left of `E03_DECAP_100P` |

The outline of the used area (778 × 512 µm), the pins and the pads stay the same, and nothing new crosses `ANT`. The new supply wires change the capacitance of `VCTRL` by 0.003 fF, and that of
`VTUNE`, `DAC_M`, `VDD_VCO`, the bias lines and all RF nets not at all. The 3.3 V current rises by 0.04 mA.

## The new regulator

Extracted from the layout, at the lock point of each corner ([`regpex.py`](../build/sim/vco_supply/regpex.py)). In brackets: the regulator of 518dbb59.

| | FF/−40 | TT/27 | TT/50 | SS/50 |
|---|---|---|---|---|
| Noise at 100 kHz (nV/√Hz) | 44 (112) | 47 (124) | 49 (127) | 47 (133) |
| Noise at 1 MHz (nV/√Hz) | 12 (76) | 15 (91) | 16 (95) | 18 (99) |
| Frequency error averaged over a bit, from the regulator (rms; the signal is 180 – 250 kHz) | 46 kHz (146) | 33 kHz (107) | 32 kHz (102) | 24 kHz (82) |
| The same from the VCO's own transistors | 52 kHz | 42 kHz | 41 kHz | 34 kHz |
| Phase noise of both at 1 MHz from the carrier (dBc/Hz) | −90 (−79) | −92 (−81) | −92 (−81) | −94 (−83) |
| `vdd` to VCO supply at 1 MHz | 0.22 (1.7) | 0.34 (2.2) | 0.35 (2.3) | 0.46 (2.7) |
| `vdd` to VCO supply, highest (at 11 – 32 MHz) | 0.7 (5.3) | 0.8 (5.6) | 0.9 (5.7) | 0.9 (4.9) |
| VCO supply after `vdd` jumps by 100 mV in 10 ns | +62 mV (±1.5 V) | +76 mV (−2.0 / +1.0 V) | – | +83 mV (+0.29 V) |

- **Stability:** the phase margin of the regulator's own loop is 64 – 71° at these corners, and 63 – 65° at FF/50, SS/−40 and TT/−40 (schematic).
- **PLL:** the regulator now follows `VCTRL` up to about 0.1 MHz instead of a few MHz. This takes 6 – 9° from the phase margin of the PLL: it is 45° at FF/−40 and 52 – 54° at the other corners
  (54 – 60° before), at a crossover of 8 – 19 kHz ([`pllpm.py`](../build/sim/vco_supply/pllpm.py)).
- **Output range:** unchanged within 0.3 mV from 3.0 to 3.6 V ([`regdc.py`](../build/sim/vco_supply/regdc.py)).
- **Power-up** (`vdd` from 0 to 3.3 V in 100 ns, [`regpup.py`](../build/sim/vco_supply/regpup.py)): the VCO's supply still starts at its upper end, but it leaves it after 0.5 – 0.8 µs instead of 1.2 – 2 µs, dips to
  1.6 – 1.7 V instead of 1.0 – 1.1 V (so the VCO does not nearly stop any more), and reaches its final value after 5 – 10 µs instead of 2 – 2.5 µs. The PLL needs hundreds of µs, so this does not matter.

## Supply current during a packet

The DAC and the logic draw the current of a real packet from the chip's own wires, with wiring resistance, bond wires and the board's capacitors
([`noise8.py`](../build/sim/vco_supply/noise8.py), [`noise9.py`](../build/sim/vco_supply/noise9.py)):

| | FF/−40 | TT/27 | TT/50 | SS/50 |
|---|---|---|---|---|
| Frequency error per 125 ns slot, 518dbb59 (kHz rms) | 687 | 539 | 524 | 406 |
| **This file** | **37** | **25** | **23** | **15** |
| Averaged over a bit, 518dbb59 (kHz rms) | 100 | 80 | 77 | 66 |
| **This file** | **19** | **9** | **7** | **2** |
| Lines at ±16 MHz, 518dbb59 (dBc) | −7 | −10 | −11 | −15 |
| **This file** | **−32** | **−38** | **−39** | **−43** |

A transistor-level run up to the antenna agrees with this model. With the new wires and the old regulator, the first eight slots of a packet at TT/27 have an error of 28 kHz rms (model: 42); with
the old wires it is 315 kHz (model: 331).

## Tests on this file

| Test | FF/−40 | TT/27 | TT/50 | SS/50 |
|---|---|---|---|---|
| RF output, 200 ns (÷33, output follows the VCO) | **Pass** | **Pass** | **Pass** | **Pass** |
| Output power into 100 Ω / line at half the frequency | +3.5 dBm / −34 dBc | +2.3 dBm / −28 dBc | +1.8 dBm / −28 dBc | +0.1 dBm / −17 dBc |
| [Power-up](#power-up), 3 µs | **Pass** | **Pass** | **Pass** | **Pass** |
| [PLL lock](#pll-lock), started with `VCTRL` near its final value | **Pass** | **Pass** | **Pass** | **Pass** |

All layout checks were repeated on this file ([list](signoff_record.md#checks-on-this-file)). The simulations use the netlists of 6c7ca60. In the submitted file, eight Metal3 strips of the new
capacitors are 0.6 µm narrower and a gap in the UART is wider ([why](calibre_drc.md#metal3-strips-wider-than-30-µm)). The circuit is the same: only the nets of the three new capacitors change, by less than 5 fF on nodes with 30 – 80 pF.

Not repeated, because the change does not touch them: [prescaler range and DAC mismatch](extraction_correction.md#tests-on-89f8fb5), [static timing](signoff_tests.md#7-digital).

### Power-up

`vdd` rises from 0 to 3.3 V in 100 ns, and `VCTRL` goes from 0 to about its channel-37 value between 150 and 300 ns. Every node starts at 0 V ([`pup8.sh`](../build/sim/vco_supply/pup8.sh)). The
run passes if the output follows the VCO at the end of 3 µs and the prescaler divides by 33.

| Corner | Output follows the VCO from | Lowest VDD_VCO on the way | VDD_VCO at 3 µs | Output frequency at 3 µs | Output at 3 µs | VCO cycles per prescaler period | Result |
|---|---|---|---|---|---|---|---|
| FF/−40 | 550 ns | 1.59 V | 1.79 V | 2.303 GHz | +1.3 dBm | 33 in all 16 periods | **Pass** |
| TT/27 | 650 ns | 1.68 V | 2.15 V | 2.118 GHz | −1.9 dBm | 33 in all 14 periods | **Pass** |
| TT/50 | 625 ns | 1.71 V | 2.21 V | 2.142 GHz | −2.0 dBm | 33 in all 14 periods | **Pass** |
| SS/50 | 75 ns | 1.74 V | 2.41 V | 1.886 GHz | −4.8 dBm | 33 in all 12 periods | **Pass** |

The VCO's supply is still rising at 3 µs, because the quieter regulator needs 5 – 10 µs to reach its final value. So the output is still below channel 37, and weaker than in the RF output test. The VCO
keeps running on the way: its supply dips to 1.6 – 1.7 V. The old regulator let it fall to 0.9 V at FF/−40.

### PLL lock

The phase detector, charge pump, bias, regulator, loop filter, reference divider and `clk_fdbk` switch are the extracted layout, at transistor level. The VCO and the divide-by-1201 are the same
model as in the [earlier lock runs](extraction_correction.md#pll-lock). `VCTRL` is held 34 – 39 mV below its final value for the first 10 µs, then the loop runs by itself. The phase detector starts
with DN on and the regulator still has to settle, so the output is first far too low and then overshoots.

Each corner ran for 200 µs ([`lock8.sh`](../build/sim/vco_supply/lock8.sh)). A second run continued from the state at the end: same `VCTRL`, same loop filter voltage, same phase error
([`lockR.sh`](../build/sim/vco_supply/lockR.sh)). Where the two runs meet, the phase errors agree within 0.4 ns. The test passes if the output stays within ±50 kHz of 2402 MHz to the end and no clock
cycle is lost after that. Times count from the release of `reset_n`.

| Corner | Lowest / highest offset | Within ±1 MHz from | Within ±50 kHz from | Evaluated until | Offset at the end | `VCTRL` | VDD_VCO | Lost cycles | Result |
|---|---|---|---|---|---|---|---|---|---|
| FF/−40 | −136 / +26 MHz | 109 µs | 218 µs | 290 µs | −2.1 kHz | 0.659 V | 1.831 V | 0 of 67 | **Pass** |
| TT/27 | −85 / +10 MHz | 161 µs | 289 µs | 357 µs | +6.0 kHz | 1.468 V | 2.351 V | 0 of 63 | **Pass** |
| TT/50 | −80 / +10 MHz | 163 µs | 282 µs | 361 µs | +5.9 kHz | 1.564 V | 2.414 V | 0 of 74 | **Pass** |
| SS/50 | −128 / +6 MHz | 179 µs | 334 µs | 367 µs | −5.8 kHz | 2.318 V | 2.904 V | 0 of 28 | **Pass** |

- **Pulses:** from 60 µs on, every cycle has exactly one UP and one DN pulse at all four corners (`build/sim/lock/dnup.py`).
- **The step before lock** is the same as in the [earlier runs](extraction_correction.md#pll-lock): the output stays 0.25 – 0.35 MHz high for 30 – 70 µs, then it drops into lock.
- **FF/−40:** the two runs meet just when the loop drops into lock. This moves the frequency by up to 0.15 MHz for a moment, so the real lock time may be up to 30 µs shorter.
- **Not a cold start:** these runs do not start from 0 V. A cold start on this file is not finished yet; 89f8fb5 passed it at [all four corners](extraction_correction.md#pll-lock).

## What is left

- **The VCO's own noise** is now the largest part. Less noise needs larger transistors in the ring.
- **Lines at ±16 MHz** from the supply current of the logic, through the bond wires: −32 dBc at FF/−40, which is 1 – 2 dB above the BLE in-band limit of −30 dBm before the losses of the
  matching network and filter. The other corners are below the limit.
- **The 3.3 V supply on the board has to be quiet.** At a fixed `VCTRL`, 1 mV of slow noise moves the carrier by 0.4 – 0.8 MHz, and the PLL only corrects what is slower than about 10 kHz. Use a
  low-noise regulator for `vdd` ([test plan](test_plan.md#4-test-board)).
- **The [plots](plots/README.md) of the data transmission and the cold start** were made from 518dbb59 with ideal supplies and without noise.

## Scripts

[`build/sim/vco_supply/`](../build/sim/vco_supply/README.md)
