#!/bin/bash
# DAC mismatch fix (user 2026-12-04): the EV2 tracking-DAC layout with DACR4 / VTN4 (build_res4.py: segments of the original length), into out_res4 and
# tapeout_e03_trk_res4: ECO on the EV2 base, full LVS, E03 export + LVS, DRC, antenna, pad fit, DRC of block + pads
main() {
  cd /foss/designs/pll_compact/layout/trk
  export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10 PADFRAME=ev2
  export TRK_RES3=1 TRK_DNAME=DACR4 TRK_VNAME=VTN4 TRK_BASE=/foss/designs/pll_compact/layout/lm5/base_ev2 TRK_OUT=/foss/designs/pll_compact/layout/trk/out_res4
  export TRK_TAPEOUT=/foss/designs/pll_compact/tapeout_e03_trk_res4
  R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
  S=/foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py
  T=$TRK_TAPEOUT
  date +%T
  python3 eco_trk.py > $TRK_OUT/eco.log 2>&1 || { echo "ECO FAILED"; tail -5 $TRK_OUT/eco.log; exit 1; }
  tail -3 $TRK_OUT/eco.log
  (cd $TRK_OUT && rm -rf drc_c5 && python3 $R --path=PLL_C5.gds --variant=D --topcell=PLL_C5 --run_dir=drc_c5 --thr=4 --run_mode=deep > drc_c5.log 2>&1
   echo "$(date +%T) PLL_C5 DRC: $(python3 $S drc_c5/*_main.lyrdb | grep TOTAL)"; python3 $S drc_c5/*_main.lyrdb | head -12)
  python3 lvs_trk.py > $TRK_OUT/lvs.log 2>&1
  echo "$(date +%T) PLL_C5 LVS: $(grep -E 'Final result|Circuits match' $TRK_OUT/lvs.log | tail -2 | tr '\n' ' ')"
  mkdir -p $T
  python3 export_trk.py check > $TRK_OUT/export_trk.log 2>&1
  echo "$(date +%T) export LVS: $(grep -E 'Final result|Number of devices' $T/check/lvs.report | tail -2 | tr '\n' ' ')"
  echo "property errors: $(grep -ciE 'property error' $T/check/lvs.report)"
  md5sum $T/gds/E03.gds
  cd $T
  (rm -rf drc; python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc --thr=3 --run_mode=deep > drc.log 2>&1
   echo "$(date +%T) E03 DRC: $(python3 $S drc/*_main.lyrdb | grep TOTAL)"; python3 $S drc/*_main.lyrdb | head -14) &
  (rm -rf drc_ant; python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc_ant --thr=2 --run_mode=deep --antenna_only > drc_ant.log 2>&1
   echo "$(date +%T) antenna: $(ls drc_ant/*.lyrdb | xargs -I{} python3 $S {} | grep TOTAL)") &
  wait
  cd /foss/designs/pll_compact/layout
  python3 ev2fit.py $T/gds/E03.gds > $TRK_OUT/ev2fit.log 2>&1; echo "$(date +%T) pad fit: $(tail -2 $TRK_OUT/ev2fit.log | tr '\n' ' ')"
  cd lm5 && rm -rf drc_fit_trk_res4 && python3 $R --path=ev2fit.gds --variant=D --topcell=EV2FIT --run_dir=drc_fit_trk_res4 --thr=4 --run_mode=deep > drc_fit_trk_res4.log 2>&1
  echo "$(date +%T) DRC of block + pad cells:"; python3 $S drc_fit_trk_res4/*_main.lyrdb | head -16
  echo EXPORTRES4DONE
}
main "$@"; exit
