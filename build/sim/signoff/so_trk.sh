#!/bin/bash
# Sign-off of the TRACKING-DAC layout (main 23bd0ec, layout/trk/out) at TT/27, FF/-40, TT/50, SS/50, with Monte Carlo.
# Same tests and limits as the 791335c sign-off (so_queue3.sh, so_lock7.sh, pup6.sh, so_sweep2.sh), on the new
# extractions: RF partition layout/trk/out/pex_rf, loop partition pex_loop (LOOP_PART_rcpex_s_nd_red.spice: every MOS
# capacitor with the PDK's C(V)), DAC partition pex_dac (tx_trk.py), full chip sim/chip5/chip_trk.  New run names, so no
# 791335c result is touched:
#   tnT_<c>_<k> / tuneT_<c>.json   channel-37 search (tune37_trk.py), started from 791335c's point
#   pnT_<c> / pmapT_<c>.txt        prescaler over the VCO range (bars2c.py + pmap2.py) -> lock table fbtabT_<c>.txt
#   rfT_<c>   400 ns at channel 37      pupT_<c>  3 us power-up (bars3.py LINCAP=2)     mcT_<c>_s<k>  80 ns, seeds 1..10
#   dcT_<c>   pins-only DC point         coldT_<c> cold-start lock (needs that corner's prescaler table)
#   txT_<c>   8 data bits (tx_trk.py) at TT/50; FF/-40, SS/50 and TT/27 run as txtrk_<c> (tx_trk_queue.sh, user 2026-12-02)
# The VCO curves for lock.py (vcovdd_so_<c>.txt) are the ones the 791335c sign-off used (VCO cell unchanged).
# At most 3 simulations at a time (slotrun.sh).  Log: so_trk.log.
main() {
S=/foss/designs/pll_compact/sim; G=$S/signoff; B=$S/bars; K=$S/lock; T=/foss/designs/pll_compact/layout/trk/out
TRF=$T/pex_rf; TLOOP=$T/pex_loop/LOOP_PART_rcpex_s_nd_red.spice; TCHIP=$S/chip5/chip_trk/chip_cpex.spice
declare -A DACM=([tt27]=0.0732 [ff-40]=0.0679 [tt50]=0.0738 [ss50]=0.0810)          # DAC_M at code 0, trkpex.py
declare -A TUNE0=([ff-40]="2.089 0.63" [ss50]="0.900 0.65" [tt27]="1.339 0.65" [tt50]="1.230 0.65")   # KF KV (tune_sl.sh)
declare -A LOCKT=([ff-40]=600 [tt27]=1200 [tt50]=1200 [ss50]=1500)
cd $G
for f in $TRF/RF_PART_rcpex.spice $TLOOP $TCHIP $T/pex_dac/DAC_PART_rcpex_nd.spice $B/bars2c.py $B/bars3.py; do
  [ -s $f ] || { echo "SOTRKSTOPPED: missing $f"; exit 1; }
done
python3 $G/pmap2.py selftest > /dev/null || { echo "SOTRKSTOPPED: pmap2 self-test"; exit 1; }
say() { echo "$(date '+%m-%d %T') $*" | tee -a $G/so_trk.log; }
v() { python3 $G/tvT.py $1 $2; }
v0() { python3 $G/tv.py $1 $2; }                     # 791335c's converged point (start of the search)
job() {                                              # name, command; the command waits for a slot itself
  local n=$1; shift
  ( r=$("$@" 2>&1 | tail -${TAILN:-3}); say "done  $n"; echo "$r" | sed 's/^/    /' | tee -a $G/so_trk.log ) &
  sleep 1
}
rf_run() {                                           # tag corner T_us
  cd $B && NET_PADS=$TRF TFIRST=$3 IPRE=$(v $2 IPRE) ICS=$(v $2 ICS) BOARD=1 bash $G/slotrun.sh \
    python3 bars.py $1 bond $2 ${DACM[$2]} $(v $2 VCTRL) > $1.out 2>&1
}
rf()  { rf_run rfT_$1 $1 0.4; cd $B; python3 quickres.py rfT_$1; python3 speccmp.py rfT_$1
        grep -E "f_RF_GHz|P_out|H2_|H3_|presc |VDD_VCO|VTUNE" rfT_$1.out | tr -s ' ' | tr '\n' ';'; echo; }
mc()  { export MC_SEED=$2; rf_run mcT_$1_s$2 $1 0.08; cd $B; python3 quickres.py mcT_$1_s$2 | sed 's/per 2 ns.*PA ground/PA ground/'; }
pup() { cd $B && BOARD=0 PUP=100,150,300 IPRE= LINCAP=2 NET_PADS=$TRF TFIRST=3.0 bash $G/slotrun.sh \
          python3 bars3.py pupT_$1 bond $1 ${DACM[$1]} $(v $1 VCTRL) > pupT_$1.out 2>&1
        grep LINCAP pupT_$1.out; grep -iE "timestep|abort|singular" pupT_$1/log.txt | head -3
        python3 $G/pupchk.py pupT_$1 > pupT_$1.chk 2>&1; tail -6 pupT_$1.chk; python3 $G/pup5chk.py pupT_$1 2>&1 | tail -3; }
dc()  { cd $S/chip5 && KLU=1 MODE=op CHIPNET=$TCHIP bash $G/slotrun.sh python3 chip_tb.py dcT_$1 $1 1 > dcT_$1.out 2>&1
        grep -E "^(vdd_vco|tail_bias|cp_ibias|vtune|dac_m|i\(vmain\)|i\(vpa\))" dcT_$1.out | tr -s ' ' | tr '\n' ';'; echo; }
tx()  { cd $G && ICS=$(v $1 ICS) TMAX=4p bash slotrun.sh python3 tx_trk.py txT_$1 $1 $(v $1 VCTRL) $(v $1 IPRE) > txT_$1.out 2>&1
        tail -8 txT_$1.out; }
lock() { cd $K && REFCHIP=1 RSTDIV=1 COLD=1 TRST=12 FBSHARP=1000 RSHUNT=1e15 TMAX=0.5n FDBK=1 RVCO=2700 KLU=1 CORNER=$1 \
           VCOVDD=$K/vcovdd_so_$1.txt LOOPNET=$TLOOP FBTAB=$K/fbtabT_$1.txt bash $G/slotrun.sh python3 lock.py coldT_$1 ${LOCKT[$1]} 0 > coldT_$1.out 2>&1
         grep -iE "timestep|abort|singular" coldT_$1/log.txt | head -3
         python3 strap_eval.py coldT_$1 > coldT_$1.eval 2>&1; head -3 coldT_$1.eval | cut -c1-250; tail -2 coldT_$1.eval
         python3 $G/slips.py coldT_$1 $((${LOCKT[$1]} - 100)); }
corner_rf() {                                        # channel-37 search, then every RF-partition test of the corner
  local c=$1
  [ -e $G/tuneT_$c.json ] && say "$c: tuneT_$c.json exists, search skipped" || {
    say "start tnT_$c (channel-37 search from 791335c's point)"
    ICS=$(v0 $c ICS) python3 $G/tune37_trk.py $c ${DACM[$c]} $(v0 $c VCTRL) $(v0 $c IPRE) ${TUNE0[$c]} > $G/tuneT_$c.out 2>&1
    tail -2 $G/tuneT_$c.out | tee -a $G/so_trk.log
    grep -q "^$c: converged" $G/tuneT_$c.out && [ -f $G/tuneT_$c.json ] || { say "!! $c did not converge: its RF tests are not started"; return; }
  }
  say "$c: VCTRL $(v $c VCTRL) V (791335c $(v0 $c VCTRL)), VDD_VCO $(v $c VDD_VCO) V"
  job rfT_$c rf $c
  job dcT_$c dc $c
  TAILN=12 job pupT_$c pup $c
  for k in 1 2 3 4 5 6 7 8 9 10; do TAILN=1 job mcT_${c}_s$k mc $c $k; done
  case $c in tt50) TAILN=8 job txT_$c tx $c;; esac
  wait
}
corner_lock() {                                      # prescaler map, then (if it passes) the cold-start lock
  local c=$1
  cd $B && rm -f $K/fbtabT_$c.txt
  NET_PADS=$TRF BOARD=1 TFIRST=0.92 ICS=0.42 SAVE="v(o1p)/v(o1n)" IPRE= VCOCLAMP="pwl(time,0,1.6,100n,1.6,900n,3.2,2u,3.2)" \
    bash $G/slotrun.sh python3 bars2c.py pnT_$c bond $c ${DACM[$c]} 0 > pnT_$c.out 2>&1
  python3 $G/pmap2.py pnT_$c $c $K/fbtabT_$c.txt > $G/pmapT_$c.txt 2>&1
  say "done  pnT_$c"; cut -c1-400 $G/pmapT_$c.txt | sed 's/^/    /' | tee -a $G/so_trk.log
  grep -q "PMAP2 PASS" $G/pmapT_$c.txt && [ -s $K/fbtabT_$c.txt ] || { say "!! $c: no verified prescaler table, lock not started"; return; }
  TAILN=6 job coldT_$c lock $c
  wait
}
say "start (layout main 23bd0ec)"
for c in ff-40 ss50 tt27 tt50; do corner_rf $c & sleep 2; corner_lock $c & sleep 2; done
wait
say "SOTRKDONE"
}
main "$@"; exit
