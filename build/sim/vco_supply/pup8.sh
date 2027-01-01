#!/bin/bash
# power-up of the RF part of the new layout, 3 us (settings of so_h.sh):   pup8.sh CORNER     -> sim/bars/pupQ_<c>
main() {
P=/foss/designs/pll_compact; B=$P/sim/bars; G=$P/sim/signoff; c=$1; t=pupQ_$c; declare -A DACM=([tt27]=0.1070 [ff-40]=0.1023 [tt50]=0.1077 [ss50]=0.1137) VC=([tt27]=1.4954 [ff-40]=0.6905 [tt50]=1.6050 [ss50]=2.3490)
cd $B; export BOARD=0 PUP=100,150,300 IPRE= LINCAP=2 NET_PADS=$P/calfix8/tx_new/pex_rf TFIRST=3.0; A="bars3.py $t bond $c ${DACM[$c]} ${VC[$c]}"; NORUN=1 python3 $A > $t.prep.out 2>&1 && python3 $P/calfix5/mkstream.py $B/$t && sed -i "s/^\.tran [0-9.]*p /.tran 1p /" $t/t_stream.sp; grep LINCAP $t.prep.out; grep "^.tran" $t/t_stream.sp
(cd $t && nice -n 5 ngspice -b -r wave.raw t_stream.sp > log.txt 2>&1); REUSE=1 python3 $A > $t.out 2>&1; tr '\r' '\n' < $t/log.txt | grep -iE "timestep too small|abort|singular|memory ex" | head -3; python3 $G/pupchk.py $t > $t.chk 2>&1; echo "$(date +%T) $t"; tail -4 $t.chk
}
main "$@"; exit
