#!/bin/bash
# 2026-12-06: rerun of one so_res4.sh mismatch sample whose DC operating point did not converge (gmin and source stepping
# failed, ngspice then stayed in the transient op search for hours).  Same deck and settings as so_res4.sh mc(), only the
# ngspice abstol is relaxed (bars.py ABSTOL, default 1e-12).  The stuck attempt is kept as <tag>_stuck.
#   rerun_mc_abstol.sh corner seed abstol        e.g. rerun_mc_abstol.sh ss50 5 1e-10
S=/foss/designs/pll_compact/sim; G=$S/signoff; B=$S/bars; T=/foss/designs/pll_compact/layout/trk/out_res4; TRF=$T/pex_rf
declare -A DACM=([tt27]=0.0736 [ff-40]=0.0683 [tt50]=0.0743 [ss50]=0.0813)
c=$1 k=$2 at=$3 n=mcR_$1_s$2
v() { SO_SET=R python3 $G/tvT.py $1 $2; }
say() { echo "$(date "+%m-%d %T") $*" | tee -a $G/so_res4.log; }
cd $B
[ -d ${n}_stuck ] || { mv $n ${n}_stuck; mv $n.out ${n}_stuck.out; }
export MC_SEED=$k
ABSTOL=$at NET_PADS=$TRF TFIRST=0.08 IPRE=$(v $c IPRE) ICS=$(v $c ICS) BOARD=1 bash $G/slotrun.sh \
  python3 bars.py $n bond $c ${DACM[$c]} $(v $c VCTRL) > $n.out 2>&1
r=$(python3 quickres.py $n | sed "s/per 2 ns.*PA ground/PA ground/" | tail -1)
say "done  $n (rerun, abstol $at)"; echo "$r" | sed "s/^/    /" | tee -a $G/so_res4.log
