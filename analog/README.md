# Analog designs

All analog layouts and schematics of the BLE transmitter, gf180mcuD.

| Folder | Contents |
|---|---|
| `e03_5lm/` | The analog blocks as they were on 2026-11-30, 5-metal stack (MIM-B on Metal4 / Metal5). **Several changed later. The blocks in the chip are the cells of `build/gds/A01_topcell.gds`, and their schematic netlists are in [`build/spice/`](../build/spice/README.md).** Each has its LVS netlist of that time: `vco/` low-cap Schottky-doubler VCO (`Differential_VCO_LC`), `regulator/` VCO supply regulator (`VCO_REG_L`), `loop_filter/` (`PLL_LF_L10`), `rf_chain_pa/` buffer chain + PA (`RF_CHAIN_PA`), `ts_pfd/` three-state phase detector (`TS_PFD`), `dac/` VTUNE DAC ladder (`DACR`), VTUNE node (`VTN`) and v_ctrl isolation resistor (`VCR`), `bias/` (`PLL_BIAS`) |
| `pll_blocks/` | The PLL blocks and xschem schematics formerly in `PLL/analog/` (moved here with their history): 32/33 prescaler, integer-N divider and charge pump (the GDS placed in E03), the tri-state phase detector `TS_PFD` (the one in the chip, with its cells and sheets in `phase_detector/cells/`), the early VCO, and the `schematics/` library. The earlier `Phase_Detector_FE`, not used in the final design, is in `team_designs/Phase_detector/` |
| `team_designs/` | The team's design folders: the schematics (`.sch` / `.sym`) and layouts (`.gds` / `.mag`) at the top of each folder (prescalers, charge pump, VCO generations, dividers, doubler, loop filter, phase detectors, ring oscillator, varactor, VCO supply regulator, logic cells, test benches), plus the design schematics kept in subfolders (e.g. `Differential_VCO/dac_moscap_20261116/`, `Diff_VCO_Second_Layout/vco_glayout_diff_buffer/schematic_revision7/`); work, search, backup subfolders and the automation's `source_snapshot.sch` copies are not included |

The digital blocks (BLE modulator / UART, glue logic) are in `build/macros/ble_tx_uart/` and `build/macros/glue/`; the
assembled chip block, the schematic netlists of all blocks and the verification results are in `build/`.

## `vco_auto_layout/low_cap_vco/` - the automated VCO layout in the final GDS

The VCO placed in `A01_topcell.gds` comes from this automated reroute flow
(`Diff_VCO_Second_Layout/low_cap_vco_20261122`): `route_low_cap_vco.py` reroutes the O2P / O3P paths of the A01
short-clock Schottky-doubler VCO (`source_A01.gds`, `source_assembly.json`, `source_rf.spice`),
`screen_low_cap_vco.py` / `check_low_cap_vco.py` / `test_low_cap_vco.py` screen the candidates (extracted capacitance,
P/N mismatch, DRC, doubler pulses), `ranked.json` is the ranking and `delivery/` the selected layout
(`Differential_VCO_low_cap.gds`) with its checks (`LOW_CAP_VCO_README.md`, `delivery/README.md`).  The delivery's DRC
was run on the earlier 6-metal variant D deck; the chip uses it after the 5-metal conversion in
`build/layout/vco_cc/build_vco_5lm.py` (doubler MIM re-made as MIM-B), whose result is `e03_5lm/vco/`.  The
candidate trial folders of the flow (~540 MB) are not included.
