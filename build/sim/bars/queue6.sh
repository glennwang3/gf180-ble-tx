#!/bin/bash
# RF runs on the NEW layout (ANT / VSS / PA wiring reinforced: pex_rf8_*), in place of queue5's runs that had not started.
# queue5's scheduler is stopped; its running jobs keep their slots until they end (or are stopped by hand).
# The transmission runs (signoff/tx37_*) stay paused until every bars run has finished; they are resumed at the end or if
# this script exits for any reason.  At most 3 RUNNING (not paused) ngspice processes.  Log: queue6.log
cd /foss/designs/pll_compact/sim/bars
LOG=queue6.log
say() { echo "$(date '+%m-%d %T') $*" >> $LOG; echo "$(date '+%m-%d %T') $*"; }
pids() { for p in $(pgrep -x ngspice); do case "$(readlink /proc/$p/cwd)" in $1) echo $p;; esac; done; }
resume() { for p in $(pids '*/sim/signoff/tx37_*'); do kill -CONT $p && say "resumed $p $(readlink /proc/$p/cwd)"; done; }
trap resume EXIT
trap 'exit 1' INT TERM HUP
active() { local n=0 p; for p in $(pgrep -x ngspice); do [ "$(awk '{print $3}' /proc/$p/stat 2>/dev/null)" = T ] || n=$((n + 1)); done; echo $n; }
for p in $(pids '*/sim/signoff/tx37_*'); do [ "$(awk '{print $3}' /proc/$p/stat)" = T ] || { kill -STOP $p; say "paused $p"; }; done
export NET_INT=/foss/designs/pll_compact/layout/lm5/pex_rf8_int NET_PADS=/foss/designs/pll_compact/layout/lm5/pex_rf8_pads
slot() { while [ "$(jobs -rp | wc -l)" -ge 3 ] || [ "$(active)" -ge 3 ]; do sleep 20; done; }
go() { slot; say "start $1 ${DECAP:+(decap $DECAP pF)}"; (python3 bars.py "$@" > $1.out 2>&1; say "done  $1: $(grep -E 'f_RF_GHz|P_out_dBm|INCOMPLETE|Error' $1.out | awk '{printf "%s %s  ", $1, $2}')"
       [ -s $1/result.json ] && python3 bondchk.py $1 > $1.lines 2>&1 && say "lines $1: $(grep -E 'out:' $1.lines)") & sleep 45; }
go p8_tt27_pads   pads  tt27  0.0511 1.474
go p8_tt27_bond   bond  tt27  0.0511 1.474
export DECAP=100; go p8_tt27_bond_c100 bond tt27 0.0511 1.474
export DECAP=30;  go p8_tt27_bond_c30  bond tt27 0.0511 1.474
export DECAP=300; go p8_tt27_bond_c300 bond tt27 0.0511 1.474
unset DECAP
go p8_tt27_padsL  padsL tt27  0.0511 1.474
go p8_ss85_padsL  padsL ss85  0.0500 2.40 2.50 2.60 2.70 2.80
go p8_ff-40_padsL padsL ff-40 0.0549 0.645
go p8_tt125_padsL padsL tt125 0.0506 1.850
wait
while [ -n "$(pids '*/sim/bars/*')" ]; do sleep 30; done
say QUEUE6DONE
