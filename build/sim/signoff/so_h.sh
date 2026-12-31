#!/bin/bash
# Repeat of the prescaler, lock and power-up tests on the submitted layout (main 89f8fb5, GDS 518dbb59) with the right capacitances: every wiring
# capacitance once, varactors as transistors, well junction under the Schottky diodes.  Decks and limits as so_res4.sh (run letter R), run letter H.
#   pnH_<c>    prescaler over the VCO range (VDD_VCO driven 1.6 -> 3.2 V)   -> pmapH_<c>.txt, sim/lock/fbtabH_<c>.txt and vcovddH_<c>.txt
#   coldH_<c>  cold start of the PLL (vdd ramp, reset release) until lock      pupH_<c>  3 us power-up of the RF part
# TRF: RF netlist of the data runs (tx6.sh); TLOOP: loop partition, prepared as described in build/pex/single_count.  Needs the finished data runs txH_<c> (DAC level at code 0).
# At most 3 simulations at a time (slotrun.sh), after the data runs; strict order of the list at the end.   Log: sim/signoff/so_h.log
main() {
P=/foss/designs/pll_compact; S=$P/sim; G=$S/signoff; B=$S/bars; K=$S/lock; M=/tmp/so_h_started; LOG=$G/so_h.log
TRF=$P/calfix6/tx/pex_rf; TLOOP=$P/calfix6/out_a/pex_loop/LOOP_PART_once_s_nd_red.spice
declare -A DACM=([tt27]=0.1032 [ff-40]=0.1058 [tt50]=0.1032 [ss50]=0.1032) VC=([tt27]=1.4954 [ff-40]=0.6905 [tt50]=1.6050 [ss50]=2.3490) LOCKT=([ff-40]=350 [tt27]=750 [tt50]=750 [ss50]=1350)
for c in tt27 ff-40 ss50; do DACM[$c]=$(python3 -c "import numpy as np; a = np.loadtxt('$B/txH_$c/dac_m.txt'); print('%.4f' % a[a[:, 0] < 0.9e-6][-1, 1])"); done; DACM[tt50]=${DACM[tt27]}
[ -n "$KEEPM" ] || rm -rf $M; mkdir -p $M     # KEEPM=1: a second queue keeps the markers of the jobs already done
say() { echo "$(date '+%m-%d %T') $*" | tee -a $LOG; }
slot() { local n=$1; shift; if [ -n "$NOW" ]; then touch $M/$n; nice -n 2 "$@"; else bash $G/slotrun.sh bash -c 'touch "$0"; exec "$@"' $M/$n "$@"; fi; }
job() { local f=$1 c=$2 r; ( r=$($f $c 2>&1); say "done  ${f}H_$c"; echo "$r" | cut -c1-420 | sed 's/^/    /' | tee -a $LOG; touch $M/${f}H_$c.end ) & while [ ! -e $M/${f}H_$c ] && [ ! -e $M/${f}H_$c.end ]; do sleep 2; done; say "start ${f}H_$c"; }
pn() { local c=$1; cd $B; rm -f $K/fbtabH_$c.txt $K/vcovddH_$c.txt
  NET_PADS=$TRF BOARD=1 TFIRST=0.92 ICS=0.42 SAVE="v(o1p)/v(o1n)" IPRE= VCOCLAMP="pwl(time,0,1.6,100n,1.6,900n,3.2,2u,3.2)" slot pnH_$c python3 bars2c.py pnH_$c bond $c ${DACM[$c]} 0 > pnH_$c.out 2>&1
  python3 $G/pmap2.py pnH_$c $c $K/fbtabH_$c.txt > $G/pmapH_$c.txt 2>&1; cat $G/pmapH_$c.txt; python3 $G/vcotab.py pnH_$c $K/vcovddH_$c.txt | tee $G/vcoH_$c.txt; }
cold() { local c=$1 rv; while [ ! -e $M/pnH_$c.end ]; do sleep 5; done
  [ -s $K/fbtabH_$c.txt ] && [ -s $K/vcovddH_$c.txt ] || { echo "!! $c: no verified prescaler table, lock not started"; return; }
  rv=$(awk '$1 == "V37" {print $4}' $G/vcoH_$c.txt); cd $K
  REFCHIP=1 RSTDIV=1 COLD=1 TRST=12 FBSHARP=1000 RSHUNT=1e15 TMAX=0.5n FDBK=1 RVCO=$rv KLU=1 CORNER=$c VCOVDD=$K/vcovddH_$c.txt LOOPNET=$TLOOP FBTAB=$K/fbtabH_$c.txt slot coldH_$c python3 lock.py coldH_$c ${LOCKT[$c]} 0 > coldH_$c.out 2>&1
  grep -iE "timestep|abort|singular|memory" coldH_$c/log.txt | head -3; python3 strap_eval.py coldH_$c > coldH_$c.eval 2>&1; head -3 coldH_$c.eval; tail -2 coldH_$c.eval; python3 $G/slips.py coldH_$c $((${LOCKT[$c]} - 100)); }
pup() { local c=$1; cd $B; BOARD=0 PUP=100,150,300 IPRE= LINCAP=2 NET_PADS=$TRF TFIRST=3.0 slot pupH_$c python3 bars3.py pupH_$c bond $c ${DACM[$c]} ${VC[$c]} > pupH_$c.out 2>&1
  grep LINCAP pupH_$c.out; grep -iE "timestep|abort|singular|memory" pupH_$c/log.txt | head -3; python3 $G/pupchk.py pupH_$c > pupH_$c.chk 2>&1; tail -4 pupH_$c.chk; }
say "start: DAC_M at code 0 $(for c in tt27 ff-40 tt50 ss50; do echo -n "$c ${DACM[$c]} "; done)"
# FIRST="pn:ff-40 ..." PAUSE=RUN: these jobs run at once, one after the other, while my data run RUN is paused (so at most 3 simulations run)
if [ -n "$FIRST" ] && [ -z "$PAUSE" ]; then for j in $FIRST; do NOW=1; job ${j%%:*} ${j#*:}; NOW=""     # at once, as one more simulation; it takes the next free slot
    PRIO=1 bash $G/slotrun.sh bash -c 'while [ ! -e "$0" ]; do sleep 5; done' $M/${j%%:*}H_${j#*:}.end & done
elif [ -n "$FIRST" ]; then
  pid=""; for p in $(pgrep -x ngspice); do [ "$(readlink /proc/$p/cwd)" = "$B/$PAUSE" ] && pid=$p; done; [ -n "$pid" ] || { say "run $PAUSE not found"; exit 1; }
  kill -STOP $pid; trap "kill -CONT $pid 2>/dev/null" EXIT; say "paused $PAUSE (PID $pid)"
  for j in $FIRST; do NOW=1; job ${j%%:*} ${j#*:}; wait; done; NOW=""; kill -CONT $pid; say "resumed $PAUSE"
fi
for j in ${JOBS:-pn:ff-40 pn:ss50 pn:tt27 pn:tt50 cold:ff-40 cold:ss50 cold:tt27 cold:tt50 pup:ff-40 pup:ss50 pup:tt27 pup:tt50}; do job ${j%%:*} ${j#*:}; done
wait; say "SOHDONE"
}
main "$@"; exit
