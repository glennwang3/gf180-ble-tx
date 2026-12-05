#!/bin/bash
# TT/27 data-run fix (2026-12-03): txtrk_tt27 ran 18 MHz above channel 37 (the 45 ns tune fit misses the settled
# VDD_VCO by +13 mV) and its packet started 0.15 us after power-on, while VDD_VCO was still settling.
# Rerun at VCTRL lowered by 13.4 mV / KV 0.65 and with 1 us of settling (TS_US=1.0); two 1.5 us code-0 RF runs check
# the carrier and KV meanwhile.  Log: tt27_fix.log
G=/foss/designs/pll_compact/sim/signoff; B=/foss/designs/pll_compact/sim/bars; TRF=/foss/designs/pll_compact/layout/trk/out/pex_rf
VC=${VC:-1.4684}
say() { echo "$(date '+%m-%d %T') $*" | tee -a $G/tt27_fix.log; }
chk() {   # tag vctrl
  cd $B && NET_PADS=$TRF TFIRST=1.5 IPRE=0.505 ICS=1.0 BOARD=1 bash $G/slotrun.sh python3 bars.py $1 bond tt27 0.0732 $2 > $1.out 2>&1
  say "done $1 (VCTRL $2): $(python3 quickres.py $1 2>&1 | grep -E "CORE_CLK" | tr -s ' ') $(grep -E "f_RF_GHz|VDD_VCO " $1.out | tr -s ' ' | tr '\n' ';')"
}
say "start: data run txtrk2_tt27 at VCTRL $VC, checks chk37a_tt27 ($VC) / chk37b_tt27 (1.4550)"
( cd $G && TS_US=1.0 ICS=1.0 TMAX=4p bash slotrun.sh python3 tx_trk.py txtrk2_tt27 tt27 $VC 0.505 > $B/txtrk2_tt27.out 2>&1
  say "done txtrk2_tt27"; tail -8 $B/txtrk2_tt27.out | tee -a $G/tt27_fix.log
  cd $B && python3 $G/diag_tx.py txtrk2_tt27 2>&1 | grep -vE "^residual per slot" | tee -a $G/tt27_fix.log ) &
sleep 3
chk chk37a_tt27 $VC &
sleep 3
chk chk37b_tt27 1.4550 &
wait
say "TT27FIXDONE"
