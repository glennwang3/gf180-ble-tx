#!/bin/bash
# dcv_run.sh (2026-12-06): pins-only full-chip DC operating points (as dcR_<c>) at vdd 3.0 and 3.6 V, all four corners:
# bias levels, VDD_VCO ceiling and supply current away from 3.3 V.  PRIO=1: next free slot, at most 3 simulations.
cd /foss/designs/pll_compact/sim/chip5
for v in 3.0 3.6; do for c in ss50 tt27 tt50 ff-40; do
  t=dcV${v/./}_$c
  ( PRIO=1 KLU=1 MODE=op CHIPNET=/foss/designs/pll_compact/sim/chip5/chip_res4/chip_cpex.spice \
      bash /foss/designs/pll_compact/sim/signoff/slotrun.sh python3 chip_tb.py $t $c 1 $v > $t.out 2>&1
    echo "$(date "+%m-%d %T") done $t" >> dcv_run.log ) &
  sleep 3
done; done
wait
echo DCVDONE >> dcv_run.log
