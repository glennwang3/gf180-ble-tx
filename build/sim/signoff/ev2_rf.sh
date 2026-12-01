#!/bin/bash
# RF check of the EV2 build: extraction at the pins, coupling changes against the pushed layout (pex_so_rf = 28af651), and the
# channel-37 runs (VDD_VCO held, 15 ns, bond wires + board capacitors) next to the same runs on 28af651 (f_*)
main() {
  cd /foss/designs/pll_compact/layout
  export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10
  echo "$(date +%T) extract ($(md5sum lm5/PLL_C5.gds | cut -c1-32))"
  rm -rf lm5/pex_ev2_rf
  PEX_OUT=pex_ev2_rf PEX_PADS=1 python3 extract_rf.py > lm5/pex_ev2_rf.log 2>&1; grep -E "PEX_PADS|devices" lm5/pex_ev2_rf.log | cut -c1-200
  cd ../sim/bars
  echo "=== 28af651 -> EV2"; python3 cdiff2.py pex_so_rf pex_ev2_rf 10 2>&1 | grep -E "^coupling|^(ANT|PA_DRAIN|RF_DRV1|D1|CORE_CLK|VTUNE|TAIL_BIAS|VDD_VCO|O[1-4][PN]|VCTRL)\b" | cut -c1-150 | head -26
  export NET_PADS=/foss/designs/pll_compact/layout/lm5/pex_ev2_rf BOARD=1 TFIRST=0.015 LVSS=0.59
  L=("e_tt27 tt27 0.0511 1.00 2.34" "e_ff-40 ff-40 0.0549 0.60 1.82" "e_tt50 tt50 0.0510 1.10 2.42" "e_ss50 ss50 0.0500 1.90 2.93")
  for c in "${L[@]}"; do set -- $c
    ( rm -rf $1; VCOCLAMP=$5 bash ../signoff/slotrun.sh python3 bars.py $1 bond $2 $3 $4 > $1.out 2>&1; echo "$(date +%T) $(python3 quickres.py $1 | sed 's/per 2 ns.*PA ground/PA ground/')" ) &
    sleep 1
  done
  wait
  echo "=== same VDD_VCO: 28af651 (f_*) and EV2 (e_*)"
  for p in "f_tt27_2.34 e_tt27" "f_ff-40_1.82 e_ff-40" "f_tt50_2.42 e_tt50" "f_ss50_2.93 e_ss50"; do python3 speccmp.py $p; done
  echo EV2RFDONE
}
main "$@"; exit
