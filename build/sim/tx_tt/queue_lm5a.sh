#!/bin/bash
# 5LM verification, part A (2026-11-28): RF partition (layout/lm5/pex_rf5: VCO + chain + prescaler + regulator + bias +
# VTN + routing, extracted RC) with the on-chip VTUNE stage (DAC_M at the code-0 level through 1 kOhm), VCTRL sweeps
# across the band at the corners; and a pins-only full-chip speed trial (sim/chip5).  Log: queue_lm5a.log
cd /foss/designs/pll_compact/sim/tx_tt
export RFNET=/foss/designs/pll_compact/layout/lm5/pex_rf5/RF_PART_rcpex.spice
run() { echo "$(date +%T) start $1"; "${@:2}" > $1.out 2>&1; echo "$(date +%T) done $1: $(tail -3 $1.out | tr '\n' ' ' | cut -c1-200)"; }
(DACM=0.0511 run l5_rf_tt27 python3 rframp.py l5_rf_tt27 tt27 0.9 2.3 1000) &
(DACM=0.0549 run l5_rf_ff-40 python3 rframp.py l5_rf_ff-40 ff-40 0.55 1.6 1000) &
(cd ../chip5 && run chip_trial python3 chip_tb.py chip_trial tt27 0.03) &
wait
(DACM=0.0500 run l5_rf_ss85 python3 rframp.py l5_rf_ss85 ss85 1.8 2.95 1000) &
(DACM=0.0506 run l5_rf_tt125 python3 rframp.py l5_rf_tt125 tt125 1.2 2.6 1000) &
wait
echo ALLDONE
