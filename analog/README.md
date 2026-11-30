# Analog designs

All analog layouts and schematics of the BLE transmitter, gf180mcuD.

| Folder | Contents |
|---|---|
| `e03_5lm/` | The analog blocks **as placed in the final chip block** (`build/gds/A01_topcell.gds`, top cell `E03`), 5-metal stack (MIM-B on Metal4 / Metal5), each with its LVS netlist: `vco/` low-cap Schottky-doubler VCO (`Differential_VCO_LC`), `regulator/` VCO supply regulator (`VCO_REG_L`), `loop_filter/` (`PLL_LF_L10`), `rf_chain_pa/` buffer chain + PA (`RF_CHAIN_PA`), `ts_pfd/` three-state phase detector (`TS_PFD`), `dac/` VTUNE DAC ladder (`DACR`), VTUNE node (`VTN`) and v_ctrl isolation resistor (`VCR`), `bias/` (`PLL_BIAS`) |
| `pll_blocks/` | The PLL blocks and xschem schematics formerly in `PLL/analog/` (moved here with their history): 32/33 prescaler, integer-N divider, charge pump and phase detector layouts (the prescaler, divider and charge pump GDS are the ones placed in E03), the early VCO, and the `schematics/` library. **The phase detector here (`Phase_Detector_FE`) is not used in the final design**: the chip uses the tri-state phase detector (`e03_5lm/ts_pfd/`, built from the cells in `team_designs/Tri_State_Phase_Detector/`) |
| `team_designs/` | The team's design folders: the schematics (`.sch` / `.sym`) and layouts (`.gds` / `.mag`) at the top of each folder (prescalers, charge pump, VCO generations, dividers, doubler, loop filter, phase detectors, ring oscillator, varactor, VCO supply regulator, logic cells, test benches); work, search and backup subfolders are not included |

The digital blocks (BLE modulator / UART, glue logic) are in `tapeout/ble_tx_uart/` and `build/macros/glue/`; the
assembled chip block, its LVS reference and the verification results are in `build/`.

## `vco_auto_layout/low_cap_vco/` - the automated VCO layout in the final GDS

The VCO placed in `A01_topcell.gds` comes from this automated reroute flow
(`Diff_VCO_Second_Layout/low_cap_vco_20261122`): `route_low_cap_vco.py` reroutes the O2P / O3P paths of the A01
short-clock Schottky-doubler VCO (`source_A01.gds`, `source_assembly.json`, `source_rf.spice`),
`screen_low_cap_vco.py` / `check_low_cap_vco.py` / `test_low_cap_vco.py` screen the candidates (extracted capacitance,
P/N mismatch, DRC, doubler pulses), `ranked.json` is the ranking and `delivery/` the selected layout
(`Differential_VCO_low_cap.gds`) with its checks (`LOW_CAP_VCO_README.md`, `delivery/README.md`).  The delivery's DRC
was run on the earlier 6-metal variant E deck; the chip uses it after the 5-metal conversion in
`build/layout/vco_cc/build_vco_5lm.py` (doubler MIM re-made as MIM-B), whose result is `e03_5lm/vco/`.  The
candidate trial folders of the flow (~540 MB) are not included.
