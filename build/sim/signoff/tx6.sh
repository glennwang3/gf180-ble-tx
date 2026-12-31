#!/bin/bash
# data transmission on the submitted layout, output written to disk while it runs:  tx6.sh TAG CORNER VCTRL IPRE ICS VDDVCO
# The four runs of 2026-12-31 (VCTRL and VDDVCO: channel 37 at that corner; IPRE: extra load on VDD_VCO in the first 1.5 ns, mA; ICS: scale of the VCO's start voltages):
#   tx6.sh txH_ff-40 ff-40 0.6905 -0.0962 0.58 1.835        tx6.sh txH_tt27 tt27 1.4954 0.505 1.0 2.354
#   tx6.sh txH_tt50  tt50  1.6050  0.459  1.0  2.4166       tx6.sh txH_ss50 ss50 2.3490 0.13  1.0 2.909
# NETS holds pex_rf/RF_PART_rcpex.spice and pex_dac/DAC_PART_rcpex_nd.spice, repaired with build/pex/single_count (every wiring capacitance once, varactors as
# transistors, junction under the Schottky diodes).
main() {
  P=/foss/designs/pll_compact; G=$P/sim/signoff; B=$P/sim/bars; R=$B/$1; cd $G
  export TRK_OUT=${NETS:-$P/calfix6/tx} LAYOUT="E03 calfix6 (${LAY:-main}), all junctions" TS_US=1.0 TMAX=4p VDDVCO=$6 ICS=$5 PRIO=1
  echo "$(date '+%m-%d %T') $1 start"
  bash slotrun.sh env NORUN=1 python3 -u tx_trk.py $1 $2 $3 $4 > $B/$1.prep.out 2>&1        # DAC step and deck, no RF run yet
  python3 $G/mkstream.py $R || { tail -5 $B/$1.prep.out; exit 1; }
  (cd $R && bash $G/slotrun.sh ngspice -b -r wave.raw t_stream.sp > log.txt 2>&1); cp $R/log.txt $R/log_run.txt
  echo "$(date '+%m-%d %T') $1 ngspice ended: $(tail -c 150 $R/log_run.txt | tr '\n\r' '  ')"
  REUSE=1 flock /tmp/tx3_eval python3 -u tx_trk.py $1 $2 $3 $4 > $B/$1.out 2>&1; tail -12 $B/$1.out; echo "$(date '+%m-%d %T') $1 DONE"
}
main "$@"; exit
