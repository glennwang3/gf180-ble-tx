#!/bin/bash
# 400 ns at channel 37, as rfR_<c> of so_res4.sh, on the Calibre-fix layout: the two extreme corners
S=/foss/designs/pll_compact/sim; G=$S/signoff; B=$S/bars; T=/foss/designs/pll_compact/calfix/out_cal
v() { SO_SET=R python3 $G/tvT.py $1 $2; }
declare -A DACM=([tt27]=0.0736 [ff-40]=0.0683 [tt50]=0.0743 [ss50]=0.0813)
for c in ss50 ff-40; do
 ( cd $B && NET_PADS=$T/pex_rf TFIRST=0.4 IPRE=$(v $c IPRE) ICS=$(v $c ICS) BOARD=1 bash $G/slotrun.sh python3 bars.py rfC_$c bond $c ${DACM[$c]} $(v $c VCTRL) > rfC_$c.out 2>&1
   for t in rfR_$c rfC_$c; do echo "$t: $(grep -E 'f_RF_GHz|P_out|H2_|H3_|presc |VDD_VCO|I_PA' $t.out | tr -s ' ' | tr '\n' ';')"; done; python3 speccmp.py rfC_$c ) &
done; wait; echo RFCALDONE
