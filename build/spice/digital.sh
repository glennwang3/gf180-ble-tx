#!/bin/bash
# Writes the four digital netlists of build/spice/macros from their gate-level Verilog netlists.   digital.sh OUTPUT_DIR
main() {
  set -eu
  ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd); OUT=${1:?output folder}
  LIB=${PDK_ROOT:?}/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice
  one() { # name, netlist (path in the repository), source (path in the repository), what it is, ports
    python3 "$ROOT/build/spice/nl2spice.py" "$ROOT/$2" "$LIB" "$OUT/E03_$1.spice" "E03_$1" "$5" \
      "E03_$1: $4" \
      "Schematic (gate-level) netlist, LVS source of the GDS cell with the same name.  Not extracted from the layout." \
      "Made by build/spice/nl2spice.py from $2 (RTL: $3)." \
      "Cells: \$PDK_ROOT/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice"
  }
  bits() { local i s=""; for ((i = $2; i <= $3; i++)); do s="$s $1[$i]"; done; echo "$s"; }
  one ble_feedback_divider analog/pll_blocks/integer_n_divider/ble_feedback_divider_routed.v \
      analog/pll_blocks/integer_n_divider/ble_feedback_divider.v "integer-N feedback divider that also controls the 32/33 prescaler" \
      "VDD VSS cfg_divider[0] cfg_divider[3] cfg_divider[4] cfg_divider[5] clk_feedback clk_prescaled modulus_33 cfg_divider[1] cfg_divider[2] rst_n"
  one e03_glue_a build/macros/glue/glue_a/final/nl/e03_glue_a.nl.v build/macros/glue/glue_a/rtl/e03_glue_a.v \
      "1 MHz reference divider, DAC code drivers and fixed pad settings" \
      "VDD VSS clk$(bits fine_code 0 7) ref_1m rst_n clk_pd clk_pu$(bits dac_d 0 7) dac_dt rst_pd rst_pu tx_pd tx_pu"
  one e03_glue_b build/macros/glue/glue_b/final/nl/e03_glue_b.nl.v build/macros/glue/glue_b/rtl/e03_glue_b.v \
      "channel setting, prescaler output inverter and the clk_fdbk pin logic" \
      "VDD VSS$(bits cfg 0 5) fb_1m fdbk_cs fdbk_ie fdbk_in fdbk_oe fdbk_out fdbk_pd fdbk_pdrv0 fdbk_pdrv1 fdbk_pu fdbk_sl prescaled prescaled_n pfd_fb rst_n"
  one ble_tx_uart build/macros/ble_tx_uart/ble_tx_uart.nl.v build/macros/ble_tx_uart/rtl "BLE packet modulator with UART input" \
      "VDD VSS air_bit clk code_valid rst_n sym_strobe$(bits fine_code 0 7) uart_rx"
}
main "$@"; exit
