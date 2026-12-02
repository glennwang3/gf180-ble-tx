#!/bin/bash
# full PLL_C5 checks of the tracking-DAC layout: DRC (variant D) and LVS (lvs_trk.py) in parallel
main() {
  cd /foss/designs/pll_compact/layout/trk/out
  export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10 PADFRAME=v9
  R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
  S=/foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py
  md5sum PLL_C5.gds
  date +%T
  (python3 $R --path=PLL_C5.gds --variant=D --topcell=PLL_C5 --run_dir=drc_c5 --thr=4 --run_mode=deep > drc_c5.log 2>&1
   python3 $S drc_c5/*_main.lyrdb > drc_c5.out 2>&1; echo "$(date +%T) DRC:"; head -20 drc_c5.out) &
  (cd .. && python3 lvs_trk.py > out/lvs_c5.log 2>&1; echo "$(date +%T) LVS:"; tail -12 out/lvs_c5.log) &
  wait
  echo CHECKFULLDONE
}
main "$@"; exit
