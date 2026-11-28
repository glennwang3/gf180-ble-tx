#!/bin/bash
# 5LM checks of PLL_C5 (layout/lm5/PLL_C5.gds): DRC variant D, antenna, density, full-chip LVS.  Log: check_top5.log
cd /foss/designs/pll_compact/layout/lm5
R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10
echo "$(date +%T) start"
(python3 $R --path=PLL_C5.gds --variant=D --topcell=PLL_C5 --run_dir=drc_c5 --thr=4 --run_mode=deep > drc_c5.log 2>&1;
 python3 /foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py drc_c5/*_main.lyrdb > drc_c5.out 2>&1;
 echo "$(date +%T) DRC: $(grep TOTAL drc_c5.out)") &
(python3 $R --path=PLL_C5.gds --variant=D --topcell=PLL_C5 --run_dir=drc_c5_ant --thr=2 --run_mode=deep --antenna_only > drc_c5_ant.log 2>&1;
 echo "$(date +%T) antenna: $(ls drc_c5_ant/*.lyrdb 2>/dev/null | xargs -r -I{} python3 /foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py {} | grep TOTAL)") &
(cd .. && python3 lvs_top.py > lm5/lvs_c5.log 2>&1; echo "$(date +%T) LVS: $(grep -E 'Final result|Circuits match|do not match' lm5/lvs_c5.log | tail -2 | tr '\n' ' ')") &
wait
python3 $R --path=PLL_C5.gds --variant=D --topcell=PLL_C5 --run_dir=drc_c5_den --thr=4 --run_mode=deep --density_only > drc_c5_den.log 2>&1
echo "$(date +%T) density: $(ls drc_c5_den/*.lyrdb 2>/dev/null | xargs -r -I{} python3 /foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py {} | tr '\n' ' ' | cut -c1-600)"
echo ALLDONE
