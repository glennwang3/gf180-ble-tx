#!/bin/bash
# calfix: LVS of PLL_C5, E03 export + LVS, DRC, antenna, pad fit, and the Calibre look-alike checks (2026-12-19)
main() {
  K=/foss/designs/pll_compact/calfix
  cd /foss/designs/pll_compact/layout/trk
  export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10 PADFRAME=ev2
  export TRK_RES3=1 TRK_DNAME=DACR4 TRK_VNAME=VTN4 TRK_BASE=/foss/designs/pll_compact/layout/lm5/base_ev2 TRK_OUT=$K/out_cal
  export TRK_TAPEOUT=/foss/designs/pll_compact/tapeout_e03_cal
  R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
  S=/foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py
  T=$TRK_TAPEOUT
  cp -n out_res4/{DACR4,TRKDAC,TRKSEN}.spice out_res4/{DACR4,VTN4,TRKDAC,TRKSEN}.json out_res4/eco.json $TRK_OUT/
  (cd $K && python3 -c "from tunebias import spice; open('$TRK_OUT/VTN4.spice', 'w').write(spice(open('/foss/designs/pll_compact/layout/trk/out_res4/VTN4.spice').read()))")   # its new resistor lengths
  python3 lvs_trk.py > $TRK_OUT/lvs.log 2>&1
  echo "$(date +%T) PLL_C5 LVS:"; tail -8 $TRK_OUT/lvs.log
  mkdir -p $T
  python3 export_trk.py check > $TRK_OUT/export_trk.log 2>&1
  echo "$(date +%T) export LVS: $(grep -E 'Final result|Number of devices|Number of nets' $T/check/lvs.report | tail -3 | tr '\n' ' ')"
  echo "property errors: $(grep -ciE 'property error' $T/check/lvs.report)"
  md5sum $T/gds/E03.gds
  cd $T
  (rm -rf drc; python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc --thr=3 --run_mode=deep > drc.log 2>&1
   echo "$(date +%T) E03 DRC: $(python3 $S drc/*_main.lyrdb | grep TOTAL)"; python3 $S drc/*_main.lyrdb | head -14) &
  (rm -rf drc_ant; python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc_ant --thr=2 --run_mode=deep --antenna_only > drc_ant.log 2>&1
   echo "$(date +%T) antenna: $(ls drc_ant/*.lyrdb | xargs -I{} python3 $S {} | grep TOTAL)") &
  wait
  cd /foss/designs/pll_compact/layout
  cp lm5/ev2fit.gds /tmp/ev2fit_keep.gds
  python3 ev2fit.py $T/gds/E03.gds > $TRK_OUT/ev2fit.log 2>&1; echo "$(date +%T) pad fit: $(tail -2 $TRK_OUT/ev2fit.log | tr '\n' ' ')"
  mv lm5/ev2fit.gds $TRK_OUT/ev2fit_cal.gds; mv /tmp/ev2fit_keep.gds lm5/ev2fit.gds
  cd $K
  python3 iochk.py $TRK_OUT/ev2fit_cal.gds EV2FIT | grep -v "np_6p0\|green_out" 
  python3 mim10.py $T/gds/E03.gds | head -1
  python3 recon.py $T/gds/E03.gds | grep wider
  echo EXPORTCALDONE
}
main "$@"; exit
