#!/bin/bash
# after the SS/85 and TT/125 RF corners: (1) 60 us cold start with the on-chip reference (VDD 0 -> 3.3 V in 10 us,
# reset_n at 12 us), (2) pins-only full-chip DC point of the final layout (v_ctrl = VTUNE through 100 kOhm).
cd /foss/designs/pll_compact/sim/lock
nsp() { pgrep -f "ngspice -b t.sp" | wc -l; }
while [ $(nsp) -ge 6 ]; do sleep 30; done            # pgrep sees sh -c + ngspice per run: 3 runs = 6
echo "$(date +%T) start l5_cold_tt"
rm -rf l5_cold_tt
CORNER=tt27 VCO=1.19005e9,2.442,0.611e9 RVCO=2700 COLD=1 REFCHIP=1 UIC=1 FBSHARP=1000 RSHUNT=1e15 TMAX=0.5n \
  LOOPNET=/foss/designs/pll_compact/layout/lm5/pex_loop5/LOOP_PART_rcpex_lin_nd.spice \
  python3 lock.py l5_cold_tt 60 > l5_cold_tt.out 2>&1 &
sleep 60
while [ $(nsp) -ge 6 ]; do sleep 30; done
echo "$(date +%T) start chip_op_final"
(cd ../chip5 && MODE=op python3 chip_tb.py chip_op_final tt27 0 > chip_op_final.out 2>&1)
echo "$(date +%T) done chip_op_final"
wait
echo "$(date +%T) done l5_cold_tt"
echo ALLDONE
