#!/bin/bash
# 25 ns bond-wire screening (new layout 993cc34, 1.2 nH bonds, board 0.1 uF + 10 uF); 3 at a time; the long runs are paused.
# usage: quick9.sh "TAG CORNER DACM VCTRL DECAP_pF RDECAP [VAR=x,VAR=y]" ...
cd /foss/designs/pll_compact/sim/bars
export NET_INT=/foss/designs/pll_compact/layout/lm5/pex_rf8_int NET_PADS=/foss/designs/pll_compact/layout/lm5/pex_rf8_pads
export TFIRST=0.025 BOARD=1
active() { local n=0 p; for p in $(pgrep -x ngspice); do [ "$(awk '{print $3}' /proc/$p/stat 2>/dev/null)" = T ] || n=$((n + 1)); done; echo $n; }
for c in "$@"; do
  set -- $c
  while [ "$(jobs -rp | wc -l)" -ge 3 ] || [ "$(active)" -ge 3 ]; do sleep 3; done
  ( [ -n "$7" ] && export $(echo "$7" | tr "," " "); DECAP=$5 RDECAP=$6 python3 bars.py $1 ${CASE:-bond} $2 $3 $4 > $1.out 2>&1; echo "$(date +%T) $(python3 quickres.py $1 2>&1 | tail -1)" | tee -a quick11.log ) &
  sleep 4
done
wait
echo QUICKDONE
