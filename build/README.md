# E03: integrated BLE PLL / TX block (gf180mcuD, 5-metal stack)

Final chip block for the Chipathon 2026 GF180MCU shuttle, team E03, block type CV7 (NW corner of padring v9).

| Item | Value |
|---|---|
| Process / PDK | **gf180mcuD** (open_pdks 1.0.575-2-g7b70722) |
| Metal stack | 5 metals: Metal1..Metal5, Metal5 = 11 kÅ top metal; MIM option B between Metal4 (bottom plate) and Metal5 (FuseTop + Via4 top contact), device `cap_mim_2f0_m4m5_noshield`. No MetalTop / Via5. |
| DRC deck | GF180MCU KLayout DRC, **variant D** |
| Extraction / LVS | magic with the stock gf180mcuD 5LM tech plus the Schottky import fixes of the VCO flow (`layout/lm5/tech/gf180mcuD_sk.tech`, made by `layout/lm5/make_tech.py` from `gf180mcuD.tech`), netgen with `gf180mcuD_setup.tcl` |
| Device models | gf180mcuD ngspice models (`sm141064.ngspice`, `design.ngspice`) |
| Standard cells | `gf180mcu_fd_sc_mcu7t5v0` (LibreLane, PDK gf180mcuD) |
| GDS / top cell | `gds/E03.gds` / `E03`; every other non-standard cell carries the `E03_` prefix |
| Block frame | layer **0/0**: (0, 0) .. (705, 1110) µm, origin at its lower-left corner; the design sits in the top 307 µm |
| LVS reference | `spice/E03_lvs.spice` + `spice/macros/E03_<cell>.spice`; root `lvs_config.json` (`TOP_SOURCE` = `TOP_LAYOUT` = `E03`, `LAYOUT_FILE` `$UPRJ_ROOT/build/gds/$TOP_LAYOUT.gds`) |

![E03 block](doc/E03_5LM.png)

## Pins (all on the frame's top edge, y = 1110 µm; x from its west edge)

The eight `info.yaml` pins (`vss`, `reset_n`, `clk`, `clk_fdbk`, `v_ctrl`, `Tx`, `ANT`, `vdd`) and the pad-control
ties. Nothing but these pins is driven from outside: every bias, the reference, the channel and the tuning DAC are
generated on chip.

| Pin | Layer | x (µm) | Pad (v9) | Net / level |
|---|---|---|---|---|
| `v_ctrl` | Metal5 | 6.00 | N06 (borrowed, hand strap) | **VTUNE** (VCO tuning node, DAC output) through 100 kΩ |
| `Tx` | Metal2 | 21.56 | N11 | UART RX in (pad Y) |
| `clk_PU` / `clk_PD` | Metal2 | 293.00 / 299.72 | N09 | 0 / 0 |
| `Tx_PU` / `Tx_PD` | Metal2 | 306.44 / 313.16 | N11 | 1 / 0 |
| `reset_n_PU` / `reset_n_PD` | Metal2 | 319.88 / 326.60 | N08 | 1 / 0 |
| `clk` | Metal5 | 338.12 | N09 | 8 MHz clock in (pad Y) |
| `reset_n` | Metal5 | 344.12 | N08 | reset in (pad Y) |
| `vdd` | Metal5 | 528.50 | N13 | 3.3 V supply |
| `ANT` | Metal5 | 555.75 | N12 | PA drain (external choke / matching) |
| `vss` | Metal5 | 560.40 | N07 | ground (lands on the PA ground strap) |
| `clk_fdbk_IN` | Metal5 | 568.50 | N10 | pad Y (not used inside E03) |
| `clk_fdbk_OUT` | Metal2 | 582.14 | N10 | 1 MHz divider output to the pad (A) |
| `clk_fdbk_OE/IE/PU/PD/CS/SL/PDRV0/PDRV1` | Metal2 | 586.62 .. 617.98 (4.48 pitch) | N10 | 1 / 0 / 0 / 0 / 0 / 1 / 0 / 0 |

`ANT` sits under pad N12. The other pins are not in pad order, so the pad-to-block routing has to cross them.
`v_ctrl` is at the block's top-left corner, the closest point to the borrowed pad N06. Reading it with a ≥ 10 MΩ
probe shifts VTUNE by < 0.3 mV. The 100 kΩ and the pad capacitance limit the pin's bandwidth (~150 kHz with 10 pF),
and board noise on the pin reaches VTUNE about 32 dB down.

## Blocks

