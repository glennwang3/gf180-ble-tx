#!/bin/bash
# RF part of the new layout at the four corners (operating points and limits of the rfH runs):  rf8.sh [NS] [PREFIX] [VDDV] [corners]
main() {
  P=/foss/designs/pll_compact; B=$P/sim/bars; N=$P/calfix8/tx_new/pex_rf; T=$(python3 -c "print(${1:-200}/1000)"); X=${2:-rf8}; V=${3:-3.3}; C=${4:-"ss50 tt27 ff-40 tt50"}
  declare -A DACM=([tt27]=0.1070 [ff-40]=0.1023 [tt50]=0.1077 [ss50]=0.1137) VC=([tt27]=1.4954 [ff-40]=0.6905 [tt50]=1.6050 [ss50]=2.3490) IP=([tt27]=0.505 [ff-40]=-0.0962 [tt50]=0.459 [ss50]=0.13) IC=([tt27]=1.0 [ff-40]=0.58 [tt50]=1.0 [ss50]=1.0)
  cd $B; for c in $C; do ( export NET_PADS=$N TFIRST=$T IPRE=${IP[$c]} ICS=${IC[$c]} BOARD=1 VDDV=$V; A="barsv.py ${X}_$c bond $c ${DACM[$c]} ${VC[$c]}"; NORUN=1 python3 $A > ${X}_$c.prep.out 2>&1 && python3 $P/calfix5/mkstream.py $B/${X}_$c > /dev/null && sed -i "s/^\.tran [0-9.]*p /.tran 1p /" ${X}_$c/t_stream.sp      # first step 1 fs: with 40 fs some runs stop at once
      (cd ${X}_$c && nice -n 4 ngspice -b -r wave.raw t_stream.sp > log.txt 2>&1); REUSE=1 python3 $A > ${X}_$c.out 2>&1; echo "$(date +%T) ${X}_$c done $(tr '\r' '\n' < ${X}_$c/log.txt | grep -i 'timestep too small' | tail -1)" ) & sleep 1; done; wait
  for c in ff-40 tt27 tt50 ss50; do [ -s ${X}_$c/result.json ] && python3 - ${X}_$c $c <<'PYEND'
import json, sys
r = json.load(open(f"/foss/designs/pll_compact/sim/bars/{sys.argv[1]}/result.json"))["rows"][-1]
print(f"{sys.argv[2]:6s} f {r['f_RF_GHz']:.4f} GHz (wanted {r['f_wanted_GHz']:.4f})  P {r['P_out_dBm']:+.2f} dBm  H2 {r['H2_dBc']:.1f}  prescaler /{r['presc']:.2f}  VDD_VCO {r['VDD_VCO']:.3f}  VTUNE {r['VTUNE']:.3f}  I_3V3 {r['I_3V3_mA']:.2f} mA  I_PA {r['I_PA_mA']:.2f} mA")
PYEND
  done
  L=$(for c in ff-40 tt27 tt50 ss50; do [ -s ${X}_$c/wave.raw ] && echo ${X}_$c; done); python3 $P/calfix4/py/spur.py $L; python3 $P/calfix4/py/lockchk.py $L; echo RF8DONE
}
main "$@"; exit
