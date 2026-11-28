#!/bin/bash
# 5LM loop lock at TT with the on-chip reference (REFCHIP: glue_a clk / 8 from the 8 MHz clk pin, reset_n released at
# 2 us), behavioral VCO refitted to the 5LM RF partition (sim/tx_tt/l5_rf_tt27: ring 1.19005 GHz at VDD_VCO 2.442 V,
# 0.611 GHz/V), VCTRL / C2 preset to 1.60 V for the first 10 us only.  Starts when the cold-start run has finished.
cd /foss/designs/pll_compact/sim/lock
while pgrep -f "lock.py l5_cold_tt" > /dev/null; do sleep 30; done
echo "$(date +%T) start l5_lock_tt"
CORNER=tt27 VCO=1.19005e9,2.442,0.611e9 RVCO=2700 REFCHIP=1 UIC=1 FBSHARP=1000 RSHUNT=1e15 TMAX=0.5n \
  LOOPNET=/foss/designs/pll_compact/layout/lm5/pex_loop5/LOOP_PART_rcpex_lin.spice \
  python3 lock.py l5_lock_tt 160 1.60 > l5_lock_tt.out 2>&1
echo "$(date +%T) done l5_lock_tt"