| Cell | What |
|---|---|
| `E03_Differential_VCO_LC` | Low-cap Schottky-doubler VCO (the team's delivered layout), doubler MIM re-made as 5LM MIM-B, CORE_CLK fix (AC-coupled self-biased inverter) |
| `E03_RF_CHAIN_PA` | Graded self-biased 7-inverter buffer chain and the 50 µm class-C PA device |
| `E03_32_33_Complete_Prescaler`, `E03_ble_feedback_divider`, `E03_Charge_Pump_FE` | 32/33 prescaler, integer-N divider, charge pump |
| `E03_TS_PFD` | Three-state TSPC PFD with frequency detection (Centurelli et al., Fig. 4) |
| `E03_VCO_REG_L` | 3.3 V VCO supply regulator, VDD_VCO = 1.40 V + 0.65·VCTRL; Ccomp 15.1 pF / Cbuf 2.2 pF MIM-B |
| `E03_PLL_BIAS` | Charge-pump current and TAIL_BIAS |
| `E03_PLL_LF_L10` | Stacked loop filter, Rz 440 kΩ, C2 143.6 pF, C1 10 pF |
| `E03_ble_tx_uart` | BLE modulator with the one-pin UART (8 MHz clock) |
| `E03_e03_glue_a` | 1 MHz reference (clk / 8), VTUNE DAC drivers, pad ties |
| `E03_e03_glue_b` | Divider channel (cfg = 17: 2402 MHz, BLE channel 37), prescaler-output inverter, `clk_fdbk` buffer and ties |
| `E03_DACR`, `E03_VTN` | VTUNE DAC resistor network and VTUNE node |
| `E03_VCR` | 100 kΩ from VTUNE to the `v_ctrl` pin |

## Verification (`gds/E03.gds`)

| Check | Result |
|---|---|
| DRC, KLayout gf180mcuD deck, variant D, deep | 0 |
| Antenna, variant D | 0 |
| LVS: flat magic extraction (gf180mcuD 5LM tech) vs `spice/`, netgen | Circuits match uniquely, 23,375 devices, 12,846 nets |
| 6LM-only layers (MetalTop 53/0, Via5 82/0) | 0 shapes |
| Blocks (VCO, regulator, loop filter, chain + PA, TS_PFD, DAC cells) | DRC 0 (variant D) and LVS unique each |
| `ble_tx_uart` static timing at the chip's 3.3 V (`sim/sta_uart/sta33.sh`; signed off at 4.5–5.5 V) | setup ≥ +88.6 ns, hold ≥ +0.40 ns at SS/125 3.0 V, SS/−40 3.0 V, TT 3.3 V, FF/−40 3.6 V, FF/125 3.6 V; only 3 ns-limit slew flags at SS/125 3.0 V (worst 4.66 ns, library limit 15.6 ns) |
| Density | Metal2..Metal5 < 30 % of the block; chip-level fill is expected from the integration flow |

The VCO's LVS reference (`layout/lm5/vco/ref_5lm.spice`) is its gf180mcuD extraction
(`layout/vco_cc/ref_mcud.py`). That extraction matches the connectivity of the team's delivered VCO uniquely.

## Post-layout results

**Pins-only DC point, full chip** (`sim/chip5/`; every device + parasitic C, extracted from the final layout; only
the 8 pins are driven): VTUNE 1.1996 V, `v_ctrl` 1.1877 V into a 10 MΩ probe, all pad-control ties at their levels,
DAC thermometer code D0..D6 high / D7 low. With `clk` static the loop has no reference edges, so VCTRL sits at
2.62 V.

**RF output after PEX** (`sim/tx_tt/rframp.py`): VCO + doubler, prescaler, buffer chain and the on-chip 50 µm PA,
regulator, bias and all routing, RC-extracted from the 5LM layout (`pex/RF_PART_rcpex.spice`). VCTRL is ramped and
DAC_M is driven through 1 kΩ, so VTUNE comes from the on-chip DAC. The PA drives pad 1.5 pF → bond wire 1.2 nH →
off-chip tank 1.7 nH to VPA 1.5 V ∥ 0.1 pF → 100 Ω.

| Corner | BLE ch37 (2.402 GHz) at | VDD_VCO | P_out | H2 / H3 (no filter) | Prescaler ÷33 |
|---|---|---|---|---|---|
| TT/27 | VCTRL 1.79 V | 2.46 V | +4.3 dBm | −26 / −35 dBc | correct from 1.44 GHz up |
| FF/−40 | VCTRL 0.94 V | 1.93 V | +3.7 dBm | −26 / −30 dBc | correct from 1.71 GHz up |
| TT/125 | VCTRL 2.18 V | 2.71 V | +3.5 dBm | −26 / −36 dBc | correct from 1.63 GHz up |
| SS/85 | **not reached**: 2.349 GHz at VCTRL 2.93 V | 3.10 V (ceiling) | +1.8 dBm at 2.35 GHz | −27 / −43 dBc | correct over 1.86–2.35 GHz |

**Lock with the on-chip reference** (`sim/lock/`, `REFCHIP=1`: glue_a divides the 8 MHz `clk` pin by 8). The runs
use the post-PEX loop partition `pex/LOOP_PART_rcpex.spice` (TS_PFD, charge pump, bias, regulator, loop filter,
glue_a and routing) and a behavioral VCO from the extracted TT runs. The simulation copy of the loop netlist drops
the LibreLane antenna diodes of glue_a (`LOOP_PART_rcpex_lin_nd.spice`); with them ngspice stops on "timestep too
small".

| Run (TT/27, channel 37) | Result |
|---|---|
| Lock, VCTRL precharged to 1.60 V, `reset_n` at 2 µs, 160 µs (`l5_lock_tt`) | Reference running from 2.4 µs. f_RF starts 106 MHz high, dips 192 MHz low at ~20 µs, crosses 2.402 GHz at ~55 µs and overshoots +13.5 MHz at 80 µs. Then it settles with a ~50 µs time constant (Rz·C2 = 63 µs): +3.2 MHz at 160 µs, VCTRL 1.644 V, VDD_VCO 2.463 V. No lost cycles after 60 µs (100 reference and 100 divider edges). Projected within ±50 kHz at ~365 µs. |
| Cold start: VDD 0 → 3.3 V in 10 µs, no precharge, `reset_n` at 12 µs, 60 µs (`l5_cold_tt`) | Reference running from 12.4 µs. The PFD pumps VCTRL up at 3.3 mV/µs, the rate set by the charge-pump current into C2 (0.47 µA / 143.6 pF); VCTRL is 0.35 V at 56 µs. At that rate the loop reaches channel 37 after roughly 450–700 µs, not simulated. |

## Open issues

1. **SS/85 does not reach the BLE band.** The carrier tops out at 2.35 GHz with the regulator at its 3.10 V ceiling
   (SS/125 is worse).
2. **Harmonics need an off-chip low-pass** (H2 about −26 dBc, H3 −30 to −36 dBc without one).
3. **GFSK deviation depends on the corner.** The DAC full scale needs a per-chip calibration.
4. **FF cycle slip** seen once in the earlier 6-metal FF closed loop. It has not been re-run on this layout.
5. **Lock time.** With the on-chip reference the TT loop settles on a ~50 µs tail (±50 kHz projected at ~365 µs
   from a 1.60 V precharge). A cold start is limited by the 0.47 µA pump current, so expect roughly 0.5–0.7 ms.
6. **Integration:** the pins are not in pad order (except `ANT`). The block has no metal fill.

## Files

| Path | Contents |
|---|---|
| `gds/E03.gds` | Tapeout GDS (self-contained, 0/0 frame) |
| `spice/` | LVS reference used by the root `lvs_config.json` |
| `layout/` | Build, route, check and export scripts. `lm.py` holds the stack settings (gf180mcuD, 5LM, variant D, magic tech); `route5.py` is the 5LM top-level router; `export_e03.py` writes the tapeout folder; `lm5/` holds the 5LM tech, check scripts, block netlists and pin table |
| `pex/` | gf180mcuD RC extractions of the 5LM layout: `RF_PART` (VCO, chain + PA, prescaler, regulator, bias + routing) and `LOOP_PART` (TS_PFD, charge pump, bias, regulator, loop filter, glue_a + routing) |
| `macros/glue/` | glue_a / glue_b RTL, LibreLane configs and hardened GDS / LEF / netlists |
| `sim/` | `chip5/` pins-only full chip, `tx_tt/` RF corners, `lock/` lock and cold start, `sta_uart/` UART timing at 3.3 V |
| `doc/` | Layout renders (`E03_5LM.png`, `E03_5LM_m4m5.png`) |

The scripts ran in the IIC-OSIC-TOOLS container with absolute paths: the design folder at
`/foss/designs/pll_compact` (= this folder's `layout/`, `sim/`, …) and this repository at
`/foss/designs/pll_integration_repo`.

## Rebuild

From `/foss/designs/pll_compact/layout` in the container:

```
python3 lm5/make_tech.py                                   # gf180mcuD 5LM magic tech + Schottky fixes
python3 build_lf10.py; python3 build_reg.py; python3 build_chain_c.py; python3 dac/build_dac.py
python3 vco_cc/build_vco_5lm.py; python3 vco_cc/ref_mcud.py   # 5LM VCO + its gf180mcuD LVS reference
python3 ../pfd/build_pfd.py
lm5/iter5.sh       # FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10: route5.py + DRC (+ LVS with ITER_LVS=1)
lm5/export5.sh     # tapeout folder (gds/, spice/, lvs_config.json) + LVS, DRC and antenna (variant D)
```

Earlier integrations on the 6-metal stack (superseded, not for this shuttle) are in the git history: commits
a347b34 (TS_PFD, C1 10 pF), ac855a7, b418248 and f8b50d8.
