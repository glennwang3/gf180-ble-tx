# E03 sign-off record

This follows the sign-off record and the final gate in the organizers' tapeout checklist
([`gf180mcu_tapeout_checklist.md`](https://github.com/sscs-ose/sscs-chipathon-2026/blob/main/resources/gf180mcu_tapeout_checklist.md)).
**E03 is not signed off yet.** [Open items](#open-items) lists what is left.

## Record

| Item | Value |
|---|---|
| Project | BLE 4.0 LE Transmitter, team E03 (Brown University Group 3) |
| Tapeout / shuttle | SSCS Chipathon 2026, Chip 13 (GF180MCU) |
| Chip file | [`build/gds/A01_topcell.gds`](../build/gds/A01_topcell.gds) (5,967,860 bytes). Layout: commit 791335c |
| SHA-256 | `aa8a655e771ed303b0deba5869298803f08778f35f3ebcc4de9c022520147506` |
| MD5 | `95239193888e19b2ca8b9eadff6df4c5` |
| Top cell | `E03` (236 cells, database unit 0.001 µm, no undefined cells) |
| Size | 705 × 1110 µm (`CV7`), PR boundary on 0/0 |
| GF180MCU option | `gf180mcuD`, KLayout DRC variant D |
| Metal stack / top metal | 5 metals / 11 kÅ Metal5 |
| MIM option | B (between Metal4 and Metal5) |
| PDK | open_pdks `7b70722e33c03fcb5dabcf4d479fb0822d9251c9` (April 2026, unmodified) |
| DRC decks | Current rules: `gf180mcu_fd_pv` `0df548b2ba5a255b6a914b107d89bd7ed1063a39` (2026-11-17). October 2025 rules: `50cc2fe338c8` (2025-10-20), SHA-256 of `run_drc.py` + `rule_decks/*.drc`: `4d05c9d48189a5fed225a568fa70c8280bb44eb4c94543b51dec118f783df28c` |
| LVS | Magic with `build/layout/lm5/tech/gf180mcuD_sk.tech` (the PDK's tech file plus [a Schottky diode fix](integration_notes.md#lvs-schottky-diodes)) and Netgen with the PDK's `gf180mcuD_setup.tcl` |
| Container | `hpretl/iic-osic-tools:chipathon26` (2026.04), image `sha256:b3a754709b6d…` |
| KLayout / Magic / ngspice | 0.30.8 / 8.3.636 / ngspice-46 |
| LibreLane / Yosys / OpenROAD | 3.0.2 / 0.64 / 26Q2-254 |
| Reviewer | **TBD** (team) |
| Sign-off date | **TBD** (team) |

## Status of the final gate

| Gate | Status |
|---|---|
| Final GDS DRC clean | Done: 0 layout errors with the current rules (`0df548b2`) and with the October 2025 rules. Fill and density are in their own row |
| Final GDS LVS clean | **Clean with our tech file, fails with the PDK's own.** Ours matches uniquely (23,375 devices, 12,825 nets, no property errors). The PDK's differs only in the Schottky diodes |
| ERC / latch-up | **Not run** as a separate check. The DRC's connectivity rules are in the result above |
| Antenna clean | Done: 0 errors with both rule versions |
| Density and fill | **Organizers.** The block has no fill, so these rules are not met by the block alone |
| Appendix B (rules not coded) | **Not reviewed** |
| ESD for every pad | **Not reviewed as a whole.** All pads are GF I/O cells. `v_ctrl` has 100 kΩ in series. N06's supply rails depend on how [its pad is integrated](integration_notes.md#block-table-entry) |
| Electromigration and current | Checked with average-current limits. **Some metal is over them**, including `ANT` ([details](../build/README.md#power-ground-and-pa-wiring)) |
| Post-layout simulation | **Not finished.** Only 15 ns channel-37 runs at four corners on this layout. Settled RF, power-up, mismatch, lock and data transmission are still to come |
| Package, pad and bond map | **Organizers** (package) |
| Exact PDK and deck versions frozen | Recorded above. DRC was also run with the current rules, but **the rest of the PDK is older than the organizers' current one** |
| Submitted GDS is the verified GDS | Yes: DRC, antenna, LVS, pad fit and the salicide check all used this file (checksums above) |
| No warnings treated as harmless without review | **Open.** See [Open items](#open-items) |

## Checks on this file

| Check | Result |
|---|---|
| DRC and antenna, current rules (`0df548b2`, all 777 rules, [steps](reproduce.md#current-drc-rules)) | 0 layout errors and 0 antenna errors. The only violations are 32 for fill and density: 24 of DCF.1a and one each of DCF.1b, PL.8, M1.4–M5.4 and MT.3. Two control layouts contain three planted errors, and the rules found all three |
| DRC, October 2025 rules | 0 errors |
| Antenna, October 2025 rules | 0 errors |
| Density, October 2025 rules | 8 whole-chip rules not met: DCF.1b, PL.8, M1.4, M2.4, M3.4, M4.4, M5.4, MT.3. Block coverage: COMP 9.1 %, Poly2 8.8 %, Metal1 10.1 %, Metal2 2.5 %, Metal3 5.3 %, Metal4 9.8 %, Metal5 13.3 % |
| LVS (Magic + Netgen), fresh clone, our tech file | Matches uniquely, and the pin lists are equivalent |
| LVS, fresh clone, the PDK's tech file | **Fails** on the Schottky diodes only |
| Fit with the PDK pad cells (`build/layout/padfit.py`) | 22 of 23 pins connect directly. `v_ctrl` connects once its strap is drawn. DRC of the block with its pads: 580 errors, all CUP.3 in the pads (y ≥ 2873 µm, at least 288 µm above the block) |
| Salicide shorts (`build/verification/buttedchk.py`) | None. No n+ and p+ diffusion touch, and none of the 11,354 diffusion shapes contains both. The check's five control layouts give the right answers |
| Signal wires compared with commit 0e308ce (`build/layout/signalxor.py`) | Outside `vdd`, `vss` and `ANT`, only the four Metal5-to-Metal4 changes beside `ANT` differ. All other layers are identical |
| Digital tests (GitHub Actions) | The `model` and `sim` workflows passed on commit 791335c |

[`reproduce.md`](reproduce.md) has the commands to repeat them.

## Waivers

None are claimed. The CUP.3 errors above are inside the PDK's pad cells, so they belong to the pad ring. The organizers need
to check them when they build the full chip.

## Devices

The extracted layout has these devices, counted before parallel ones are merged. LVS counts 23,375 after merging.

| Device | Count | Used in |
|---|---|---|
| `nfet_05v0` / `pfet_05v0` | 12,149 / 12,277 | Digital standard cells (7-track, 5 V devices) |
| `nfet_03v3` / `pfet_03v3` | 166 / 177 | Analog and RF circuits |
| `cap_nmos_03v3` | 344 | Loop filter and supply capacitor |
| `cap_mim_2f0_m4m5_noshield` | 39 | MIM-B capacitors |
| `ppolyf_u_1k` / `ppolyf_u` | 145 / 8 | Resistors |
| `diode_nd2ps_06v0` / `diode_pd2nw_06v0` | 21 / 21 | Antenna diodes |
| `sc_diode` | 2 | Frequency doubler in the VCO |

## Supplies and speed

| Item | Value |
|---|---|
| Supplies | `vdd` 3.3 V (3.0–3.6 V to be tested, see [T11](test_plan.md)). `ANT` through an external choke from 1.5 V |
| Highest expected average current | `vdd` 14 mA, `ANT` 13 mA (with the VCO off), `vss` 26 mA |
| RF output | 2402 MHz (BLE channel 37), +0.2 to +3.2 dBm into 100 Ω in the 15 ns runs |
| VCO / clock / reference | 1201 MHz / 8 MHz / 1 MHz |
| Simulated corners | TT/27 °C, FF/−40 °C, TT/50 °C, SS/50 °C |

## Open items

**Team**

1. **Export control form.** The organizers ask for `Export_Control_GF_Rev8.2.docx`. The form in this repository is a
   different one, and some answers are blank.
2. **LVS with the PDK's own files.** Agree with the organizers on the Schottky diode fix.
3. **Simulation sign-off** of this layout: settled RF, power-up, mismatch, prescaler range, cold-start lock and data
   transmission at all four corners.
4. **Current limits on `ANT`.** Accept them, or widen the strap.
5. Review Appendix B of the design manual, latch-up, and ESD.
6. A second person should review this package and fill in the reviewer and date above.

**Organizers / Chip 13 integrator** (see [`integration_notes.md`](integration_notes.md))

1. Use `CV7`, not `EV2`, for E03.
2. Draw the `v_ctrl` strap to N06, and decide which supply N06's rails use.
3. Add fill, then run DRC, antenna, density and LVS on the whole chip.
4. Package and pin numbers.
