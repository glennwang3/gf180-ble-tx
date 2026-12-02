#!/bin/bash
# tracking-DAC layout: E03 export (tapeout_e03_trk) + its LVS, DRC, antenna, fit with the pad cells (+ DRC of block + pads)
main() {
  cd /foss/designs/pll_compact/layout/trk
  export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10 PADFRAME=v9
  R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
  S=/foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py
  T=/foss/designs/pll_compact/tapeout_e03_trk
  date +%T
  python3 export_trk.py check > out/export_trk.log 2>&1
  echo "$(date +%T) export LVS: $(grep -E 'Final result|Number of devices' $T/check/lvs.report | tail -2 | tr '\n' ' ')"
  echo "property errors: $(grep -ciE 'property error' $T/check/lvs.report)"
  md5sum $T/gds/E03.gds
  cd $T
  (python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc --thr=3 --run_mode=deep > drc.log 2>&1
   echo "$(date +%T) E03 DRC: $(python3 $S drc/*_main.lyrdb | grep TOTAL)"; python3 $S drc/*_main.lyrdb | head -14) &
  (python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc_ant --thr=2 --run_mode=deep --antenna_only > drc_ant.log 2>&1
   echo "$(date +%T) antenna: $(ls drc_ant/*.lyrdb | xargs -I{} python3 $S {} | grep TOTAL)") &
  wait
  cd /foss/designs/pll_compact/layout
  PADFIT_TEST=trk python3 padfit.py $T/gds/E03.gds > trk/out/padfit.log 2>&1; echo "$(date +%T) pad fit: $(tail -2 trk/out/padfit.log | tr '\n' ' ')"
  cd lm5 && python3 $R --path=padfit_trk.gds --variant=D --topcell=PADFIT --run_dir=drc_fit_trk --thr=4 --run_mode=deep > drc_fit_trk.log 2>&1
  echo "$(date +%T) DRC of block + pad cells:"; python3 $S drc_fit_trk/*_main.lyrdb | head -16
  echo EXPORTTRKDONE
}
main "$@"; exit
