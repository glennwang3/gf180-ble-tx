#!/bin/bash
# sim/bars/slim_results.txt: geometry and current paths of the slim supply layout against main 4b021ff, then the channel-37 runs
L=/foss/designs/pll_compact/layout; S=/foss/designs/pll_compact/sim; cd $L
export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10 PADFRAME=v9
{
  echo "Slim supply wiring against main 4b021ff (E03.gds $(md5sum < $L/../tapeout_e03_c5/gds/E03.gds | cut -c1-32), PLL_C5.gds $(md5sum < lm5/PLL_C5.gds | cut -c1-32))"
  echo; echo "Metal (um2) and vias of vdd, vss and ANT (pwrstat.py; top-level wiring = outside the blocks), and metal facing ANT"
  for g in lm5/backup_main_4b021ff/PLL_C5.gds lm5/PLL_C5.gds; do python3 pwrstat.py $g | grep -v power_metal; done
  echo; echo "Currents and drops (solve5.py): 26.1 mA on vss, 14.1 mA on vdd, 12 mA in the PA (assumed worst case)"
  for n in VSS VDD ANT; do for w in v9 final; do
    echo "--- $n, $([ $w = v9 ] && echo main 4b021ff || echo this layout)"
    sed -n '/IR drop/,$p' $S/bars/paths_${w}_$n.txt
  done; done
  echo; echo "RF extraction, and channel 37 (sim/signoff/quick37.sh: 15 ns, VDD_VCO held, 1.2 nH bond wires, board capacitors)"
  grep -v -E "^paused|QUICK37DONE|SLIMCHECKSDONE|^layout" $S/signoff/quick37.out
} > $S/bars/slim_results.txt
wc -l $S/bars/slim_results.txt
