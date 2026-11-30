#!/bin/bash
# E03 sign-off at TT/27, FF/-40, TT/125, SS/85 on the clk_fdbk-strap layout (main 3d9ad43).  At most 3 ngspice
# processes on the machine (counted with pgrep, so other runs are included).  Log: queue.log, one line per start / end.
#   lock_<c>  sim/lock/lock.py: loop partition pex_loop5s (+ glue_a / glue_b, clk_fdbk pin open), corner models,
#             behavioral VCO = the corner's transistor-level f_RF(VCTRL) table (vco_<c>.txt from l5s_rf_<c>), on-chip
#             reference, VCTRL precharged 50 mV below the channel-37 value, 100 us
#   tx_<c>    sim/signoff/tx_corner.py: bits 01010011 through glue_a + DACR (extracted) and the RF partition
#   mc_<c>_s<k>  sim/tx_tt/rframp.py, MC_MODE=m (mismatch on the corner's models), seeds 1..10, VCTRL window around ch37
#   dc_<c>    sim/chip5/chip_tb.py MODE=op: pins-only DC point of the whole extracted chip
S=/foss/designs/pll_compact/sim
LOG=$S/signoff/queue.log
# a free slot: fewer than 3 of this queue's jobs running (a tx job runs two ngspice steps back to back) and fewer than
# 3 ngspice processes on the machine
slot() { while [ "$(jobs -rp | wc -l)" -ge 3 ] || [ "$(pgrep -c -x ngspice)" -ge 3 ]; do sleep 30; done; }
go() {   # name dir command...
  local n=$1 d=$2; shift 2
  slot
  echo "$(date '+%m-%d %T') start $n" >> $LOG
  (cd $d && "$@" > $S/signoff/$n.out 2>&1; echo "$(date '+%m-%d %T') done  $n" >> $LOG) &
  sleep 90
}
LOCKENV="REFCHIP=1 UIC=1 FBSHARP=1000 RSHUNT=1e15 TMAX=0.5n FDBK=1 RVCO=2700 LOOPNET=/foss/designs/pll_compact/layout/lm5/pex_loop5s/LOOP_PART_rcpex_lin_nd.spice"
lock() { go lock_$1 $S/lock env $LOCKENV CORNER=$1 VCOTAB=$S/lock/vco_$1.txt bash -c "python3 lock.py s5_lock_$1 100 $2 && python3 strap_eval.py s5_lock_$1"; }
tx() { go tx_$1 $S/signoff env REUSE=1 python3 tx_corner.py tx_$1 $1 $2; }
mc() { for k in 1 2 3 4 5 6 7 8 9 10; do
         go mc_$1_s$k $S/tx_tt env RFNET=/foss/designs/pll_compact/layout/lm5/pex_rf5s/RF_PART_rcpex.spice DACM=$2 MC_SEED=$k MC_MODE=m \
            python3 rframp.py mc_$1_s$k $1 $3 $4 400
       done; }
dc() { go dc_$1 $S/chip5 env MODE=op python3 chip_tb.py dc_$1 $1 1; }
echo "$(date '+%m-%d %T') queue start" >> $LOG
lock tt27 1.59
lock ff-40 0.75
lock ss85 2.78
tx ff-40 0.803
tx ss85 2.830
tx tt27 1.638
lock tt125 1.94
tx tt125 1.989
mc tt27 0.0511 1.40 1.90
mc ff-40 0.0549 0.60 1.10
mc ss85 0.0500 2.55 2.95
mc tt125 0.0506 1.75 2.25
dc tt27; dc ff-40; dc tt125; dc ss85
wait
echo "$(date '+%m-%d %T') QUEUEDONE" >> $LOG
