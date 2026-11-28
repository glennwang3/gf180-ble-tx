#!/bin/bash
# STA of the ble_tx_uart copy embedded in E03 (2026-11-18 layout, signed off at 4.5..5.5 V) at the chip's 3.3 V supply:
# its own netlist + SPEF + SDC, 7-track liberty at 3.0 / 3.3 / 3.6 V corners.
cd /foss/designs/pll_compact/sim/sta_uart
T=/foss/designs/pll_integration_repo/tapeout/ble_tx_uart
LIB=/foss/pdks/ciel/gf180mcu/versions/7b70722e33c03fcb5dabcf4d479fb0822d9251c9/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/lib
NL=$T/nl/ble_tx_uart.pnl.v
[ -f $NL ] || NL=$T/nl/ble_tx_uart.nl.v
for c in tt_025C_3v30 ss_125C_3v00 ss_n40C_3v00 ff_n40C_3v60 ff_125C_3v60 tt_025C_5v00; do
cat > c_$c.tcl <<TCL
read_liberty $LIB/gf180mcu_fd_sc_mcu7t5v0__$c.lib
read_verilog $NL
link_design ble_tx_uart
read_sdc $T/sdc/ble_tx_uart.sdc
read_spef $T/spef/ble_tx_uart.nom.spef
puts "CORNER $c"
report_worst_slack -max
report_worst_slack -min
report_tns
report_check_types -max_slew -max_capacitance -violators
report_checks -path_delay min -group_path_count 1 -format end
exit
TCL
sta -no_splash -exit c_$c.tcl > r_$c.txt 2>&1
done
grep -hE "CORNER|worst slack|tns" r_*.txt
echo STADONE
