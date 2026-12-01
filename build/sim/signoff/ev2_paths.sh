#!/bin/bash
# ground, supply and ANT paths with the same loads (solve5.py):  ev2_paths.sh old | new
#   old = the pushed layout (main 28af651, CV7 frame, its own pin table), new = the EV2 build
main() {
  cd /foss/designs/pll_compact/sim/bars
  B=/foss/designs/pll_compact/layout/lm5
  for n in VSS VDD ANT; do
    echo "=== $n, $1"
    if [ "$1" = old ]; then PINS=$B/backup_main_28af651/pins_c5.json python3 solve5.py $n $B/backup_main_28af651/PLL_C5.gds > paths_$1_$n.txt 2>&1
    else python3 solve5.py $n $B/PLL_C5.gds > paths_$1_$n.txt 2>&1; fi
    cut -c1-210 paths_$1_$n.txt | tail -22
  done
  echo PATHSDONE $1
}
main "$@"; exit
