# E03 tape-out, 5-metal stack, final chip (padring v9) — 2026-11-28

Chipathon 2026 GF180MCU shuttle stack: **5LM** (Metal1..Metal5, 11 kA top metal = Metal5), **MIM option B** between
Metal4 (bottom plate) and Metal5 (FuseTop + Via4 top contact): KLayout DRC variant **D**. The earlier 6LM layouts
(MetalTop / Via5) are obsolete; this GDS contains no MetalTop or Via5 (the D deck would silently ignore them).

| item | value |
|---|---|
| GDS / top cell | `gds/E03.gds` / `E03` (all non-std cells prefixed `E03_`) |
| block frame (PR boundary) | layer **0/0**: (0, 0) .. (705, 1110) um = block type CV7 (NW), origin at its lower-left corner |
| design inside the frame | top 307 um (pins on the frame's top edge, y = 1110), the rest of the frame is empty |
| DRC (variant D, deep) | 0 |
| antenna (variant D) | 0 |
| LVS (flat magic extraction vs `spice/`, netgen) | match uniquely, 23,375 devices, 12,846 nets |
| LVS config | `lvs_config.json` (TOP_SOURCE = TOP_LAYOUT = E03) |
| density | Metal2..Metal5 < 30 % of the block (die-level rule: chip-level fill expected from the integration flow) |

## Pins (all on the top edge, y = 1110 um; x from the frame's west edge)

| pin | layer | x (um) | pad (v9) | net |
|---|---|---|---|---|
| v_ctrl | Metal5 | 6.00 | N06 (borrowed, hand strap) | **VTUNE** (VCO tuning node, DAC output) through 100 kOhm |
| Tx | Metal2 | 21.56 | N11 | UART RX in (pad Y) |
| clk_PU / clk_PD | Metal2 | 293.00 / 299.72 | N09 | 0 / 0 |
| Tx_PU / Tx_PD | Metal2 | 306.44 / 313.16 | N11 | 1 / 0 |
| reset_n_PU / reset_n_PD | Metal2 | 319.88 / 326.60 | N08 | 1 / 0 |
| clk | Metal5 | 338.12 | N09 | 8 MHz clock in (pad Y) |
| reset_n | Metal5 | 344.12 | N08 | reset in (pad Y) |
| vdd | Metal5 | 528.50 | N13 | 3.3 V supply |
| ANT | Metal5 | 555.75 | N12 (~553.5) | PA drain (external choke / matching) |
| vss | Metal5 | 560.40 | N07 | ground (lands on the PA ground strap) |
| clk_fdbk_IN | Metal5 | 568.50 | N10 | pad Y (not used inside E03) |
| clk_fdbk_OUT | Metal2 | 582.14 | N10 | 1 MHz divider output to the pad (A) |
| clk_fdbk_OE/IE/PU/PD/CS/SL/PDRV0/PDRV1 | Metal2 | 586.62 .. 617.98 (4.48 pitch) | N10 | 1 / 0 / 0 / 0 / 0 / 1 / 0 / 0 |

ANT sits under pad N12; the other pins are not in pad order (the pad-to-block routing in the integration flow has to
cross them).  v_ctrl is at the block's top-left corner, the closest point to the borrowed pad N06.

**v_ctrl = VTUNE through 100 kOhm** (the VCR resistor cell, next to the VTUNE stage): reading it with a >= 10 MOhm
probe shifts VTUNE by < 0.3 mV (the PLL re-centres the carrier); the 100 kOhm and the pad capacitance limit the
bandwidth seen at the pin (~150 kHz with 10 pF of probe), and board noise on the pin reaches VTUNE ~32 dB down.

Everything else is generated on chip: TAIL_BIAS / CP_IBIAS (PLL_BIAS), VDD_VCO (VCO_REG_L), VTUNE (VTUNE DAC: glue_a
drivers + DACR + VTN), the 1 MHz reference (glue_a: clk / 8), the divider channel (glue_b: cfg = 17 -> 2402 MHz, BLE
channel 37), the divider clock inverter (glue_b).

## Rebuild (container paths under /foss/designs/pll_compact/layout, LM5=1 is the default)

    python3 build_lf10.py; python3 build_reg.py; python3 build_chain_c.py; python3 dac/build_dac.py
    python3 vco_cc/build_vco_5lm.py; python3 ../pfd/build_pfd.py
    lm5/iter5.sh            # FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10: route5.py + DRC (+ LVS with ITER_LVS=1)
    lm5/export5.sh          # this folder + its checks
