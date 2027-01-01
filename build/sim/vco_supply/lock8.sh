#!/bin/bash
# PLL on the new layout, results to disk, settings of so_h.sh:   lock8.sh CORNER short|cold     -> sim/lock/lockQ_<c> (200 us from just below the final VCTRL) or coldQ_<c> (from power-up)
main() {
P=/foss/designs/pll_compact; S=$P/sim; G=$S/signoff; K=$S/lock; c=$1; m=$2; declare -A LOCKT=([ff-40]=350 [tt27]=750 [tt50]=750 [ss50]=1350) V0=([ff-40]=0.625 [tt27]=1.430 [tt50]=1.525 [ss50]=2.280); rv=$(awk '$1 == "V37" {print $4}' $G/vcoH_$c.txt); cd $K
mkdir -p /tmp/nospice; printf '#!/bin/bash\nexit 0\n' > /tmp/nospice/ngspice; chmod +x /tmp/nospice/ngspice      # lock.py only writes its deck here
export PATH=/tmp/nospice:$PATH REFCHIP=1 RSTDIV=1 FBSHARP=1000 RSHUNT=1e15 TMAX=0.5n FDBK=1 RVCO=$rv KLU=1 CORNER=$c VCOVDD=$K/vcovddH_$c.txt LOOPNET=$P/calfix8/wire/new_loop/LOOP_lock.spice FBTAB=$K/fbtabH_$c.txt
if [ "$m" = cold ]; then t=coldQ_$c; COLD=1 TRST=12 python3 lock.py $t ${LOCKT[$c]} 0 > $t.out 2>&1; else t=lockQ_$c; UIC=1 python3 lock.py $t 200 ${V0[$c]} > $t.out 2>&1; fi
[ -s $t/t.sp ] || { tail -3 $t.out; exit 1; }; export PATH=${PATH#/tmp/nospice:}; python3 $P/calfix6/paper/lockstream.py $K/$t || exit 1; cd $t && nice -n 5 ngspice -b -r wave.raw t_stream.sp > log.txt 2>&1; echo "$(date +%T) $t ended: $(tr '\r' '\n' < log.txt | grep -i 'timestep too small' | tail -1)"
}
main "$@"; exit
