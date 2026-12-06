# Off-chip tank and harmonic filter for the class-C PA on ANT

2026-12-06. Layout: main ad94b28 (EV2 frame, res4 DAC).

The scripts are in [`build/sim/pa_tank`](../build/sim/pa_tank). All of them except the PA checks are linear calculations (Python with numpy and scipy, no ngspice):
- **Tank:** `tank_calc.py`, plus `rt_sweep.py` for lower drain loads.
- **Filter, and the tank retuned with the filter as its load:** `cheb_filter.py`, which writes `filt_n7_0.01dB_2.8GHz.cir`.
- **Checks with the real PA:** `run_tank.sh`. It runs [`build/sim/bars/bars_tank.py`](../build/sim/bars/bars_tank.py), a copy of `bars.py` that takes the tank (and, optionally, the filter netlist) from the environment. Its printed comparisons with the sign-off runs are `tkT_results.txt`, `tkU_results.txt` and `tkF_results.txt`. Like the sign-off scripts, `run_tank.sh` uses paths on the build machine (`/foss/designs/pll_compact`), the extracted layout and the sign-off operating points (`tuneR_<corner>.json`, read by `build/sim/signoff/tvT.py`), so it does not run from a fresh clone ([details](reproduce.md#rebuilding-the-chip-and-the-simulations)).

## Board network

```
                                         VPA 1.5 V  (10 pF + 100 nF to ground right at L_T)
                                            |
                                          L_T 1.2 nH
                                            |
ANT pin --- bond wire 1.2 nH --- board node +--- C_S 1.9 pF ---+-- 3.6 nH --+-- 4.3 nH --+-- 3.6 nH --+--- 50 ohm antenna
                                                               |            |            |            |
                                                            0.8 pF       1.6 pF       1.6 pF       0.8 pF
                                                               |            |            |            |
                                                              GND          GND          GND          GND
                                                  tank         |<------- 7th-order Chebyshev low-pass ------->|
```

| Part | Value | Notes |
|---|---|---|
| L_T, from the board node to VPA | 1.2 nH | 0402, Q of at least 30 at 2.4 GHz. It also carries the PA's DC current, about 7-8 mA. |
| C_S, series | 1.9 pF | 0402 C0G, ±0.05 pF. It is 1.8 pF without the filter. |
| Filter capacitors to ground | 0.8 / 1.6 / 1.6 / 0.8 pF | 0402 C0G, ±0.05 pF, each with its own via to the ground plane |
| Filter inductors, series | 3.6 / 4.3 / 3.6 nH | 0402 wire-wound, highest Q available; the filter loss comes mostly from them |
| VPA decoupling | 10 pF + 100 nF | at the cold end of L_T, which must be an RF ground |

With this network, the real-PA simulations give +3.1 dBm (FF/-40) and +1.8 dBm (TT/50) at the antenna, H2 under -71 dBc and an ANT current of 6.9 - 7.6 mA (see "Tank and filter together").

The bond wire and the pad capacitance are not on the board, and they set the tank tuning more than the board parts do. Fit footprints and retune if they differ from the 1.2 nH and 1.5 pF used here (see "Retuning").

## The PA device is in the layout

- **Device:** XMPA, 16 fingers of nfet_03v3 at 3.125 µm = **50 µm**, L 0.28 µm. Gate D1 (the last inverter of the chain), source VSS, drain PA_DRAIN.
- **In the extracted layout:** the same 16 fingers appear in the RF partition (`layout/trk/out_res4/pex_rf`) and in the full-chip extraction (`sim/chip5/chip_res4`).
- **Connected to ANT:** the E03 LVS netlist connects PA_DRAIN to the `ANT` pin (`Xchain RF_DRV1 vdd vss ANT chain_D1 E03_RF_CHAIN_PA`). LVS of E03: "Circuits match uniquely".

## What sits between the drain and the board

| Part | Value | Where it comes from |
|---|---|---|
| Wiring at PA_DRAIN (ANT strap) | 110 fF | layout extraction |
| PA drain junction + gate-drain | about 44 fF | nfet_03v3 model parameters, averaged over a 0.15 - 2.85 V drain swing |
| ANT pad (asig_5p0) with ESD | 1.5 pF | value used in every simulation; not measured |
| Bond wire | 1.2 nH + 0.2 ohm | value used in every simulation; depends on the package |

The tank capacitor is already there: 1.65 pF of pad and on-chip capacitance at the drain. The board only has to supply the inductance, the DC feed and the coupling to the antenna.

## Tank values (50 ohm antenna, 2.402 GHz, without the filter)

This section is the tank alone, driving the antenna directly. With the filter in place, C_S becomes 1.9 pF (see "Tank with the filter").

```
ANT pin --- bond wire 1.2 nH --- board node --+-- L_T 1.2 nH --- VPA 1.5 V   (10 pF + 100 nF to ground right at this end)
                                              |
                                              +-- C_S 1.8 pF --- 50 ohm antenna
                                              |
                                              +-- (C_trim, not fitted: footprint for retuning)
```

| Part | Value | Notes |
|---|---|---|
| L_T, shunt to VPA | **1.2 nH** (exact 1.21 nH) | 0402 wire-wound or thin-film, Q of at least 30 at 2.4 GHz. Also the DC feed of the PA, about 8 mA. |
| C_S, series to the antenna | **1.8 pF** (exact 1.88 pF) | 0402 C0G, ±0.05 pF. Sets the load and blocks DC. |
| VPA decoupling | 10 pF + 100 nF | at the cold end of L_T. That end must be an RF ground. |

What the drain sees with these parts, from the calculation:

| Frequency | Drain impedance |
|---|---|
| 2.402 GHz (channel 37) | 231 + 6j ohm (exact parts: 224 ohm real) |
| 2.441 GHz | 223 - 37j ohm |
| 2.480 GHz | 203 - 70j ohm |
| 4.804 / 7.206 GHz | 4 - 27j / 1.4 - 15j ohm: the pad capacitance shorts the harmonics |

The drain load of 224 ohm has the same magnitude as the drain load of every sign-off run, but now it is real. In the check with the real PA (see "Check with the real PA"), the tuned tank gives:
- 0.6 - 0.9 dB more output power;
- less PA current, 7.0 - 7.7 mA against the 10 mA rating of the ANT pad;
- a drain peak 0.15 V higher, 3.44 V at FF/-40.

## The board in the simulations is detuned

Every sign-off run used this board:
- 1.70 nH from the board node to VPA = 1.5 V;
- 0.1 pF to ground;
- 20 pF into a **100 ohm** load.

At 2.402 GHz the drain sees **189 - 119j ohm**. That tank resonates the pad but not the 154 fF on chip, so the drain resonance sits at about 2.33 GHz.

Converted to a 50 ohm antenna, the same drain load would be 1.36 nH shunt + 1.29 pF series. The tank above moves the resonance to 2.402 GHz and keeps the impedance magnitude.

Other networks that were computed:

| Network | Parts | Drain at 2.402 GHz | H2 / H3 at the antenna vs the simulations' board |
|---|---|---|---|
| Same load as the simulations | 1.36 nH shunt, 1.29 pF series | 189 - 119j ohm | +2 dB / +2 dB |
| **Tuned (recommended)** | **1.2 nH shunt, 1.8 pF series** | **224 ohm** | **+1 dB / +1 dB** |
| Plain tank | 1.5 nH shunt, DC block straight into 50 ohm | 153 ohm | 0 dB / -1 dB; lower drain swing, more PA current |
| Low-pass match | 2.4 nH shunt, 3.3 nH series + 100 pF DC block | 171 - 123j ohm | -4 dB / -7 dB |

## Retuning: the pad and the bond wire matter more than the parts

The tank resonance moves a lot with the parts that are not on the board:
- ±0.3 pF of pad capacitance shifts it by about ±0.22 GHz;
- ±0.3 nH of bond wire shifts it by about ±0.14 GHz.

Fit the footprints, measure, then pick L_T and C_S from this table. Each row gives a real 224 ohm drain load at 2.402 GHz.

| Pad C | Bond 0.9 nH | Bond 1.2 nH | Bond 1.5 nH |
|---|---|---|---|
| 1.2 pF | 1.70 nH / 1.07 pF | 1.55 nH / 1.38 pF | 1.44 nH / 2.06 pF |
| 1.5 pF | 1.37 nH / 1.22 pF | **1.21 nH / 1.88 pF** | not reachable * |
| 1.8 pF | 1.11 nH / 1.44 pF | 0.98 nH / 3.96 pF | not reachable * |

The table assumes a pure 50 ohm after C_S. With the filter, C_S comes out about 0.1 pF larger: 1.97 pF instead of 1.88 pF at the nominal pad and bond wire. `cheb_filter.py` solves it exactly.

\* A series capacitor can only raise the impedance at the board node. With a long bond wire and a large pad, the board node would need less than 50 ohm. Use the plain tank there (L_T + DC block): with a 1.5 pF pad and a 1.5 nH bond wire it needs 1.21 nH and gives 236 ohm at the drain.

## Harmonics

- **Simulated, tuned tank alone (no filter) with the real PA:** H2 -20 to -24 dBc, H3 -29 to -34 dBc. The sign-off board gave -21 to -25 / -31 to -36 dBc. At the antenna that is H2 about -16 dBm at FF/-40 and -21 dBm at TT/50, and H3 about -25 dBm at FF/-40.
- **Limits:** spurious emissions must stay under about -30 dBm (ETSI). The second harmonic at 4.80 GHz falls in an FCC restricted band, with a limit of about -41 dBm EIRP.
- **What it takes:** no tank alone gets there. A compliant board needs a low-pass filter after C_S, with about 25 dB of rejection at 4.8 GHz plus margin, and some rejection at 7.2 GHz. The low-pass match above gains 4 dB on H2; a dedicated filter is still needed. The next section designs one.

## Harmonic filter: 7th-order Chebyshev low-pass

The filter sits between C_S and the antenna, 50 ohm on both sides. The tank sets the PA's load. The filter has to:
- pass 2.402 GHz with little loss and little reflection;
- block 4.804 and 7.206 GHz.

| Design | |
|---|---|
| Type | Chebyshev low-pass, 7th order, pi form (capacitor to ground at both ends: 4 capacitors, 3 inductors) |
| Ripple | 0.01 dB (return loss 26 dB in the passband) |
| Ripple band edge | 2.8 GHz, 17 % above channel 37, leaving room for part tolerances |
| Prototype values g1 ... g7 | 0.7970, 1.3924, 1.7481, 1.6331, 1.7481, 1.3924, 0.7970 |

| Part | Exact Chebyshev value | Fitted 0402 part |
|---|---|---|
| C1, C7 (ends, to ground) | 0.91 pF | **0.8 pF** |
| L2, L6 | 3.96 nH | **3.6 nH** |
| C3, C5 (to ground) | 1.99 pF | **1.6 pF** |
| L4 (middle) | 4.64 nH | **4.3 nH** |

**Why the fitted parts are smaller.** A capacitor to ground has about 0.5 nH in series: the part, its pads and the via. At 2.4 GHz that makes 1.99 pF look like about 2.4 pF. An inductor has some capacitance across it, which makes it look larger. The fitted values restore the design reactance at 2.402 GHz with these assumed parasitics:
- capacitor: 0.5 nH + 0.15 ohm in series;
- inductor: Q of 35 at 2.4 GHz, 0.1 pF across it.

These are typical numbers, not measured ones. Check them against the vendor's S-parameter files for the chosen parts.

Response of the fitted parts with the assumed parasitics:

| Frequency | Transmission |
|---|---|
| 2.402 GHz (channel 37) | -0.85 dB, return loss 36 dB (filter input 50.6 - 1.4j ohm) |
| 2.4835 GHz (band edge) | -0.92 dB |
| 2.8 GHz | -2.1 dB |
| 3.2 GHz | -14 dB |
| 4.804 GHz (H2) | -75 dB in the model |
| 7.206 GHz (H3) | beyond -100 dB in the model |

The stopband numbers are much more than is needed (about 25 dB at 4.8 GHz), and much more than a real board will show. Coupling between the parts and through the ground limits a real filter long before that. For comparison, the exact Chebyshev filter with ideal parts gives 37 dB at 4.804 GHz and 65 dB at 7.206 GHz.

How the parasitics change it (same parts):

| Capacitor ESL | Inductor C | Inductor Q | Loss at 2.402 GHz | At 4.804 GHz | At 7.206 GHz | Return loss at 2.402 GHz |
|---|---|---|---|---|---|---|
| 0.3 nH | 0.05 pF | 35 | 0.72 dB | 50 dB | > 100 dB | 34 dB |
| 0.4 nH | 0.10 pF | 35 | 0.82 dB | 65 dB | > 100 dB | 34 dB |
| **0.5 nH** | **0.10 pF** | **35** | **0.85 dB** | **75 dB** | **> 100 dB** | **36 dB** |
| 0.7 nH | 0.15 pF | 35 | 1.07 dB | > 100 dB | > 100 dB | 30 dB |
| 0.5 nH | 0.10 pF | 20 | 1.42 dB | 75 dB | > 100 dB | 32 dB |
| 0.5 nH | 0.10 pF | 60 | 0.54 dB | 75 dB | > 100 dB | 41 dB |

- **The match holds:** return loss stays at 30 dB or more across these parasitics, so the tank tuning holds.
- **The loss depends on the inductors:** 0.5 dB at Q 60, 1.4 dB at Q 20. Use high-Q wire-wound inductors.
- **Why not 5th order:** a 5th-order Chebyshev with ideal parts gives at most 31 dB at 4.8 GHz (0.1 dB ripple, 2.6 GHz edge), for the same loss. That is too close to the 25 dB needed, unless the capacitor parasitics happen to help. The 7th order gives 37 dB with ideal parts.

**Board layout of the filter:**
- Give each capacitor to ground its own via, right at the pad. The via is part of the 0.5 nH.
- Place the parts in a straight line on a short 50 ohm line. Keep the filter's input and output apart, and turn neighbouring inductors 90° to each other. Anything that couples across the filter bypasses it.

## Tank with the filter

The filter's input at 2.402 GHz is 50.6 - 1.4j ohm, not exactly 50 ohm, so the tank was solved again with the filter (fitted parts, assumed parasitics) as its load:

| Drain target | Exact L_T / C_S | Standard parts | Drain at 2.402 / 2.441 / 2.4835 GHz |
|---|---|---|---|
| 224 ohm (recommended) | 1.217 nH / 1.966 pF | **1.2 nH / 1.9 pF** | 230 + 9j / 223 - 33j / 200 - 69j ohm |
| 208 ohm (lower load: about 0.4 dB more power, see the PA checks) | 1.235 nH / 2.262 pF | 1.2 nH / 2.1 pF | 219 + 16j / 215 - 23j / 197 - 58j ohm |

On its own, changing C_S from 1.8 pF to 1.9 or 2.1 pF moves H2 and H3 by at most 0.4 dB. The harmonic reduction at the antenna is therefore the filter's rejection.

## Check with the real PA

`run_tank.sh tkT 1.2n 1.8p 50 ff-40 tt50`, run 2026-12-06, simulates 400 ns of the extracted RF partition (`out_res4/pex_rf`) with the real PA. It uses the same deck, layout and operating point as the sign-off runs `rfR_ff-40` / `rfR_tt50`; only the board differs. Those runs sit at the sign-off RF operating point, 5 MHz (FF/-40) and 17 MHz (TT/50) from channel 37.

| | FF/-40, sign-off board | FF/-40, tuned tank | TT/50, sign-off board | TT/50, tuned tank |
|---|---|---|---|---|
| Output frequency | 2.3970 GHz | 2.3987 GHz | 2.4189 GHz | 2.4193 GHz |
| Power into the load | +3.35 dBm (100 ohm) | **+3.91 dBm** (50 ohm) | +1.76 dBm | **+2.65 dBm** |
| H2 / H3 | -21.3 / -30.7 dBc | -19.9 / -29.1 dBc | -25.5 / -35.7 dBc | -23.8 / -34.2 dBc |
| PA current (from VPA, through ANT) | 8.44 mA | **7.68 mA** | 7.53 mA | **6.95 mA** |
| Drain efficiency (P_out / 1.5 V x PA current) | 17 % | 21 % | 13 % | 18 % |
| Peak drain voltage | 3.29 V | **3.44 V** | 2.84 V | 2.98 V |
| 3.3 V supply current | 6.89 mA | 6.89 mA | 6.49 mA | 6.50 mA |
| VDD_VCO, prescaler | 1.802 V, /33 | 1.803 V, /33 | 2.407 V, /33 | 2.408 V, /33 |

- **Power and current:** the tuned tank delivers more power for less PA current. The ANT current stays 2.3 mA or more under the pad's 10 mA rating.
- **Rest of the chip:** the VCO, its regulator, the 3.3 V current and the prescaler do not notice the board change.
- **Drain peak:** it rises to 3.44 V at FF/-40 (sign-off: 3.29 V). The peak comes while the PA is off (gate low), so it stresses the gate oxide and the drain junction, not hot carriers. It stays under the 3.6 V that the chip's 3.3 V devices see at the top of the vdd range to be tested (3.0 - 3.6 V).
- **A lower load does not lower the peak.** `tkU` (1.2 nH + 2.2 pF, drain 208 + 20j ohm) at FF/-40 gives the same peak, 3.45 V, and the same PA current, 7.68 mA, with 0.37 dB more power (+4.28 dBm, H2 / H3 -20.4 / -29.3 dBc). The PA is saturated: its drain swing is set by VPA, not by the load. Only a lower VPA would bring the peak down. A lower load is a way to get about 0.4 dB more power on the board, not a way to reduce the peak.

### Tank and filter together (the recommended board)

`TANK_FILT=filt_n7_0.01dB_2.8GHz.cir run_tank.sh tkF 1.2n 1.9p 50 ff-40 tt50`: the same runs, with the 7th-order filter (fitted parts, assumed parasitics) between C_S and the 50 ohm load.

| | FF/-40, tank alone (1.8 pF) | FF/-40, tank + filter (1.9 pF) | TT/50, tank alone | TT/50, tank + filter |
|---|---|---|---|---|
| Output frequency | 2.3987 GHz | 2.3988 GHz | 2.4193 GHz | 2.4194 GHz |
| Power at the antenna | +3.91 dBm | **+3.06 dBm** | +2.65 dBm | **+1.81 dBm** |
| H2 / H3 | -19.9 / -29.1 dBc | **-71.1 / -80.0 dBc** | -23.8 / -34.2 dBc | **-72.9 / -92.8 dBc** |
| H2 / H3 at the antenna | -16 / -25 dBm | **-68 / -77 dBm** | -21 / -32 dBm | **-71 / -91 dBm** |
| PA current | 7.68 mA | 7.63 mA | 6.95 mA | 6.94 mA |
| Peak drain voltage | 3.44 V | 3.44 V | 2.98 V | 2.99 V |
| 3.3 V supply current | 6.89 mA | 6.89 mA | 6.50 mA | 6.50 mA |
| VDD_VCO, prescaler | 1.803 V, /33 | 1.803 V, /33 | 2.408 V, /33 | 2.408 V, /33 |

- **Power:** the filter costs 0.85 dB, as calculated. At the antenna the chip delivers +3.1 dBm at FF/-40 and +1.8 dBm at TT/50, about the same as the sign-off board's +3.35 / +1.76 dBm into 100 ohm.
- **Harmonics:** in these runs H2 at the antenna is -68 dBm or lower. That is 27 dB under the FCC limit at 4.8 GHz (-41 dBm EIRP with a 0 dBi antenna) and 38 dB under the ETSI -30 dBm. The simulated rejection depends on the assumed part parasitics; a real board will show less, because of coupling around the filter. Check H2 and H3 on the first board with the spectrum analyzer ([test_plan.md](test_plan.md), T6).
- **The PA does not notice the filter:** its current, the drain peak, the VCO and the prescaler are the same as with the tank alone. The filter's input is a good 50 ohm at 2.402 GHz, and the harmonics at the drain are shorted by the pad capacitance whatever the board does.
