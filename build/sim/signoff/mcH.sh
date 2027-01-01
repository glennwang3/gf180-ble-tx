#!/bin/bash
# Device mismatch of the RF part and the supply range, on the submitted layout (main 89f8fb5, GDS 518dbb59) with the right capacitances.  Run letter H.
#   mcH_<c>_s<k>     80 ns at channel 37 with device mismatch, seeds 1..10: deck and limits as mcR_* in so_res4.sh, netlist and operating points of the data runs txH_<c>
#   dcH30_<c> ...    full chip from the pins, DC point at vdd 3.0 and 3.6 V (SS/50 also at 3.1 and 3.15 V): highest VDD_VCO, bias levels, current
#   rfH30_<c> ...    RF part at vdd 3.0 and 3.6 V, 150 ns (SS/50: 3.15 V instead of 3.0 V, where channel 37 is out of reach)
# Four simulations at a time, the full-chip ones one after the other.   Log: sim/signoff/mc_h.log (ends with MCHDONE)
main() {
P=/foss/designs/pll_compact; S=$P/sim; G=$S/signoff; B=$S/bars; C=$S/chip5; LOG=$G/mc_h.log; Q=/tmp/mch_queue
export NET=$P/calfix6/tx/pex_rf CHIP=$C/chip_h/chip_cpex.spice
declare -A DACM=([tt27]=0.1070 [ff-40]=0.1023 [tt50]=0.1077 [ss50]=0.1137) VC=([tt27]=1.4954 [ff-40]=0.6905 [tt50]=1.6050 [ss50]=2.3490) IP=([tt27]=0.505 [ff-40]=-0.0962 [tt50]=0.459 [ss50]=0.13) IC=([tt27]=1.0 [ff-40]=0.58 [tt50]=1.0 [ss50]=1.0)
say() { echo "$(date '+%m-%d %T') $*" | tee -a $LOG; }
rf() { local t=$1 c=$2; cd $B; NET_PADS=$NET TFIRST=$3 VDDV=$4 ABSTOL=${5:-1e-12} IPRE=${IP[$c]} ICS=${IC[$c]} BOARD=1 nice -n 5 python3 barsv.py $t bond $c ${DACM[$c]} ${VC[$c]} > $t.out 2>&1; python3 quickres.py $t 2>&1 | tail -1; }
run() { local k=$1 c=$2 a=$3 t r
  case $k in
   mc) t=mcH_${c}_s$a; export MC_SEED=$a; r=$(rf $t $c 0.08 3.3); [[ "$r" == *FAILED* ]] && { say "$t did not converge, again with abstol 1e-10"; r=$(rf $t $c 0.08 3.3 1e-10); }; unset MC_SEED ;;
   rf) t=rfH${a/./}_$c; r=$(rf $t $c 0.15 $a) ;;
   dc) t=dcH${a/./}_$c; cd $C; KLU=1 MODE=op CHIPNET=$CHIP nice -n 5 python3 chip_tb.py $t $c 1 $a > $t.out 2>&1; r=$(grep -E "^(vdd_vco|vctrl|tail_bias|cp_ibias|vtune|dac_m|i\(vmain\)|i\(vpa\))" $t.out | tr -s ' ' | tr '\n' ';') ;;
  esac
  say "done $t  ${r#*: }"; }
next() { ( flock 9; head -1 $Q; sed -i 1d $Q ) 9> $Q.lock; }
lane() { local j; while j=$(next); [ -n "$j" ]; do run $j; done; }
for f in $NET/RF_PART_rcpex.spice $CHIP $B/barsv.py; do [ -s $f ] || { echo "missing $f"; exit 1; }; done
: > $Q; for k in 1 2 3 4 5 6 7 8 9 10; do for c in ss50 ff-40 tt27 tt50; do echo "mc $c $k"; done; [ $k = 2 ] && printf 'rf ss50 3.15\nrf ff-40 3.0\nrf tt27 3.0\nrf tt50 3.0\nrf ss50 3.6\nrf ff-40 3.6\nrf tt27 3.6\nrf tt50 3.6\n'; done > $Q
say "start: $(wc -l < $Q) RF runs, 10 DC points"
lane & lane & lane &
( for j in "ss50 3.0" "ss50 3.15" "ss50 3.1" "ff-40 3.0" "tt27 3.0" "tt50 3.0" "ss50 3.6" "ff-40 3.6" "tt27 3.6" "tt50 3.6"; do run dc $j; done; lane ) &
wait; say MCHDONE
}
main "$@"; exit
