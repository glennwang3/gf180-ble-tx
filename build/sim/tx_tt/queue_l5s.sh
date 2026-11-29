#!/bin/bash
# RF corners on the clk_fdbk-strap layout (layout/lm5/pex_rf5s).  The earlier pex_rf5 partition had up to 179 mV of
# ground rise inside the partition at the VCO / VTN (DC op), pex_rf5s 42 mV: the reroute gives the VCO a direct
# top-level VSS path.  Same sweeps as queue_lm5a.sh.  Log: queue_l5s.log
cd /foss/designs/pll_compact/sim/tx_tt
export RFNET=/foss/designs/pll_compact/layout/lm5/pex_rf5s/RF_PART_rcpex.spice
run() { echo "$(date +%T) start $1"; "${@:2}" > $1.out 2>&1; echo "$(date +%T) done $1"; }
(DACM=0.0549 run l5s_rf_ff-40 python3 rframp.py l5s_rf_ff-40 ff-40 0.55 1.6 1000) &
(DACM=0.0500 run l5s_rf_ss85 python3 rframp.py l5s_rf_ss85 ss85 1.8 2.95 1000) &
(DACM=0.0506 run l5s_rf_tt125 python3 rframp.py l5s_rf_tt125 tt125 1.2 2.6 1000) &
wait
echo ALLDONE
