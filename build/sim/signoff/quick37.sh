#!/bin/bash
# RF extraction of the final layout, then channel 37 at 4 corners (15 ns, VDD_VCO held, bond wires, board capacitors).  The prescaler
# sweep (pm_*) is paused meanwhile, so at most 3 simulations run; it continues when this script ends, whatever happens
main() {
  L=/foss/designs/pll_compact/layout; S=/foss/designs/pll_compact/sim; cd $L
  export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10 PADFRAME=v9
  echo "layout $(md5sum < lm5/PLL_C5.gds | cut -c1-32)"
  bash $S/signoff/slim_checks.sh rf
  P=""
  for p in $(pgrep -f "ngspice -b t.sp"); do
    case "$(readlink /proc/$p/cwd)" in $S/bars/pm_*) [ "$(cat /proc/$p/comm)" = ngspice ] && P="$P $p";; esac
  done
  trap 'for p in $P; do kill -CONT $p 2>/dev/null; done' EXIT
  for p in $P; do kill -STOP $p; done
  echo "paused:$P"
  cd $S/bars
  export NET_PADS=$L/lm5/pex_slim_rf BOARD=1 TFIRST=0.015
  run() { rm -rf s_$1; VCOCLAMP=$4 python3 bars.py s_$1 bond $1 $2 $3 > s_$1.out 2>&1; }
  run ss50 0.0500 1.90 2.93 & run ff-40 0.0549 0.60 1.82 & run tt27 0.0511 1.00 2.34 & wait
  run tt50 0.0510 1.10 2.42
  for c in tt27 ff-40 tt50 ss50; do python3 quickres.py s_$c | sed 's/per 2 ns: ripple/ripple/; s/, output [0-9 ]* mV; PA ground/; PA ground/'; done
  echo "=== same VDD_VCO: main 4b021ff (v_*) and this layout (s_*)"
  for c in tt27 ff-40 tt50 ss50; do python3 speccmp.py v_$c s_$c; done
  echo QUICK37DONE
}
main "$@"; exit
