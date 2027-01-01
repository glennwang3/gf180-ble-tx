# E03 sign-off record

This follows the sign-off record and the final gate in the organizers' tapeout checklist
([`gf180mcu_tapeout_checklist.md`](https://github.com/sscs-ose/sscs-chipathon-2026/blob/main/resources/gf180mcu_tapeout_checklist.md)).
**E03 is not signed off yet.** [Open items](#open-items) lists what is left.

## Record

| Item | Value |
|---|---|
| Project | BLE 4.0 LE Transmitter, team E03 (Brown University Group 3) |
| Tapeout / shuttle | SSCS Chipathon 2026, Chip 13 (GF180MCU) |
| Chip file | [`build/gds/A01_topcell.gds`](../build/gds/A01_topcell.gds) (14,589,828 bytes). Layout: ad94b28 with the [Calibre DRC fixes](calibre_drc.md) (2026-12-19 and 2026-12-25), the [clean-up](calibre_drc.md#recheck-and-clean-up-2026-12-30) of 2026-12-30, the [changes for the right capacitances](extraction_correction.md) of 2026-12-31 and the [supply of the VCO](vco_supply.md) of 2027-01-01, with [narrower Metal3 strips](calibre_drc.md#metal3-strips-wider-than-30-µm) |
| SHA-256 | `647fa0cce957d8623a76b2e4296db7dc1ab838e6c08a93274a3fd09809c4f7f9` |
| MD5 | `1e0ba2cf6d82377103f2d90a335635c8` |
| Top cell | `E03` (230 cells including `E03`, database unit 0.001 µm, no undefined cells) |
| Size | 1005 × 605 µm (`EV2`), PR boundary on 0/0 |
| GF180MCU option | `gf180mcuD`, KLayout DRC variant D |
| Metal stack / top metal | 5 metals / 11 kÅ Metal5 |
| MIM option | B (between Metal4 and Metal5) |
| PDK | open_pdks `7b70722e33c03fcb5dabcf4d479fb0822d9251c9` (April 2026, unmodified) |
| DRC decks | Newest rules: `gf180mcu_fd_pv` `b3eb7dd810646bf8f6b570626cee62048a799c9f` (2026-12-15). Also run: `0df548b2ba5a255b6a914b107d89bd7ed1063a39` (2026-11-17). October 2025 rules, in the PDK: `50cc2fe338c8` (2025-10-20), SHA-256 of `run_drc.py` + `rule_decks/*.drc`: `4d05c9d48189a5fed225a568fa70c8280bb44eb4c94543b51dec118f783df28c` |
| LVS | Magic with `build/layout/lm5/tech/gf180mcuD_sk.tech` (the PDK's tech file plus [a Schottky diode fix](integration_notes.md#lvs-schottky-diodes)) and Netgen with the PDK's `gf180mcuD_setup.tcl` |
| Container | `hpretl/iic-osic-tools:chipathon26` (2026.04), image `sha256:b3a754709b6d…` |
| KLayout / Magic / ngspice | 0.30.8 / 8.3.636 / ngspice-46 |
| LibreLane / Yosys / OpenROAD | 3.0.2 / 0.64 / 26Q2-254 |
| Reviewer | **TBD** (team) |
| Sign-off date | **TBD** (team) |

## Status of the final gate

| Gate | Status |
|---|---|
| Final GDS DRC clean | **KLayout: done. Calibre: to be rerun by the organizers.** Their second run, on c029088, left 40 results in the block (39 MSLOT.9d, 1 IO.0). The layout is changed for both, and our checks find nothing left in the block ([details](calibre_drc.md)). KLayout: 0 layout errors with the newest rules (`b3eb7dd8`), with `0df548b2` and with the October 2025 rules. Magic: no real errors. Fill and density are in their own row |
| Final GDS LVS clean | **Clean with our tech file, fails with the PDK's own.** Ours matches uniquely (23,428 devices, 12,850 nets, no property errors), also in the [organizers' LVS scripts](reproduce.md#the-organizers-lvs-scripts). The PDK's differs only in the Schottky diodes. Since 2026-12-31 the layout is compared with [schematic netlists](../build/spice/README.md) in every block; before, seven blocks were compared with their own extraction |
| ERC / latch-up | **Connectivity done. Latch-up: the PA's guard rings (IO.1, IO.2) and the distances to the taps (LU.1 – LU.4) pass our own checks** ([details](calibre_drc.md#recheck-2026-12-21)). In a flat extraction every pin is connected and every pad-control output is driven. There is no undriven gate, no net with one connection, no node without a DC path and no floating well ([details](signoff_tests.md#1-layout-checks)). Every substrate tap is [tied to `vss`](calibre_drc.md#recheck-and-clean-up-2026-12-30) through metal |
| Antenna clean | Done: 0 errors with all three rule versions |
| Density and fill | **Organizers.** The block has no fill, so these rules are not met by the block alone |
| Appendix B (rules not coded) | **Partly reviewed** (2027-01-01). Deep n-well, well resistors, length marks of the MIM capacitors, well and substrate taps: met. Guidelines for matched pairs, for contact and via resistance, and the current density in Poly2: not checked |
| ESD for every pad | **Not reviewed as a whole.** All pads are GF I/O cells. `v_ctrl` has 100 kΩ in series |
| Electromigration and current | Checked with average-current limits. **Some metal is over them**, including `ANT` ([details](../build/README.md#power-ground-and-pa-wiring)) |
| Post-layout simulation | **Partly done.** All post-layout runs before 2026-12-31 used wrong capacitances ([details](extraction_correction.md)). With the right values RF output, data transmission, prescaler range, power-up, PLL lock, DAC mismatch and RF mismatch [pass at all four corners](extraction_correction.md#tests-on-89f8fb5) on 89f8fb5. On this file RF output, power-up and PLL lock [were repeated](vco_supply.md#tests-on-this-file) and pass at all four corners, and the noise and supply current of the VCO's regulator were simulated. **Data transmission and a cold start on this file, and pad to pad, have to be repeated** |
| Package, pad and bond map | **Organizers** (package) |
| Exact PDK and deck versions frozen | Recorded above. DRC was also run with the newest rules, but **the rest of the PDK is older than the organizers' current one** |
| Submitted GDS is the verified GDS | Yes: DRC, antenna, LVS, pad fit and the salicide check all used this file (checksums above) |
| No warnings treated as harmless without review | **Open.** See [Open items](#open-items) |

## Checks on this file

| Check | Result |
|---|---|
| DRC and antenna, newest rules (`b3eb7dd8`, all rule decks, [steps](reproduce.md#newest-drc-rules)) | 0 layout errors and 0 antenna errors, the same as with `0df548b2`. The only violations are 33 for fill and density: 26 of DCF.1a and one each of DCF.1b, M1.4–M5.4 and MT.3. Two control layouts contain three planted errors, and the rules found all three |
| DRC, October 2025 rules | 0 errors |
| Magic DRC, full rules | Six rules reported, none of them an error in the drawn layout ([details](calibre_drc.md#klayout-and-magic-drc-2026-12-26)) |
| The rules of the organizers' Calibre runs, re-created in KLayout (`build/verification/calibre_checks.py`) | 0 findings in the block ([details](calibre_drc.md)). Calibre has not been rerun |
| Raw file: shapes without area or drawn twice, points off the 5 nm grid, empty labels and cells (`build/verification/calibre_checks.py`) | Nothing left ([clean-up](calibre_drc.md#recheck-and-clean-up-2026-12-30)) |
| Second implementation of the design rules, and dimensions against the last layout Calibre checked | All within the limits ([details](calibre_drc.md#recheck-and-clean-up-2026-12-30)) |
| Latch-up (LU.1 – LU.4) and Schottky (SK.1 – SK.17) rules, which the KLayout decks do not contain | Pass, with our own scripts ([details](calibre_drc.md#recheck-2026-12-21)) |
| Antenna, October 2025 rules | 0 errors |
| Density, October 2025 rules | Whole-chip rules, not met by the block alone. Coverage: COMP 15.7 %, Poly2 15.0 %, Metal1 17.2 %, Metal2 3.4 %, Metal3 11.4 %, Metal4 17.1 %, Metal5 24.1 % |
| LVS (Magic + Netgen), fresh clone, our tech file | Matches the [schematic netlists](../build/spice/README.md) uniquely, and the pin lists are equivalent. Six mistakes planted in the netlists of 2026-12-31 were all found |
| LVS, fresh clone, the PDK's tech file | **Fails** on the Schottky diodes only |
| Circuit of 6f4cb78 against ad94b28, extracted with the PDK's KLayout LVS deck | The same devices, nets and sizes. The deck needs [a correction](calibre_drc.md#two-tools-that-report-errors-here); without it, 7 MIM capacitors look open |
| Fit with the PDK pad cells (`build/layout/ev2fit.py`) | 23 of 23 pins join their own pad; nothing open or shorted. DRC of the block with its pads: 609 errors, all CUP.3 inside the pad cells |
| Salicide shorts (`build/verification/buttedchk.py`) | None. No n+ and p+ diffusion touch. The check's five control layouts give the right answers |
| Connectivity of 89f8fb5 (`build/verification/audit/erc2.py`) | Every pin connected, every pad-control output driven; 0 undriven gates, 0 nets with one connection, 0 nodes without a DC path, 0 floating wells |
| Same-name labels of 89f8fb5 (Magic `extract unique`) | Identical to the plain extraction: no wires joined only by name |
| Simulation netlist against ad94b28 (`build/verification/audit/lvs2.sh`) | Matches: 23,425 devices, 12,850 nets, all 23 pins on the right nets |
| Shapes of 89f8fb5 compared with ad94b28 (`build/layout/calfix/xor_cal.py`, every drawn layer, flat) | The 12 areas of the Calibre fixes, the areas of the [changes for the right capacitances](extraction_correction.md#what-changed-in-the-layout) and the 14 substrate ties differ. Everything else is identical |
| Full build from ad94b28 (`build/layout/calfix/eco_cal.py`, with all changes up to 2027-01-01) against this file | All 39 layers identical |
| Digital tests (GitHub Actions) | The `model` and `sim` workflows passed on every commit from 791335c to 3988876 |

[`reproduce.md`](reproduce.md) has the commands to repeat them.

## Waivers

None are claimed. The CUP.3 errors above are inside the PDK's pad cells, so they belong to the pad ring. The organizers need
to check them when they build the full chip.

## Devices

The extracted layout has these devices, counted before parallel and series ones are merged. LVS counts 23,428 after merging.

| Device | Count | Used in |
|---|---|---|
| `nfet_05v0` / `pfet_05v0` | 12,149 / 12,277 | Digital standard cells (7-track, 5 V devices) |
| `nfet_03v3` / `pfet_03v3` | 196 / 252 | Analog and RF circuits, tracking-DAC buffer and drivers |
| `cap_nmos_03v3` | 521 | Loop filter, supply capacitor, regulator, tracking DAC |
| `cap_mim_2f0_m4m5_noshield` | 56 | MIM-B capacitors |
| `ppolyf_u_1k` / `ppolyf_u` | 164 / 8 | Resistors |
| `diode_nd2ps_06v0` / `diode_pd2nw_06v0` | 21 / 21 | Antenna diodes |
| `sc_diode` | 2 | Frequency doubler in the VCO |

## Supplies and speed

| Item | Value |
|---|---|
| Supplies | `vdd` 3.3 V. At 3.0 and 3.6 V only the DC point is simulated: SS/50 needs `vdd` ≥ about 3.15 V to reach channel 37 ([details](signoff_tests.md#2-pll-and-rf); [T11](test_plan.md)). `ANT` through an external choke from 1.5 V |
| Highest expected average current | `vdd` 14 mA, `ANT` 13 mA (with the VCO off), `vss` 26 mA (design limits). While transmitting: `vdd` ≤ 7.34 mA, `ANT` ≤ 8.4 mA, `vss` ≤ 15.8 mA ([budget](signoff_tests.md#6-supply-current)) |
| RF output | 2402 MHz (BLE channel 37), +0.1 to +3.5 dBm into 100 Ω |
| VCO / clock / reference | 1201 MHz / 8 MHz / 1 MHz |
| Simulated corners | TT/27 °C, FF/−40 °C, TT/50 °C, SS/50 °C |

## Open items

**Team**

1. **Export control form.** The organizers ask for `Export_Control_GF_Rev8.2.docx`. The form in this repository is a
   different one, and some answers are blank.
2. **LVS with the PDK's own files.** Agree with the organizers on the Schottky diode fix.
3. **Simulation sign-off:** repeat data transmission and the cold start on this file, and repeat pad to pad. Decide whether `vdd` below about
   3.15 V at SS/50 matters ([what is open](signoff_tests.md#8-not-done-failed-or-open)).
4. **Current limits on `ANT`.** Accept them, or widen the strap.
5. Review Appendix B of the design manual, latch-up, and ESD.
6. A second person should review this package and fill in the reviewer and date above.

**Organizers / Chip 13 integrator** (see [`integration_notes.md`](integration_notes.md))

0. Rerun the Calibre DRC on the new file ([`calibre_drc.md`](calibre_drc.md)).
1. Place E03 as `EV2` (pads N07–N14, `info.yaml` order).
2. Add fill, then run DRC, antenna, density and LVS on the whole chip.
3. Package and pin numbers.
