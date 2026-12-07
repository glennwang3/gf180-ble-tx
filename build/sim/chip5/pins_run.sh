#!/bin/bash
# pins_run.sh (2026-12-06): pins-only full-chip transients of the tapeout circuit (chip_res4 = E03 8cf84dbb, LVS-checked in
# audit_1206/lvs_sim.report): vdd ramp 0 -> 3.3 V in 1 us, reset_n released at 2 us, 6 us in total; nothing inside the
# chip is driven or preset (uic from 0 V everywhere); SEG=0.5: wave.raw rewritten every 0.5 us.
# LINCAP=2 (12-07): MOS capacitors as moscap_series.py (the PDK C(V)); the PDK C= form stopped pinsP_tt27 at 924 ns.  slotrun.sh: at most 3 simulations at a time.
# CLKTRK=1 (12-07, run letter C): the 8 MHz clock's high level follows vdd during the ramp.  Run R (clock fixed at 3.3 V,
# 0.25 V above the ramping vdd) stopped with "timestep too small" at 924 ns (TT/27) and 930 ns (TT/50, SS/50); pinsC_tt27 runs past it.
cd /foss/designs/pll_compact/sim/chip5
for c in "$@"; do
  ( SEG=0.5 KLU=1 LINCAP=2 CLKTRK=1 CHIPNET=/foss/designs/pll_compact/sim/chip5/chip_res4/chip_cpex.spice \
      bash /foss/designs/pll_compact/sim/signoff/slotrun.sh python3 chip_tb.py pinsC_$c $c 6 > pinsC_$c.out 2>&1
    echo "$(date "+%m-%d %T") done pinsC_$c" >> pins_run.log ) &
  sleep 5
done
wait
echo PINSDONE >> pins_run.log
