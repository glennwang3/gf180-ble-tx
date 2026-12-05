#!/bin/bash
# TT/50 data-run fix (2026-12-04), as tt27_fix.sh (TT/27 PASS): txT_tt50 ran 19 MHz above channel 37 (the 45 ns tune fit misses the settled
# VDD_VCO by +11 mV) and its packet started 0.15 us after power-on, while VDD_VCO was still settling.
# Rerun at VCTRL lowered by 22.6 mV (TT/27: 0.845 MHz per mV of VCTRL) and with 1 us of settling (TS_US=1.0); two 1.5 us code-0 RF runs check
# the carrier and KV meanwhile.  Log: tt50_fix.log
G=/foss/designs/pll_compact/sim/signoff; B=/foss/designs/pll_compact/sim/bars; TRF=/foss/designs/pll_compact/layout/trk/out/pex_rf
VC=${VC:-1.5574}
say() { echo "$(date '+%m-%d %T') $*" | tee -a $G/tt50_fix.log; }
chk() {   # tag vctrl
  cd $B && NET_PADS=$TRF TFIRST=1.5 IPRE=0.459 ICS=1.0 BOARD=1 bash $G/slotrun.sh python3 bars.py $1 bond tt50 0.0738 $2 > $1.out 2>&1
  say "done $1 (VCTRL $2): $(python3 quickres.py $1 2>&1 | grep -oE "2xCORE_CLK.*") $(grep -E "f_RF_GHz|VDD_VCO " $1.out | tr -s ' ' | tr '\n' ';')"
}
say "start: data run txtrk2_tt50 at VCTRL $VC, checks chk37a_tt50 ($VC) / chk37b_tt50 (1.5450)"
( cd $G && TS_US=1.0 ICS=1.0 TMAX=4p bash slotrun.sh python3 tx_trk.py txtrk2_tt50 tt50 $VC 0.459 > $B/txtrk2_tt50.out 2>&1
  say "done txtrk2_tt50"; tail -8 $B/txtrk2_tt50.out | tee -a $G/tt50_fix.log
  cd $B && python3 $G/diag_tx.py txtrk2_tt50 2>&1 | grep -vE "^residual per slot" | tee -a $G/tt50_fix.log ) &
sleep 3
chk chk37a_tt50 $VC &
sleep 3
chk chk37b_tt50 1.5450 &
wait
say "TT50FIXDONE"
