# E03: integrated BLE PLL / TX block (gf180mcuD, 5-metal stack)

Final chip block for the Chipathon 2026 GF180MCU shuttle, team E03: block **`EV2`** (1005 × 605 µm) of the organizers' padframe template, pads N07–N14 in `info.yaml` order.

**2027-01-01: supply of the VCO** ([`docs/vco_supply.md`](../docs/vco_supply.md)). The DAC, the UART and the blocks west of the VCO have their own `vdd` and `vss` wires from the pads, and the
VCO's regulator makes 6 times less noise: five of its transistors are resized, and the new cell `E03_REG_CAPS` holds three capacitors. Before, this noise alone would have broken nearly every packet.
The Metal3 strips of that cell are at most 29.9 µm wide (MSLOT.1); in the first version, 6c7ca60, eight of them were [wider than 30 µm](../docs/calibre_drc.md#metal3-strips-wider-than-30-µm).

**2026-12-31: right capacitances** ([`docs/extraction_correction.md`](../docs/extraction_correction.md)). All earlier post-layout simulations used wrong capacitances: the
wiring, the VCO's varactors and the well of the Schottky diodes. `VTUNE` is now 1.74 V instead of 1.20 V, the RF driver is twice as wide, the first two stages of the RF chain are as
strong as the third, and the chain's feedback resistors are half as long. The RC netlists in `build/pex/` and the results of older layouts below are not valid any more.

**2026-12-30: recheck and clean-up** ([`docs/calibre_drc.md`](../docs/calibre_drc.md#recheck-and-clean-up-2026-12-30)). Two shapes without area and other leftovers in the
file are removed, which changes no mask. 14 strips of substrate taps that had no metal path to `vss` are tied to it. The circuit and its
netlists are unchanged.

**2026-12-25: second Calibre DRC fix** ([`docs/calibre_drc.md`](../docs/calibre_drc.md#second-calibre-run-2026-12-25)). Metal5 covers every MIM
top plate again (MSLOT.9d) and the PA's diffusion carries `Latchup_MK` (IO.0). The circuit and its netlists are unchanged.

**2026-12-19: Calibre DRC fix** ([`docs/calibre_drc.md`](../docs/calibre_drc.md)). The organizers' Calibre run found five rules that the open decks
do not check (MIMTM.10, MSLOT.1, IO.1a1 / a2 / b). All 40 MIM bottom plates are now contacted through Via4 and Metal5, one Metal1 plate has
an opening, and the PA moved by 14 µm and has closed p+ and n-well guard rings. The circuit and its netlists are unchanged
(`layout/calfix/eco_cal.py`). The simulations listed below ran on earlier layouts.

**2026-12-04: DAC mismatch fix.** `E03_DACR4` / `E03_VTN4` replace `E03_DACR2` / `E03_VTN`. A mismatch Monte Carlo of the
extracted DAC put about 80 % of the gain spread on three small poly resistors: RM (DAC_M to VSS, two 1 × 3.2 µm in
parallel) and RVT_0 (VTUNE to VSS, 1 × 4 µm). They are now chains of segments of the original length with the same
resistance (RM 3 × 5.85 × 3.2 µm in series, RVT_0 2 × 1.97 × 4 µm), so the corner and temperature behaviour stays the same
and the area grows 8.8× and 3.9×. The gain spread drops from about 3.0 % to 1.8–2.0 % (σ, at a pessimistic 6 %·µm poly
matching). Nothing else in the layout moved (`layout/trk/build_res4.py`, `layout/trk/export_trk_res4.sh`).

**2026-12-03: moved from the v9 frame (`CV7`, 705 × 1110 µm, `v_ctrl` on N06 by hand strap) to `EV2`**, the block the organizers' DEF template and floorplan use for E03. The circuit is unchanged; only the pin band and the supply / `ANT` / pin straps above the design were redrawn for the new pad positions.

**2026-12-02: the VTUNE DAC's full scale now follows VDD_VCO** (`E03_TRKDAC`, `E03_TRKSEN`, `E03_DACR2`; open issue 3).
The layout is the previous one (791335c) with only this change; the checks below were repeated on it. The corner
sign-off was then run on it (23bd0ec); [`docs/signoff_tests.md`](../docs/signoff_tests.md) lists every test and the layout it ran on.

| Item | Value |
|---|---|
| Process / PDK | **gf180mcuD** (open_pdks 1.0.575-2-g7b70722) |
| Metal stack | 5 metals: Metal1..Metal5, Metal5 = 11 kÅ top metal; MIM option B between Metal4 (bottom plate) and Metal5 (FuseTop + Via4 top contact), device `cap_mim_2f0_m4m5_noshield`. No MetalTop / Via5. |
| DRC decks | GF180MCU KLayout DRC, **variant D**: `gf180mcu_fd_pv` `50cc2fe338c8` (2025-10-20), `0df548b2` (2026-11-17) and the newest `b3eb7dd8` (2026-12-15) |
| Extraction / LVS | magic with the stock gf180mcuD 5LM tech plus the Schottky import fixes of the VCO flow (`layout/lm5/tech/gf180mcuD_sk.tech`, made by `layout/lm5/make_tech.py` from `gf180mcuD.tech`), netgen with `gf180mcuD_setup.tcl` |
| Device models | gf180mcuD ngspice models (`sm141064.ngspice`, `design.ngspice`) |
| Standard cells | `gf180mcu_fd_sc_mcu7t5v0` (LibreLane, PDK gf180mcuD) |
| GDS / top cell | `gds/A01_topcell.gds` / top cell `E03`; every other non-standard cell carries the `E03_` prefix |
| Block frame | layer **0/0**: (0, 0) .. (1005, 605) µm, origin at its lower-left corner. The design (307 µm tall) sits below an 80 µm pin band at the top, with the decoupling capacitor under it. |
| LVS reference | Schematic netlists ([`spice/`](spice/README.md)): `spice/E03_lvs.spice` + `spice/macros/E03_<cell>.spice`; root `lvs_config.json` (`TOP_SOURCE` = `TOP_LAYOUT` = `E03`, `LAYOUT_FILE` `$UPRJ_ROOT/build/gds/A01_topcell.gds`) |

![E03 block, submitted layout](../docs/plots/chip_layout_transparent.png)

## Pins (on the frame's top edge, y = 605 µm; x from its west edge)

The eight `info.yaml` pins (`vss`, `reset_n`, `clk`, `clk_fdbk`, `v_ctrl`, `Tx`, `ANT`, `vdd`) and the pad-control
pins. The organizers' rules make every pad control the project's job (`info.yaml`: "all control signals must be connected").
Nothing but these pins is driven from outside: every bias, the reference, the channel and the tuning DAC are generated
on chip.

**The block is drawn for the organizers' `EV2` block** (padring_chipathon2026 `blocks.data`, floorplan 2026-12-02). Its lower-left corner is at chip (965, 1980) µm. Every pin
on N07–N14 is Metal2 on its pad cell's own terminal, at the same x and the same width, so these pins need no extra routing. The pads sit on a 100 µm pitch and are rotated by
180°. The terminal shapes come from the PDK's pad LEFs. The pin names are the ones the organizers' padframe tool
generates (`clk_fdbk_IN` / `clk_fdbk_OUT` for the bidirectional pad's Y / A). `layout/padpins.py` (`PADFRAME=ev2`) works out the
positions. `layout/ev2fit.py` places the PDK pad cells above the block and checks the names, the terminals and the
connections (23 of 23 pins join their own pad only).

| Pad (cell) | Pins (centre x in µm) | Net / level |
|---|---|---|
| N07 (`dvss`) | `vss` (6 × Metal2, 16.36–88.64) | ground: from the PA ground strap over a 24 µm wide Metal5 bar |
| N08 (`in_c`) | `reset_n` 118.95, `reset_n_PD` 179.48, `reset_n_PU` 183.84 | reset in (pad Y); PU 1, PD 0 |
| N09 (`in_s`) | `clk` 218.95, `clk_PD` 279.48, `clk_PU` 283.85 | 8 MHz clock in (pad Y); PU 0, PD 0 |
| N10 (`bi_t`) | `clk_fdbk_IN` 318.95, `clk_fdbk_OE` 319.68, `clk_fdbk_OUT` 320.41, `clk_fdbk_SL` 321.14, `clk_fdbk_IE` 378.43, `clk_fdbk_PD` 379.48, `clk_fdbk_PDRV1` 381.99, `clk_fdbk_PDRV0` 382.70, `clk_fdbk_PU` 383.85, `clk_fdbk_CS` 386.45 | `IN` = pad Y: PFD feedback input in external mode, strap level during reset. `OUT` = pad A: the 1 MHz divider clock. `OE` is 0 during reset and in external mode, 1 in divider mode; **`IE` = not `OE`**. PU 0, PD 1, CS 1 (Schmitt), SL 1 (slow), PDRV 00 (4 mA) |
| N11 (`asig_5p0`) | `v_ctrl` (8 × Metal2, 430.34–474.66) | **VTUNE** (VCO tuning node, DAC output, 1.74 V) through 100 kΩ |
| N12 (`in_c`) | `Tx` 518.95, `Tx_PD` 579.48, `Tx_PU` 583.84 | UART RX in (pad Y); PU 1, PD 0 |
| N13 (`asig_5p0`) | `ANT` (8 × Metal2, 630.34–674.66) | PA drain (external choke / matching): a straight 6 µm strap from the PA; a 45 × 4 µm bar (Metal2 + Metal3) reaches all eight terminals |
| N14 (`dvdd`) | `vdd` (6 × Metal2, 716.36–788.64) | 3.3 V supply: 14 µm wide Metal5 strap down the block's east side (it never crosses `ANT`) |

The circuit does not move between frames: below the pin band, the signal routing changed only inside `glue_b`. N12's centre
is 2.4 µm west of the `ANT` strap, so only the bar at the top edge is centred on the pad. An 80 µm band
above the design carries the other pins: one Metal4 track per net and a Metal2 stub up to the pad terminal, with a
short Metal5 jumper at each Metal2 source so the long tracks see no gate before Metal5 (antenna). At the `vss` and
`vdd` pads, each terminal has its own Metal2–4 pad with via arrays, and a Metal5 plate joins the six. Except for `ANT`
and `v_ctrl`, only Metal2 on the terminals reaches the last 1 µm of the block.

**Supply wiring, reduced after main 4b021ff.** That layout filled nearly every `vdd` / `vss` overlap with vias, and its
`vdd` wiring crossed `ANT`.

* **`vdd`** comes in from the south: a 14 µm Metal5 strap runs from pad N13 down the block's empty east edge to the
  regulator's `vdd` bar, and up the trunk to the chain. It is nowhere near `ANT`. A Metal4 branch from the strap
  feeds the divider, and through it `glue_b`. `layout/slim_cut5.py` removes the router's old `vdd` entry from the north and
  the Metal4 wire that crossed `ANT` to feed these two.
* **`vss`** must cross `ANT` once (its pad is west of `ANT`, the PA ground east of it): one 24 µm Metal5 bar passes over
  `ANT`, which runs on Metal2 + Metal3 there. The riser runs beside `ANT`. Apart from about 26 µm² at the PA, no other
  `vss` metal is under or over `ANT`.
* **`ANT`** is one straight, 6 µm wide line from the PA to its pad: Metal5 up to y = 1049.8 µm (block), then Metal2 + Metal3
  in parallel, under the pin tracks and the `vss` bar. Its total metal area is 2,081 µm² (4,039 in 0e308ce, 3,945 in
  4b021ff). Until 0e308ce it shifted sideways several times and was up to 19 µm wide. To make room, four signals
  now change from Metal5 to the Metal4 that crosses under `ANT` about 2 µm further west (`layout/slim_cut5.py`).
* **Vias:** arrays are sized for their current, about 2 × its 0.18 mA-per-via limit (1.6 × or more at the pads). Small router
  overlaps keep small arrays.
* **Capacitor:** one wide Metal3 tie, because with several ties the dc supply current also ran through the cell's narrow
  Metal3 joints.
* **Second pair of wires (2027-01-01):** the UART / modulator, the DAC, the phase detector, the charge pump and the bias block have their own wires from the pads. `vdd`: 10 µm of Metal5 beside the
  first strap, through the gap above the 100 pF capacitor and along the loop filter's lower edge. `vss`: 6 µm of Metal5 down over the UART and 9 µm to the DAC's drivers. They do not cross `ANT`
  (`layout/calfix/starwire.py`). The table below is older.

Wiring outside the blocks, and current paths (`layout/pwrstat.py`, `solve5.py`; `sim/bars/slim_results.txt`):

| | Main 4b021ff | now |
|---|---|---|
| `vdd` / `vss` vias (Via1–4) | 17,953 / 19,548 | **1,372 / 3,520** |
| `vdd` / `vss` metal (Metal1–5, µm²) | 24,585 / 68,176 | **12,259 / 25,640** |
| `ANT` vias / metal | 2,165 / 3,945 µm² | **614 / 2,081 µm²** |
| `vdd` metal over or under `ANT` | yes (two crossings) | **none** |
| `vss` directly under / over `ANT`'s Metal2 on Metal1 and Metal3 | 2,682 µm² | **0 µm²** |
| `vss` Metal5 bar over `ANT`'s Metal3 (two layers up) | – | 236 µm² |
| PA ground to `vss` pin | 0.61 Ω | 1.18 Ω |
| Highest `vss` drop (26 mA) / `vdd` drop (14 mA) | 32 / 23 mV | 47 / 46 mV |
| PA drain to `ANT` pin | 0.98 Ω | 1.55 Ω |
| `ANT` capacitance, extracted (to `vdd` / to `vss`) | 390 fF (32 / 346) | **110 fF** (1 / 98) |

**The higher wiring resistance is the trade-off.** At the regulator, the worst-case `vdd` drop is now 22 mV (it was 12 mV).
This matters most at SS/50, which has the least supply margin.

**Channel 37 on this layout** (RC extraction at the pins, 15 ns runs; `sim/signoff/quick37.sh`, `sim/bars/slim_results.txt`):

| | TT/27 | FF/−40 | TT/50 | SS/50 |
|---|---|---|---|---|
| Output frequency (this layout) | 2.406 GHz | 2.435 GHz | 2.434 GHz | 2.402 GHz |
| Carrier, 4b021ff | 468 mV | 552 mV | 435 mV | 343 mV |
| Carrier, 0e308ce | 551 mV | 627 mV | 516 mV | 429 mV |
| **Carrier, now** | **577 mV** | **645 mV** | **543 mV** | **457 mV** |
| Strongest other line, 4b021ff | −26 dB | −32 dB | −25 dB | −13 dB |
| Strongest other line, now | −29 dB | −28 dB (17.0 GHz, 7th harmonic) | −27 dB | −16 dB |

"Strongest other line" leaves out the first five harmonics. Except at FF/−40 now, it is the half-carrier line. All runs held
VDD_VCO at the same value, with 1.2 nH bond wires on `vdd`, `vss` and `ANT`, and the board capacitors. The output follows
the VCO at all four corners. These runs do not test the regulator, settled operation, lock or data transmission. **Every other
simulation in this README used an earlier layout. Sign-off on this layout is not finished.**

Main 608c2a3 was an earlier `EV2` build of an older layout (before the slim supply and the tracking DAC). **Do not use that version.**

### `clk_fdbk`: PFD feedback select (strapped at reset)

The `clk_fdbk` pad can drive the phase detector's feedback input directly, in place of the on-chip divider. With
no spare pin for a select line, the pin's own level picks the mode when `reset_n` rises (`glue_b`):

| `clk_fdbk` when `reset_n` rises | PFD feedback (V input) | `clk_fdbk` pad |
|---|---|---|
| low or open (the pad's weak pull-down) | on-chip integer-N divider | output: the 1 MHz divider clock (OE 1, IE 0, 4 mA, slow slew) |
| held high | the `clk_fdbk` pin (pad Y, Schmitt input) | input (OE 0, IE 1) |

`IE` is always the opposite of `OE` (`glue_b` r3). GlobalFoundries' I/O documentation lists `IE` = `OE` = 1 as
"Disallowed" for this pad, and `IE` was tied to 1 before. With the transistor-level pad cell and `glue_b`, at TT/27,
FF/−40, TT/50 and SS/50, both modes work. When the pad becomes an output, `IE` turns off 0.2–0.3 ns before `OE` turns on,
and the two are never on together (`sim/signoff/strap_pad.py`, `strap_pad_results.txt`).

While `reset_n` is low the pad is an input with its weak pull-down, and a latch follows the pin. The latch holds the
level from the rising edge of `reset_n` until the next reset, so noise on the pin afterwards cannot change the mode.
To use the external mode, hold `clk_fdbk` high (e.g. with a pull-up or the generator's high level) while releasing
`reset_n`, then apply the feedback clock. Pulse `reset_n` low after power-up: the latch has no power-on reset.

### Power, ground and PA wiring

`layout/route5.py` (`supply_slim5`) draws the supply straps and pad connections after routing, and `layout/slim_cut5.py`
removes the `vdd` wires they replace. Two more scripts then add metal and vias on `ANT`, `vss` and `vdd`:
`layout/power_fix5.py` does `ANT`, `vss`, the PA and the driver chain's rails; `layout/supply_fix5.py` does the rest of
`vdd`. Apart from the four layer changes beside `ANT` above, every net except `vdd`, `vss` and `ANT`, and every other
layer, is identical to 4b021ff (`layout/signalxor.py`).

* **PA** (top-level metal over the cell; the cell and its transistors are unchanged): 6 Via1–3 stacks per drain strip
  instead of 1, Metal2 + Metal3 fingers over the source strips, and a Metal1–5 ground landing.
* **`ANT`**: one straight 6 µm strap, Metal5 and then Metal2 + Metal3, up to the 45 µm wide pin bar (was 3.5 µm Metal5 in
  35b0bab).
* **`vss`**: the riser is 4.6 µm Metal5 + Metal2 + Metal3 beside `ANT` (+ Metal1 beside the divider), then 18 µm Metal5. The chain's ground return, which was one Via4,
  now has arrays along the whole rail, and the VCO has a second ground connection.

* **Decoupling capacitor** (`layout/build_decap.py`, placed and wired after routing by `layout/decap_fix5.py`, again only
  `vdd` / `vss` metal outside its own, previously empty area): `vdd` from the regulator's Metal5 bar through one 25 µm wide tie;
  `vss` through a 6 µm Metal5 strap right beside the `vdd` trunk, up to the chain's ground. On the earlier wiring, extracted resistance
  from the transistors of the chain's last three stages to the capacitor: 1.35 Ω on `vdd`, 1.16 Ω on `vss`
  (`verification/supply/caprnet.py`). It was added after the table's current checks below.

**Earlier layouts** (this table and its notes are not for the current wiring). Currents solved on the layout's shapes, Metal1–5 and all vias (`verification/supply/solve5.py`), for an assumed worst
case: 12 mA in the PA, 14 mA from `vdd`, all of it returning on `vss`. On those layouts the simulated PA current on channel 37 was
5.2–6.9 mA (it is **7–9.4 mA** on the current layout); at FF/−40 it is 12–13 mA while the VCO is not running. Limits: PDK tech LEF, DC average (0.18 mA per via,
0.67 mA/µm Metal1–4, 1.5 mA/µm Metal5).

| | Main 35b0bab | After the first fixes (28af651) |
|---|---|---|
| `ANT` pin → PA drain contacts | 4.6 Ω | 1.0 Ω |
| Ground rise at the PA sources / highest anywhere on `vss` | 60 / 165 mV | 20 / 36 mV |
| Highest drop on `vdd` | 25 mV | 25 mV |
| `ANT` vias over the limit (highest current) | all 115 (1.50 mA) | 144, the PA drain stacks (0.26 mA); none up to 8.3 mA |
| `vss` vias over the limit (highest) | 132 (7.2 mA, the chain's one Via4) | 22: 20 inside the VCO cell (0.90 mA), 2 Via4 at its landing (0.20 mA) |
| `vdd` vias over the limit (highest) | 74 (0.53 mA) | 6: two stacks inside the VCO cell (0.53 mA) |
| `ANT` Metal2 that meets the pad's fingers (20.3 µm) | 0 µm: the 3.5 µm end fell between two fingers | 20.1 µm |

An earlier version of this README said no `vdd` Via3 / Via4 was over the limit. That check put each block's current in
at Metal4 / Metal5, so it missed the single Via1–4 stacks of the driver chain's rail below (up to 0.33 mA); they are
fixed now.

**Still over the limit** (average-current checks against the tech LEF, not a foundry electromigration sign-off):

* **PA:** the drain stacks reach 0.18 mA per via at 8.3 mA of PA current, so the 12–13 mA drawn at FF/−40 without the VCO
  is 1.4–1.6 × over (6 per strip is what fits without moving the cell's own stack). The 0.70 µm Metal1 source strips
  carry up to 1.5 × their limit at TT and 2.3 × at 12 mA.
* **Driver chain (inside the cell):** the Metal1 source strips of S3–S7 carry 1.2–2.4 × their limit at TT, 1.7–3.5 ×
  in the worst case. Its signal wiring is not in these checks. By hand, the 0.28 µm Metal2 output columns (limit
  0.19 mA) and single Via1 per drain carry the stage current, about 2 mA in S7: up to ~10 × over. Fixing this means
  redrawing the cell and re-simulating it.
* **VCO (the team's cell, not changed):** its ground ring, 0.4 µm Metal3 / Metal4 (up to 2.8 × its limit at TT, ~4 × in
  the worst case) with single vias (up to 0.63 / 0.90 mA), and the 0.22 µm Metal1 `vdd` neck (one stack: 0.37 / 0.53 mA).
* **Current layout, worst case (12 mA in the PA, 26 mA on `vss`, 14 mA on `vdd`; `sim/bars/slim_results.txt`):**
  * **`ANT` (narrowed to 6 µm) is slightly over some limits on channel 37.** In 45 ns runs with the real regulator the PA draws
    about 7.6 mA at TT/27, 7.5 mA at TT/50, 7.0 mA at SS/50 and 9.4 mA at FF/−40. At FF/−40: Metal5 1.03 ×, Metal2 + Metal3 under
    the `vss` bar 1.2 ×, the Metal2 of one pad finger (4 µm²) 1.4 ×, and the PA drain stacks 1.1 ×. At 8 mA, which is
    above the other corners: one pad finger 1.2 ×, Metal2 + Metal3 at the limit, the rest within it. The PA draws
    12–13 mA at FF/−40 while the VCO is not running. At 12 mA: Metal5 1.3 ×, Metal2 / Metal3 1.5 ×, that finger 1.75 ×,
    and six Via4 1.06 ×. **The `ANT` pad itself is rated for 10 mA.** Commit 791335c's message and its version of this README
    said 6.9 mA was the highest PA current on channel 37. That came from earlier layouts and was wrong.
  * **Other vias:** one `vdd` Via4 is under 1 % over its limit. The rest were already over in main 4b021ff: the PA drain
    stacks and the stacks at the VCO's connections.
  * **`vss` riser beside `ANT`:** 14–28 µm² areas of Metal2 and Metal3 reach 1.1–1.5 × their limit. Where the riser becomes 18 µm
    of Metal5, 78 µm² along its inside edge reach 1.2 ×.
  * **Corners:** Metal5 spots of at most 6 µm² reach 1.4 × on `vss` and `vdd` (1.7 × over 0.4 µm² at the regulator's `vdd`
    landing).
* **`vss` Metal4 link** between the VCO / prescaler ground and the chain, squeezed beside the `CORE_CLK` via: about
  1.6 × its limit over ~11 µm² at TT, ~2.3 × in the worst case.
* Earlier wiring: spots at inside corners, via rows and width changes on all three nets, mostly a few µm² and at most 36 µm²:
  up to 2 × in the worst case.

`verification/supply/` has the checks: `solve5.py` (above; `terms.json` = simulated VCO ground currents, from
`terms.py`), `onlynets.py` (which nets changed between two layouts), `cdiff.py` / `cdiff2.py` (extracted capacitance
changes), and the earlier Metal3–5 checks `grid.py`, `viascan.py` and `jmap.py`. Against 35b0bab, the
capacitance changes are: VCO oscillator nodes ≤ 0.2 fF, the chain input `RF_DRV1` +0.7 fF (nearly all from the
decoupling capacitor's `vss` metal), `VTUNE` +0.4 fF, `CORE_CLK` +0.5 fF, three internal nodes of the chain's last stages
+0.4 fF (the others are back to their 35b0bab values: the `vdd` Metal1–4 beside the chain's rail now starts at y = 42
instead of y = 8, where it loaded the small first stages by up to 0.7 fF; the `vdd` via currents do not change), the PA
gate +2.0 fF, `TAIL_BIAS` +7.3 fF (nearly all to `vss`) and `ANT` +23 fF (1.5 % of a 1.5 pF pad). `ANT`
couples 0.56 fF to `TAIL_BIAS` (was 0.34) and 0.83 fF to `DAC_M` (was 0.42).

**The simulation results in this README were run without this supply resistance:** the RF and loop partitions fed
`vdd` at the regulator, `vss` at the PA and `ANT` below its vias. Use `extract_rf.py` with `PEX_PADS=1` (board
connections at the block's pins) for new RF runs.

## Blocks

| Cell | What |
|---|---|
| `E03_Differential_VCO_LC` | Low-cap Schottky-doubler VCO (the team's delivered layout), doubler MIM re-made as 5LM MIM-B, CORE_CLK fix (AC-coupled self-biased inverter) |
| `E03_RF_CHAIN_PA` | Graded self-biased 7-inverter buffer chain and the 50 µm class-C PA device |
| `E03_32_33_Complete_Prescaler`, `E03_ble_feedback_divider`, `E03_Charge_Pump_FE` | 32/33 prescaler, integer-N divider, charge pump |
| `E03_TS_PFD` | Three-state TSPC PFD with frequency detection (Centurelli et al., Fig. 4) |
| `E03_VCO_REG_L` | 3.3 V VCO supply regulator, VDD_VCO = 1.40 V + 0.65·VCTRL; Ccomp 15.1 pF / Cbuf 2.2 pF MIM-B. Its noise is filtered by `E03_REG_CAPS` |
| `E03_REG_CAPS` | Three capacitors of the regulator, MIM-B over `cap_nmos_03v3` like `E03_DECAP_100P`: 46 pF at REF, 30 pF from the output to FB, 49 pF at the output. 260 × 116 µm, left of `E03_DECAP_100P` |
| `E03_PLL_BIAS` | Charge-pump current and TAIL_BIAS |
| `E03_PLL_LF_L10` | Stacked loop filter, Rz 440 kΩ, C2 143.6 pF, C1 10 pF |
| `E03_ble_tx_uart` | BLE modulator with the one-pin UART (8 MHz clock) |
| `E03_e03_glue_a` | 1 MHz reference (clk / 8), VTUNE DAC data buffers (into `E03_TRKDAC`), pad ties |
| `E03_e03_glue_b` | Divider channel (cfg = 17: 2402 MHz, BLE channel 37), prescaler-output inverter, `clk_fdbk` buffer, ties and `IE` = not `OE`, PFD feedback mux with the reset strap latch |
| `E03_DACR4`, `E03_VTN4` | VTUNE DAC: R-2R ladder and attenuator (RM = 3 × 5.85 × 3.2 µm in series), VTUNE node at 1.74 V (RVT_0 = 2 × 1.97 × 4 µm in series, RVT_1 = 3.25 µm, RVT_2 – 6 = 8.3 µm) |
| `E03_TRKDAC` | The 9 ladder drivers (3.3 V inverter, then an inverter supplied from VREF) and the buffer that makes VREF follow VDD_VCO: NMOS-input amplifier, 5 × 8 µm PMOS output, Miller 22 × 22 µm MIM-B + 5 µm resistor, 32 × 32 µm output capacitor. 161 × 39 µm, east of `glue_a` |
| `E03_TRKSEN` | The buffer's input filter (10 × 20 µm `ppolyf_u_1k`, 22 × 22 µm `cap_nmos_03v3`) beside the VDD_VCO strap, so the long wire to `E03_TRKDAC` carries the filtered node, not VDD_VCO |
| `E03_VCR` | 100 kΩ from VTUNE to the `v_ctrl` pin |
| `E03_DECAP_100P` | `vdd`–`vss` decoupling for the PA driver chain: 101.8 pF at 3.3 V (38.4 pF MIM-B on top of 63.4 pF `cap_nmos_03v3`), 191 × 122 µm, below the regulator (open issue 9) |

## Verification (`gds/A01_topcell.gds`)

| Check | Result |
|---|---|
| DRC, KLayout, variant D, deep: October 2025 rules, `0df548b2` and the newest rules (`b3eb7dd8`) | 0 layout errors with all three. Fill and density are left to the organizers |
| Antenna, variant D, all three rule versions | 0 |
| Magic DRC | No real errors ([details](../docs/calibre_drc.md#klayout-and-magic-drc-2026-12-26)) |
| The organizers' five Calibre rules, re-created in KLayout (`verification/calibre_checks.py`) | 0 in the block, [rechecked on 2026-12-21](../docs/calibre_drc.md#recheck-2026-12-21). Calibre has not been rerun |
| LVS: flat magic extraction (`layout/lm5/tech/gf180mcuD_sk.tech`) vs the [schematic netlists](spice/README.md) in `spice/`, netgen | Circuits match uniquely, 23,428 devices, 12,850 nets, no property errors. **With the PDK's own magic tech file LVS fails on the two Schottky diodes** ([why, and the patch](../docs/integration_notes.md#lvs-schottky-diodes)) |
| Salicide shorts (touching n+ / p+ diffusion; `verification/buttedchk.py`) | None. `verification/buttedtest.py` tests the check on five layouts with known answers |
| 6LM-only layers (MetalTop 53/0, Via5 82/0) | 0 shapes |
| Blocks (VCO, regulator, loop filter, chain + PA, TS_PFD, DAC cells incl. `E03_TRKDAC`, `E03_TRKSEN`, `E03_DACR4`, `E03_VTN4`) | DRC 0 (variant D) and LVS unique each |
| Tracking-DAC change against 791335c (`layout/trk/xor_check.py`) | Every changed shape lies in the new cells, the DAC data-wire channel, the two attenuator strips and the new routes; pad-fit check OK |
| `ble_tx_uart` static timing at the chip's 3.3 V (`sim/sta_uart/sta33.sh`; signed off at 4.5–5.5 V) | setup ≥ +88.6 ns, hold ≥ +0.40 ns at SS/125 3.0 V, SS/−40 3.0 V, TT 3.3 V, FF/−40 3.6 V, FF/125 3.6 V; only 3 ns-limit slew flags at SS/125 3.0 V (worst 4.66 ns, library limit 15.6 ns) |
| Density | Metal2..Metal5 < 30 % of the block; chip-level fill is expected from the integration flow |

Until 2026-12-30 the LVS references of the VCO, the prescaler, the charge pump and the four digital blocks were extractions of these
blocks. They are now schematic netlists ([`spice/README.md`](spice/README.md)).

## Post-layout results

**Pins-only DC point, full chip** (`sim/chip5/`; every device + parasitic C, extracted from the final layout; only
the 8 pins are driven): VTUNE 1.1996 V, `v_ctrl` 1.1877 V into a 10 MΩ probe, all pad-control ties at their levels,
DAC thermometer code D0..D6 high / D7 low. With `clk` static the loop has no reference edges, so VCTRL sits at
2.62 V. The same point with `reset_n` low (`op_strap_lo` / `op_strap_hi`, the `clk_fdbk` pad modelled as the PDK's
bi_t: Y = PAD while OE is 0) gives the same biases (TAIL_BIAS 2.3088 V, CP_IBIAS 0.7143 V, VTUNE 1.1996 V),
`clk_fdbk_OE` 0 and the strap path: with the pin high, the PFD feedback input is 3.3 V while the divider output is 0 V.

**`clk_fdbk` strap** (`sim/lock/strap_summary.txt`, `queue_strap.sh`): loop partition with `glue_b`, pad modelled
per the PDK verilog (PAD = A when OE, Y = PAD), TT/27, on-chip reference, `reset_n` at 2 µs.

| Run | Result |
|---|---|
| Pin open (`s_int`, 100 µs, VCTRL precharged to 1.60 V) | On-chip mode: OE 3.3 V after reset, the pad outputs the 1 MHz divider clock, the PFD feedback is the divider output (+0.9 ns through the mux). Lock as `l5_lock_tt` within 6 mV of VCTRL: crosses 2.402 GHz at ~55 µs, +13.2 MHz at 80 µs, no lost cycles after 60 µs (40 reference / 40 feedback edges). |
| Pin held high until 2.5 µs, then 1 MHz 97 ns ahead of the reference (`s_ext_lead`, 30 µs) | External mode: OE stays 0, the PFD feedback follows the pin (+0.96 ns), DN pulses 97.7 ns per cycle, C2 falls at 0.3 mV/µs. |
| As above, 103 ns behind the reference (`s_ext_lag`) | UP pulses 103.9 ns per cycle, C2 rises at 0.3 mV/µs. |

**RF output after PEX** (`sim/tx_tt/rframp.py`): VCO + doubler, prescaler, buffer chain and the on-chip 50 µm PA,
regulator, bias and all routing, RC-extracted from the 5LM layout (`pex/RF_PART_rcpex.spice`). VCTRL is ramped and
DAC_M is driven through 1 kΩ, so VTUNE comes from the on-chip DAC. The PA drives pad 1.5 pF → bond wire 1.2 nH →
off-chip tank 1.7 nH to VPA 1.5 V ∥ 0.1 pF → 100 Ω.

| Corner | BLE ch37 (2.402 GHz) at | VDD_VCO | P_out | H2 / H3 (no filter) | Prescaler ÷33 |
|---|---|---|---|---|---|
| TT/27 | VCTRL 1.64 V | 2.35 V | +3.7 dBm | −28 / −35 dBc | correct from 1.80 GHz up |
| FF/−40 | VCTRL 0.80 V | 1.82 V | +0.2 dBm | −24 / −28 dBc | correct from 2.00 GHz up |
| TT/125 | VCTRL 1.99 V | 2.60 V | +3.8 dBm | −27 / −34 dBc | correct from 1.76 GHz up |
| SS/85 | VCTRL 2.83 V (top of the sweep: 2.425 GHz at 2.93 V) | 3.075 V (ceiling 3.10 V) | +3.3 dBm | −28 / −39 dBc | correct over 1.92–2.42 GHz |

These runs used an earlier layout (`sim/tx_tt/l5s_rf_*.out`, `queue_l5s.sh`). The earlier runs
(`l5_rf_*.out`) put channel 37 at VCTRL 1.79 V (TT), 0.94 V (FF/−40) and 2.18 V (TT/125) and missed it at SS/85
(2.349 GHz at the top). Those numbers came from a partition with a poor ground: with the digital macros cut out, the
VCO and VTN reached the partition's ground port only through a long resistive detour, and a DC operating point shows
up to 179 mV of ground rise there (VTUNE 1.285 V against 1.1996 V in the full chip). The current routing gives the
VCO a direct top-level ground path: 42 mV of ground rise, VTUNE 1.202 V, and the carrier 130–155 MHz higher at the
same VCTRL.

**Lock with the on-chip reference** (`sim/lock/`, `REFCHIP=1`: glue_a divides the 8 MHz `clk` pin by 8). The runs
use the post-PEX loop partition (TS_PFD, charge pump, bias, regulator, loop filter, glue_a and routing) and a
behavioral VCO from the extracted TT runs. The simulation copy of the loop netlist drops the LibreLane antenna diodes
(`LOOP_PART_rcpex_lin_nd.spice`); with them ngspice stops on "timestep too small". The runs below predate the
`clk_fdbk` strap; `pex/LOOP_PART_rcpex.spice` is now the partition with `glue_b` and the pad ports
(`FDBK_IN FDBK_OE FDBK_OUT PFD_FB` after `CLK_8M RST_N`), and its pin-open lock (`s_int` above) matches `l5_lock_tt`.
The behavioral VCO (ring 1.19005 GHz at VDD_VCO 2.442 V, 0.611 GHz/V) was fitted to the earlier RF partition. On the
layout after that the carrier is ~6 % higher at the same VDD_VCO and the slope ~7 % steeper (0.653 GHz/V), so the loop
settles at a lower VCTRL with nearly the same dynamics.

| Run (TT/27, channel 37) | Result |
|---|---|
| Lock, VCTRL precharged to 1.60 V, `reset_n` at 2 µs, 160 µs (`l5_lock_tt`) | Reference running from 2.4 µs. f_RF starts 106 MHz high, dips 192 MHz low at ~20 µs, crosses 2.402 GHz at ~55 µs and overshoots +13.5 MHz at 80 µs. Then it settles with a ~50 µs time constant (Rz·C2 = 63 µs): +3.2 MHz at 160 µs, VCTRL 1.644 V, VDD_VCO 2.463 V. No lost cycles after 60 µs (100 reference and 100 divider edges). Projected within ±50 kHz at ~365 µs. |
| Cold start: VDD 0 → 3.3 V in 10 µs, no precharge, `reset_n` at 12 µs, 60 µs (`l5_cold_tt`) | Reference running from 12.4 µs. The PFD pumps VCTRL up at 3.3 mV/µs, the rate set by the charge-pump current into C2 (0.47 µA / 143.6 pF); VCTRL is 0.35 V at 56 µs. At that rate the loop reaches channel 37 after roughly 450–700 µs, not simulated. |

## Open issues

1. **Tuning margin at the corners.** Channel 37 is reached at all four simulated corners, but with little margin at
   both ends: SS/85 needs VDD_VCO 3.075 V, 25 mV under the regulator's 3.10 V ceiling (SS/125 not simulated on this
   layout), and FF/−40 settles at VCTRL 0.645 V on 3d9ad43, below the ~0.7 V where the regulator's NMOS-input VCTRL
   buffer starts to turn off (the settled steps still control the frequency down to 0.55 V).
   Since 2026-11-30 the slow corner is SS/50 instead of SS/85 (issue 9): channel 37 needs VDD_VCO about 2.93 V there.
   TT/50 replaces TT/125 as well, so no corner is hotter than 50 °C; the new runs are not done yet.
   Outside issue 9, the SS/85 results in this README are older and use earlier layouts.
2. **Harmonics need an off-chip low-pass** (H2 about −26 dBc, H3 −30 to −36 dBc without one).
3. **GFSK deviation depends on the corner.** On 791335c the modulation index was 0.592 at FF/−40 and 0.370 at SS/50
   (limits 0.45–0.55), mostly because the VCO's MHz/V falls as VDD_VCO rises; no fixed-step DAC fits both. This layout
   makes the DAC full scale follow VDD_VCO (`E03_TRKDAC`). With the extracted DAC partition, the data runs' codes and
   VDD_VCO held at each corner's channel-37 value (`sim/signoff/trkpex.py`): **0.480 at FF/−40, 0.507 at SS/50**,
   TT/27 and TT/50 about 0.50–0.52 (rough: their RF response is not an accepted value), df2/df1 0.92, all bits decoded.
   VTUNE before the packet is unchanged (within 0.8 mV). **Confirmed by the data runs on the file of 2026-12-31: 0.49 – 0.51 at all
   four corners** ([results](../docs/extraction_correction.md#data-transmission)).
4. **FF cycle slip** seen once in the earlier 6-metal FF closed loop: the phase detector's DN output fired twice in one cycle. The lock runs of the files of
   2026-12-31 and [2027-01-01](../docs/vco_supply.md#pll-lock) do not show it: once the loop is close to channel 37, every cycle has exactly one UP and one DN pulse at all four corners (`sim/lock/dnup.py`).
5. **Lock time.** On the file of 2026-12-31 the loop locks at all four corners, 220 µs (FF/−40) to 1.1 ms (SS/50) after reset ([results](../docs/extraction_correction.md#pll-lock)).
   The pump has to charge the loop filter, to a higher voltage on a slower chip. Runs on earlier layouts, with the old capacitances: from a 1.60 V precharge the TT loop
   settles on a ~50 µs tail (±50 kHz projected at ~365 µs), FF/−40 stays within ±150 kHz from about 0.36 ms after reset, and SS/50 needs about 0.9 ms just to reach
   channel 37 (that run ended at 1 ms).
6. **Integration:** this block is drawn for the organizers' `EV2` block (pads N07–N14); every pin sits on its pad terminal. Pad routing drawn for
   earlier pin layouts (e.g. `E03_PAD_ROUTES` in `CHIP13_E03`) is not needed and must not be reused. Chip-level DRC,
   antenna and LVS still need to run. The block has no metal fill.
7. **Current limits:** what is still over the tech-LEF limits is listed under "Power, ground and PA wiring".
8. **The RF table's channel-37 VCTRL values are too high** (the sweeps ran faster than the regulator settles), and its
   SS/85 and FF/−40 VCTRL margins are not valid. Settled steps on the same layout (3d9ad43, `sim/signoff/`) put
   channel 37 at VCTRL 1.474 V (TT/27), 0.645 V (FF/−40) and 1.850 V (TT/125), with VDD_VCO 2.354, 1.822 and 2.600 V and
   +5.3, +6.0 and +4.4 dBm. There is no valid settled run at SS/85.
9. **Bond-wire inductance (simulated; review before tape-out).** With 1.2 nH bond wires on `vdd` and `vss` and no
   on-chip decoupling, the PA driver chain oscillates at 1.8–1.9 GHz and swamps the carrier. At TT its supply swings
   1.9 V peak to peak, up to 4.3 V, even with 0.1 µF + 10 µF on the board: the bond wires sit between the board
   capacitors and the chip. `E03_DECAP_100P` stops this. With the extracted capacitor layout (resistance and
   capacitance, no inductance of the new wiring), 1.2 nH bond wires and the board capacitors, the output follows the VCO
   over 25 ns at all four corners (TT/27, FF/−40, TT/125 and SS/85, on b195f8e; FF/−40 and SS/50 are repeated on
   28af651 below; the VCO was still starting up at TT/27 (1.99 GHz) and TT/125 (2.17 GHz), so **these two were
   not at channel 37**), with 24–40 mV of supply ripple (`sim/bars/decap_real_results.txt`). Screening with
   ideal capacitors: at TT 20 pF oscillates and 30 pF does not; 50 and 100 pF also pass at FF/−40, 50 pF also with 3 nH
   bond wires or 2 Ω in series, and 100 pF at TT over 210 ns (`sim/bars/decap_ideal_results.txt`). Still open:
   * **Slow corner, half-carrier line.** On 2026-11-30 the slow corner was changed from SS/85 to **SS/50**: the chip
     will not be used that hot. At the slow corner the output also carries the VCO's own frequency, half the carrier
     (the driver chain seems to be near its speed limit there).
     **SS/50** (`sim/bars/ss50_results.txt`; 28af651 with the extracted capacitor, 1.2 nH bond wires and the board
     capacitors, 20–25 ns): the output follows the VCO, with 23 mV of supply ripple. Channel 37 needs VDD_VCO about
     2.93 V, 0.17 V under the regulator's 3.10 V ceiling. The VCTRL of these runs (about 2.44 V) is not a settled value:
     the regulator needs several hundred ns. At 2.397 GHz the carrier is 368 mV
     (−1.7 dBm into 100 Ω) and the half-carrier line is 15 dB below it (−19 to −14 dB from 2.33 to 2.41 GHz). Without
     wire inductance it is 599 mV / −20 dB at 2.399 GHz, against 701 mV / −22 dB at 2.409 GHz for 35b0bab: the PA, `vss`
     and capacitor wiring added since then costs about 1.4 dB of carrier or slightly more.
     SS/85, for comparison (25 ns, about 2.40 GHz, no supply or `ANT` wire inductance;
     `sim/bars/ss85_results.txt`): carrier / half-carrier line relative to it 618 mV / −19 dB (4ca4131), 566 / −16 dB
     (35b0bab), 441 / −12 dB (993cc34), 434 / −12 dB (b195f8e), **471 / −13 dB (28af651)**. **The wiring added in 35b0bab
     and 993cc34 costs output power at SS/85.** Of the loss from 35b0bab to b195f8e, the y = 42 change recovers about
     28 %; the cause of the rest is not known. With 1.2 nH bond wires (2.416 GHz): 206 mV / −2.5 dB before this change,
     **237 mV / −4.9 dB (28af651)**. FF/−40 with bond wires does not change (549 mV, about −32 dB).
   * **Output power:** about +1 dBm at TT with bond wires (ideal 100 pF) against about +5 dBm without them (earlier
     layouts); 3 nH costs about 3 dB more. Keep the bond wires short, and use several in parallel on `vss`.
   * **With the VCO stopped, the chain oscillates on its own** at 0.4–0.5 GHz (ideal 50 pF at TT, 50 and 100 pF at
     FF/−40). Once the VCO starts (restarted with a small kick after 10 ns), the output follows it within about 5–8 ns.
     So the chip may transmit unwanted signals at power-up until the VCO runs. The later
     [power-up simulations](../docs/extraction_correction.md#power-up) show them for the first 2 µs.
   * The ground at the PA moves 0.3–0.85 V peak to peak against the board.
   * No full-length run of this layout yet.
10. **Noise of the VCO.** Its small transistors make −92 to −96 dBc/Hz at 1 MHz from the carrier. Together with the regulator, a simple receiver loses an estimated 1 – 8 % of the 128-bit packets at TT
    and SS and half of them at FF/−40 ([estimate](../docs/vco_supply.md)). Less noise needs larger transistors in the ring.



## Files

| Path | Contents |
|---|---|
| `gds/A01_topcell.gds` | Tapeout GDS (self-contained, 0/0 frame) |
| `spice/` | [Schematic netlists](spice/README.md) of the chip and its 19 blocks, used for LVS by the root `lvs_config.json`; the converter for the digital blocks; function tests |
| `layout/` | Build, route, check and export scripts. `lm.py` holds the stack settings (gf180mcuD, 5LM, variant D, magic tech); `route5.py` is the 5LM top-level router; `export_e03.py` writes the tapeout folder; `lm5/` holds the 5LM tech, check scripts, block netlists and pin table; `trk/` holds the tracking-DAC cells and the edit of the 791335c layout |
| `pex/` | gf180mcuD RC extractions of the 5LM layout: `RF_PART` (VCO, chain + PA, prescaler, regulator, bias + routing) and `LOOP_PART` (TS_PFD, charge pump, bias, regulator, loop filter, glue_a, glue_b + routing) |
| `macros/glue/` | glue_a / glue_b RTL, LibreLane configs and hardened GDS / LEF / netlists |
| `macros/ble_tx_uart/` | Gate-level netlist and RTL of [the `ble_tx_uart` version in the chip](macros/ble_tx_uart/README.md) |
| `sim/` | `chip5/` pins-only full chip, `tx_tt/` RF corners, `lock/` lock and cold start, `sta_uart/` UART timing at 3.3 V, `bars/` RF runs with the board at the pins: inductance and bond wires (`tt27_*`, layout 4ca4131), decoupling capacitor (`decap_*_results.txt`), `signoff/` corner tests that passed on the earlier layout 3d9ad43 (Monte Carlo, settled tuning, data, DC), and what did not, `vco_supply/` supply current and regulator noise (2027-01-01) |
| `doc/` | Layout renders of the first 5-metal version, 2026-11-28 (`E03_5LM.png`, `E03_5LM_m4m5.png`). The submitted layout is in [docs/plots/](../docs/plots/README.md#chip-layout) |

The scripts ran in the IIC-OSIC-TOOLS container with absolute paths: the design folder at
`/foss/designs/pll_compact` (= this folder's `layout/`, `sim/`, …) and this repository at
`/foss/designs/pll_integration_repo`.

## Rebuild

From `/foss/designs/pll_compact/layout` in the container:

```
python3 lm5/make_tech.py                                   # gf180mcuD 5LM magic tech + Schottky fixes
python3 build_lf10.py; python3 build_reg.py; python3 build_chain_c.py; python3 build_decap.py; python3 dac/build_dac.py
python3 vco_cc/build_vco_5lm.py; python3 vco_cc/ref_mcud.py   # 5LM VCO + its gf180mcuD LVS reference
python3 ../pfd/build_pfd.py
(cd ../glue/glue_b && librelane --manual-pdk --pdk gf180mcuD --run-tag r3 config.json)   # glue_b: strap, IE = not OE
lm5/iter5.sh       # FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10: route5.py, slim_cut5.py, power_fix5.py, supply_fix5.py, decap_fix5.py + DRC (+ LVS with ITER_LVS=1)
lm5/export5.sh     # tapeout folder (gds/, spice/, lvs_config.json) + LVS, DRC and antenna (variant D)
# tracking DAC (2026-12-02), an edit of that layout (eco_trk.py reads it from lm5/backup_main_791335c):
python3 trk/build_trk.py; python3 trk/build_dacr2.py    # TRKDAC + TRKSEN, DACR2 (+ trk/check_cell.sh <cell>: DRC + LVS)
python3 trk/eco_trk.py; bash trk/check_full.sh          # trk/out/PLL_C5.gds + full DRC / LVS (trk/lvs_trk.py)
bash trk/export_trk.sh                                  # tapeout_e03_trk: E03 + LVS, DRC, antenna, pad fit
bash trk/export_trk_ev2.sh                              # the same in the EV2 frame (lm5/base_ev2)
bash trk/export_trk_res4.sh                             # DAC mismatch fix: trk/build_res4.py cells DACR4 / VTN4 on the EV2 layout
```

Earlier integrations on the 6-metal stack (superseded, not for this shuttle) are in the git history: commits
a347b34 (TS_PFD, C1 10 pF), ac855a7, b418248 and f8b50d8.
