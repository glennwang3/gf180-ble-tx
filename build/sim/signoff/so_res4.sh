#!/bin/bash
# Sign-off of the EV2 res4 layout (main ad94b28: EV2 frame wiring + DACR4 / VTN4; extraction layout/trk/out_res4, ports at the
# EV2 pin positions from layout/lm5/pins_c5.json) at TT/27, FF/-40, TT/50, SS/50.  Same tests, decks and limits as so_trk.sh
# (23bd0ec, v9 frame, run letter T); run letter R, so no earlier result is touched:
#   tnR_<c>_<k> / tuneR_<c>.json   channel-37 search (tune37_trk.py SO_SET=R), started from 23bd0ec's point (tuneT_<c>.json)
#   chkR_<c>  1.5 us at code 0: settled carrier and VDD_VCO at that point (as tt27_fix.sh / tt50_fix.sh)
#   txR_<c>   8 data bits (tx_trk.py) at VCTRL corrected to 2.402 GHz with chkR_<c>, 1 us of settling (TS_US=1.0), DAC step at
#             chkR_<c>'s VDD_VCO; all four corners (FF/-40 and TT/50 never finished on 23bd0ec).  An abort is retried once
#             with TMAX=3p as txR2_<c>.
#   rfR_<c>   400 ns at channel 37      pupR_<c>  3 us power-up (bars3.py LINCAP=2)     mcR_<c>_s<k>  80 ns, seeds 1..10
#   dcR_<c>   pins-only DC point (sim/chip5/chip_res4)
#   pnR_<c> / pmapR_<c>.txt  prescaler over the VCO range -> lock table fbtabR_<c>.txt;  coldR_<c> cold-start lock
# The data-run chain (search, check, data run) has PRIO=1 in slotrun.sh: it takes a free slot before the other tests.
# At most 3 simulations at a time.  Log: so_res4.log.
main() {
S=/foss/designs/pll_compact/sim; G=$S/signoff; B=$S/bars; K=$S/lock; T=/foss/designs/pll_compact/layout/trk/out_res4
TRF=$T/pex_rf; TLOOP=$T/pex_loop/LOOP_PART_rcpex_s_nd_red.spice; TCHIP=$S/chip5/chip_res4/chip_cpex.spice
export SO_SET=R TRK_OUT=$T LAYOUT="EV2 res4 (main ad94b28)"
declare -A DACM=([tt27]=0.0736 [ff-40]=0.0683 [tt50]=0.0743 [ss50]=0.0813)          # DAC_M at code 0, trkpex_res4
declare -A TUNE0=([ff-40]="2.089 0.63" [ss50]="0.900 0.65" [tt27]="1.339 0.65" [tt50]="1.230 0.65")   # KF KV (tune_sl.sh)
declare -A LOCKT=([ff-40]=600 [tt27]=1200 [tt50]=1200 [ss50]=1500)
cd $G
for f in $TRF/RF_PART_rcpex.spice $TLOOP $TCHIP $T/pex_dac/DAC_PART_rcpex_nd.spice $B/bars2c.py $B/bars3.py; do
  [ -s $f ] || { echo "SORES4STOPPED: missing $f"; exit 1; }
done
python3 $G/pmap2.py selftest > /dev/null || { echo "SORES4STOPPED: pmap2 self-test"; exit 1; }
say() { echo "$(date '+%m-%d %T') $*" | tee -a $G/so_res4.log; }
v() { SO_SET=R python3 $G/tvT.py $1 $2; }
v0() { SO_SET=T python3 $G/tvT.py $1 $2; }           # 23bd0ec's converged point (start of the search)
job() {                                              # name, command; the command waits for a slot itself
  local n=$1; shift
  ( r=$("$@" 2>&1 | tail -${TAILN:-3}); say "done  $n"; echo "$r" | sed 's/^/    /' | tee -a $G/so_res4.log ) &
  sleep 1
}
rf_run() {                                           # tag corner T_us
  cd $B && NET_PADS=$TRF TFIRST=$3 IPRE=$(v $2 IPRE) ICS=$(v $2 ICS) BOARD=1 bash $G/slotrun.sh \
    python3 bars.py $1 bond $2 ${DACM[$2]} $(v $2 VCTRL) > $1.out 2>&1
}
rf()  { rf_run rfR_$1 $1 0.4; cd $B; python3 quickres.py rfR_$1; python3 speccmp.py rfR_$1
        grep -E "f_RF_GHz|P_out|H2_|H3_|presc |VDD_VCO|VTUNE" rfR_$1.out | tr -s ' ' | tr '\n' ';'; echo; }
mc()  { export MC_SEED=$2; rf_run mcR_$1_s$2 $1 0.08; cd $B; python3 quickres.py mcR_$1_s$2 | sed 's/per 2 ns.*PA ground/PA ground/'; }
pup() { cd $B && BOARD=0 PUP=100,150,300 IPRE= LINCAP=2 NET_PADS=$TRF TFIRST=3.0 bash $G/slotrun.sh \
          python3 bars3.py pupR_$1 bond $1 ${DACM[$1]} $(v $1 VCTRL) > pupR_$1.out 2>&1
        grep LINCAP pupR_$1.out; grep -iE "timestep|abort|singular" pupR_$1/log.txt | head -3
        python3 $G/pupchk.py pupR_$1 > pupR_$1.chk 2>&1; tail -6 pupR_$1.chk; python3 $G/pup5chk.py pupR_$1 2>&1 | tail -3; }
dc()  { cd $S/chip5 && KLU=1 MODE=op CHIPNET=$TCHIP bash $G/slotrun.sh python3 chip_tb.py dcR_$1 $1 1 > dcR_$1.out 2>&1
        grep -E "^(vdd_vco|tail_bias|cp_ibias|vtune|dac_m|i\(vmain\)|i\(vpa\))" dcR_$1.out | tr -s ' ' | tr '\n' ';'; echo; }
txrun() {                                            # tag corner vctrl ipre ics vddvco tmax
  cd $G && PRIO=1 VDDVCO=$6 TS_US=1.0 ICS=$5 TMAX=$7 bash slotrun.sh python3 tx_trk.py $1 $2 $3 $4 > $B/$1.out 2>&1
}
data() {                                             # carrier check, then the data run at the corrected VCTRL
  local c=$1 vc ip ics f vv vc2 vv2 tag
  vc=$(v $c VCTRL); ip=$(v $c IPRE); ics=$(v $c ICS)
  cd $B && PRIO=1 NET_PADS=$TRF TFIRST=1.5 IPRE=$ip ICS=$ics BOARD=1 bash $G/slotrun.sh \
    python3 bars.py chkR_$c bond $c ${DACM[$c]} $vc > chkR_$c.out 2>&1
  f=$(awk '$1 == "f_RF_GHz" {print $2}' $B/chkR_$c.out); vv=$(awk '$1 == "VDD_VCO" {print $2}' $B/chkR_$c.out)
  if [ -n "$f" ] && [ -n "$vv" ]; then
    set -- ${TUNE0[$c]}
    read vc2 vv2 <<< $(python3 -c "d = ($vc + (2.402 - $f) / ($1 * $2)) - $vc; print(f'{$vc + d:.4f} {$vv + $2 * d:.4f}')")
    say "$c: chkR_$c at VCTRL $vc: carrier $f GHz, VDD_VCO $vv V -> data run at VCTRL $vc2 (VDD_VCO about $vv2 V)"
  else
    vc2=$vc; vv2=$(v $c VDD_VCO); say "!! $c: chkR_$c gave no carrier, data run at the search point VCTRL $vc"
  fi
  tag=txR_$c
  txrun $tag $c $vc2 $ip $ics $vv2 4p
  if grep -q "simulation(s) aborted" $B/$tag/log.txt 2>/dev/null; then
    say "!! $tag aborted ($(grep -m1 -i "timestep too small" $B/$tag/log.txt | cut -c1-120)); retry txR2_$c with TMAX=3p"
    tag=txR2_$c; txrun $tag $c $vc2 $ip $ics $vv2 3p
  fi
  tail -8 $B/$tag.out
  cd $B && python3 $G/diag_tx.py $tag 2>&1 | grep -vE "^residual per slot"
}
lock() { cd $K && REFCHIP=1 RSTDIV=1 COLD=1 TRST=12 FBSHARP=1000 RSHUNT=1e15 TMAX=0.5n FDBK=1 RVCO=2700 KLU=1 CORNER=$1 \
           VCOVDD=$K/vcovdd_so_$1.txt LOOPNET=$TLOOP FBTAB=$K/fbtabR_$1.txt bash $G/slotrun.sh python3 lock.py coldR_$1 ${LOCKT[$1]} 0 > coldR_$1.out 2>&1
         grep -iE "timestep|abort|singular" coldR_$1/log.txt | head -3
         python3 strap_eval.py coldR_$1 > coldR_$1.eval 2>&1; head -3 coldR_$1.eval | cut -c1-250; tail -2 coldR_$1.eval
         python3 $G/slips.py coldR_$1 $((${LOCKT[$1]} - 100)); }
corner_rf() {                                        # channel-37 search, then the data chain and every RF-partition test
  local c=$1
  [ -e $G/tuneR_$c.json ] && say "$c: tuneR_$c.json exists, search skipped" || {
    say "start tnR_$c (channel-37 search from 23bd0ec's point)"
    PRIO=1 ICS=$(v0 $c ICS) python3 $G/tune37_trk.py $c ${DACM[$c]} $(v0 $c VCTRL) $(v0 $c IPRE) ${TUNE0[$c]} > $G/tuneR_$c.out 2>&1
    tail -2 $G/tuneR_$c.out | tee -a $G/so_res4.log
    grep -q "^$c: converged" $G/tuneR_$c.out && [ -f $G/tuneR_$c.json ] || { say "!! $c did not converge: its RF tests are not started"; return; }
  }
  say "$c: VCTRL $(v $c VCTRL) V (23bd0ec $(v0 $c VCTRL)), VDD_VCO $(v $c VDD_VCO) V"
  TAILN=16 job txR_$c data $c
  job rfR_$c rf $c
  job dcR_$c dc $c
  TAILN=12 job pupR_$c pup $c
  for k in 1 2 3 4 5 6 7 8 9 10; do TAILN=1 job mcR_${c}_s$k mc $c $k; done
  wait
}
corner_lock() {                                      # prescaler map, then (if it passes) the cold-start lock
  local c=$1
  cd $B && rm -f $K/fbtabR_$c.txt
  NET_PADS=$TRF BOARD=1 TFIRST=0.92 ICS=0.42 SAVE="v(o1p)/v(o1n)" IPRE= VCOCLAMP="pwl(time,0,1.6,100n,1.6,900n,3.2,2u,3.2)" \
    bash $G/slotrun.sh python3 bars2c.py pnR_$c bond $c ${DACM[$c]} 0 > pnR_$c.out 2>&1
  python3 $G/pmap2.py pnR_$c $c $K/fbtabR_$c.txt > $G/pmapR_$c.txt 2>&1
  say "done  pnR_$c"; cut -c1-400 $G/pmapR_$c.txt | sed 's/^/    /' | tee -a $G/so_res4.log
  grep -q "PMAP2 PASS" $G/pmapR_$c.txt && [ -s $K/fbtabR_$c.txt ] || { say "!! $c: no verified prescaler table, lock not started"; return; }
  TAILN=6 job coldR_$c lock $c
  wait
}
say "start (layout main ad94b28, EV2 res4, $T)"
for c in ff-40 tt50 ss50 tt27; do corner_rf $c & sleep 2; corner_lock $c & sleep 2; done
wait
say "SORES4DONE"
}
main "$@"; exit
