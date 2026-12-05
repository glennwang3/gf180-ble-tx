#!/bin/bash
# full RF data runs on the tracking-DAC layout (main 23bd0ec): FF/-40, SS/50 and TT/27 (tx_trk.py; TT/27 added at the user's
# request 2026-12-02), each waiting for one of the three sign-off slots (slotrun.sh).  VCTRL / IPRE / ICS from tune_<c>.json
# (channel 37 of 791335c: the new layout leaves VTUNE within 0.9 mV), time step 4 ps.  TT/50 runs in so_trk.sh (txT_tt50).
# Log: tx_trk_queue.log
main() {
  local G=/foss/designs/pll_compact/sim/signoff
  cd $G
  say() { echo "$(date '+%m-%d %T') $*" | tee -a $G/tx_trk_queue.log; }
  run() {
    local c=$1
    say "waiting for a slot: txtrk_$c"
    ICS=$(python3 tv.py $c ICS) TMAX=4p bash slotrun.sh python3 tx_trk.py txtrk_$c $c $(python3 tv.py $c VCTRL) $(python3 tv.py $c IPRE) > txtrk_$c.out 2>&1
    say "done txtrk_$c"; tail -8 txtrk_$c.out | sed 's/^/    /' | tee -a $G/tx_trk_queue.log
  }
  run ff-40 &
  sleep 2
  run ss50 &
  sleep 2
  run tt27 &
  wait
  say "TXTRKQUEUEDONE"
}
main "$@"; exit
