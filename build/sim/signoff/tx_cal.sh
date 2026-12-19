#!/bin/bash
# one TT/27 data transmission on the Calibre-fix layout (calfix/out_cal): same bits, VCTRL and settings as txR_tt27 (main ad94b28)
main() {
  T=/foss/designs/pll_compact/calfix/out_cal; S=/foss/designs/pll_compact/sim; G=$S/signoff; B=$S/bars
  cd $T/pex_dac
  grep -v -E "^D[^ ]* .* diode_(nd2ps|pd2nw)_06v0 " DAC_PART_rcpex.spice > DAC_PART_rcpex_nd.spice
  sed -i "1i * simulation copy: LibreLane antenna diodes (diode_nd2ps_06v0 / diode_pd2nw_06v0, reverse biased) removed" DAC_PART_rcpex_nd.spice
  for k in "pex_rf RF_PART" "pex_dac DAC_PART"; do set -- $k; python3 $G/supplychk.py $T/$1/$2_rcpex.spice $2 | tail -1; done
  cd $G
  export TRK_OUT=$T LAYOUT="Calibre DRC fix of EV2 res4 (calfix/out_cal)"
  PRIO=1 VDDVCO=2.3367 TS_US=1.0 ICS=1.0 TMAX=4p bash slotrun.sh python3 tx_trk.py txC_tt27 tt27 1.4695 0.505 > $B/txC_tt27.out 2>&1
  echo "$(date '+%m-%d %T') TXCALDONE"; tail -8 $B/txC_tt27.out
  cd $B && python3 $G/diag_tx.py txC_tt27 2>&1 | grep -vE "^residual per slot"
}
main "$@"; exit
