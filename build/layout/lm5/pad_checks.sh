#!/bin/bash
# pad-grouped pins: XOR vs the pre-change routed layout (same frame), export E03, export LVS, DRC + antenna on E03
cd /foss/designs/pll_compact/layout
export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10
R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
S=/foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py
T=/foss/designs/pll_compact/tapeout_e03_c5
python3 /foss/designs/pll_compact/sim/pincheck/xor_e03.py lm5/backup_pre_padgroups/PLL_C5.gds lm5/PLL_C5.gds > lm5/xor_pads.txt 2>&1
python3 export_e03.py check > lm5/export_pads.log 2>&1; grep -E "Final result|Number of (devices|nets)" $T/check/lvs.report | tail -3
cd $T && rm -rf drc drc_ant
python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc --thr=4 --run_mode=deep > drc.log 2>&1; echo "DRC: $(python3 $S drc/*_main.lyrdb | grep TOTAL)"
python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc_ant --thr=2 --run_mode=deep --antenna_only > drc_ant.log 2>&1; echo "antenna: $(ls drc_ant/*.lyrdb | xargs -I{} python3 $S {} | grep TOTAL)"
echo PADCHECKSDONE
