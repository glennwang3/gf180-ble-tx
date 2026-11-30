#!/bin/bash
# E03 sign-off, second pass (2026-11-30).  The first pass used channel-37 VCTRL values and VCO tables from 1.4 V/us
# sweeps, in which the regulator lags (VDD_VCO ~0.1 V low at the same VCTRL); the f(VDD_VCO) relation of the sweeps
# matches static runs.  So:
#   stair_<c>  sim/signoff/stair.py: static VCTRL staircase on the RF partition -> the static channel-37 VCTRL
#   lockv_<c>  sim/lock/lock.py with VCOVDD (f of VDD_VCO, the loop partition's own regulator), 100 us
#   mc_<c>_s<k> rframp.py Monte Carlo (mismatch on the corner models); metrics in VDD_VCO space are lag-free
#   dc_<c>     pins-only full-chip DC point
# At most 3 ngspice processes on the machine.  Log: queue2.log
S=/foss/designs/pll_compact/sim
LOG=$S/signoff/queue2.log
slot() { while [ "$(jobs -rp | wc -l)" -ge 3 ] || [ "$(pgrep -c -x ngspice)" -ge 3 ]; do sleep 30; done; }
go() {
  local n=$1 d=$2; shift 2
  slot
  echo "$(date '+%m-%d %T') start $n" >> $LOG
  (cd $d && "$@" > $S/signoff/$n.out 2>&1; echo "$(date '+%m-%d %T') done  $n" >> $LOG) &
  sleep 90
}
LOCKENV="REFCHIP=1 UIC=1 FBSHARP=1000 RSHUNT=1e15 TMAX=0.5n FDBK=1 RVCO=2700 LOOPNET=/foss/designs/pll_compact/layout/lm5/pex_loop5s/LOOP_PART_rcpex_lin_nd.spice"
lockv() { go lockv_$1 $S/lock env $LOCKENV CORNER=$1 VCOVDD=$S/lock/vcovdd_$1.txt bash -c "python3 lock.py s6_lock_$1 100 $2 && python3 strap_eval.py s6_lock_$1"; }
stair() { local c=$1 d=$2; shift 2; go stair_$c $S/signoff python3 stair.py stair_$c $c $d "$@"; }
mc() { for k in 1 2 3 4 5 6 7 8 9 10; do
         go mc_$1_s$k $S/tx_tt env RFNET=/foss/designs/pll_compact/layout/lm5/pex_rf5s/RF_PART_rcpex.spice DACM=$2 MC_SEED=$k MC_MODE=m \
            python3 rframp.py mc_$1_s$k $1 $3 $4 400
       done; }
dc() { go dc_$1 $S/chip5 env MODE=op python3 chip_tb.py dc_$1 $1 1; }
echo "$(date '+%m-%d %T') queue2 start" >> $LOG
stair ff-40 0.0549 0.85 0.80 0.75 0.70 0.65 0.60 0.55
lockv ff-40 0.70
stair tt27 0.0511 1.75 1.70 1.65 1.60 1.55 1.50 1.45
lockv tt27 1.45
stair ss85 0.0500 2.85 2.80 2.75 2.70 2.65 2.60 2.55
lockv ss85 2.55
stair tt125 0.0506 2.05 2.00 1.95 1.90 1.85 1.80 1.75
lockv tt125 1.80
mc ff-40 0.0549 0.60 1.10
mc tt27 0.0511 1.40 1.90
mc ss85 0.0500 2.55 2.95
mc tt125 0.0506 1.75 2.25
dc tt27; dc ff-40; dc tt125; dc ss85
wait
echo "$(date '+%m-%d %T') QUEUE2DONE" >> $LOG
