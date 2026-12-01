#!/bin/bash
# full build (PADFRAME=v9 by default, see padpins.py): route + power / supply / capacitor wiring, DRC, LVS (iter5.sh), then export E03 with its LVS, DRC, antenna,
# fit check against the pad cells and DRC of block + pads.  Stops at the first step that fails.  Only one copy can run (lock),
# and bash reads this whole function before it starts, so editing the file cannot change a running build.
main() {
  exec 8> /tmp/pad_build.lock
  flock -n 8 || { echo "BUILD STOPPED: another build is running"; exit 1; }
  cd /foss/designs/pll_compact/layout
  export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10
  T=/foss/designs/pll_compact/tapeout_e03_c5
  R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
  S=/foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py
  pgrep -f "run_drc[.]py|lvs_top[.]py|export_e03[.]py|route5[.]py" > /dev/null && { echo "BUILD STOPPED: another layout job is running"; exit 1; }
  date +%T
  python3 padpins.py > lm5/padpins.log || { echo "BUILD STOPPED: padpins.py"; exit 1; }
  head -1 lm5/padpins.log
  rm -rf lm5/drc_c5 lm5/drc_c5.out lm5/lvs_c5.log lm5/PLL_C5.gds lm5/PLL_C5_routed.gds lm5/PLL_C5_pwr.gds lm5/PLL_C5_nodecap.gds \
         $T/gds/E03.gds $T/drc $T/drc_ant $T/check/lvs.report lm5/padfit.gds lm5/drc_fit
  ITER_LVS=1 bash lm5/iter5.sh || { echo "BUILD STOPPED: iter5.sh failed"; exit 1; }
  grep -q "TOTAL violations: 0" lm5/drc_c5.out || { echo "BUILD STOPPED: DRC not clean"; head -12 lm5/drc_c5.out; exit 1; }
  grep -iE "Number of devices|Number of nets|Final result|property error" lm5/lvs_c5.log | tail -5
  grep -q "Circuits match uniquely" lm5/lvs_c5.log || { echo "BUILD STOPPED: LVS"; exit 1; }
  echo "$(date +%T) === E03 export checks"
  bash lm5/pad_checks.sh
  echo "property errors in the report: $(grep -ciE 'property error' $T/check/lvs.report)"
  ls -la --time-style=+%T $T/gds/E03.gds $T/drc/*_main.lyrdb $T/drc_ant/*.lyrdb $T/check/lvs.report | cut -c25-140; md5sum $T/gds/E03.gds
  echo "$(date +%T) === fit with the pad cells"
  python3 padfit.py $T/gds/E03.gds || { echo "BUILD STOPPED: fit check"; exit 1; }
  (cd lm5 && python3 $R --path=padfit.gds --variant=D --topcell=PADFIT --run_dir=drc_fit --thr=4 --run_mode=deep > drc_fit.log 2>&1
   echo "DRC of block + pad cells:"; python3 $S drc_fit/*_main.lyrdb | head -16)
  date +%T; echo PADBUILDDONE
}
main "$@"; exit
