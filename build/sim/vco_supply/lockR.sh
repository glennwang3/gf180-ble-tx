#!/bin/bash
# continuation of a PLL lock run from its end state:   lockR.sh CORNER T_us [FROM_RUN]     -> sim/lock/lockR_<c>
# VCTRL, the loop filter's C2 and the phase error are set to the values at the end of FROM_RUN (endstate.py). They are held for 26 us, until the regulator has settled, then the loop runs by itself.
# The phase detector starts with DN on. The first reference edge (25.03 us) clears it; the first feedback edge belongs to the second reference edge (26.03 us).
main() {
P=/foss/designs/pll_compact; S=$P/sim; G=$S/signoff; K=$S/lock; c=$1; T=$2; from=${3:-lockQ_$c}; t=lockR_$c; rv=$(awk '$1 == "V37" {print $4}' $G/vcoH_$c.txt); cd $K; python3 $P/calfix8/endstate.py $from || exit 1
read -r V1 V2 PHI < <(python3 - $K/$from/end.json <<'PYEND'
import json, sys
e = json.load(open(sys.argv[1])); ff = 1 + e["f_off_MHz"] / 2402; lag = (e["ref1_us"] - e["rst_us"]) + e["phase_ns"] * 1e-3          # first feedback edge after the reset: reference edge + phase error
print(f"{e['vctrl_edge']:.6f} {e['c2_edge']:.6f} {0.586178 - (lag + 1) * ff:.6f}")
PYEND
)
mkdir -p /tmp/nospice; printf '#!/bin/bash\nexit 0\n' > /tmp/nospice/ngspice; chmod +x /tmp/nospice/ngspice; export PATH=/tmp/nospice:$PATH REFCHIP=1 RSTDIV=1 FBSHARP=1000 RSHUNT=1e15 TMAX=0.5n FDBK=1 RVCO=$rv KLU=1 CORNER=$c VCOVDD=$K/vcovddH_$c.txt LOOPNET=$P/calfix8/wire/new_loop/LOOP_lock.spice FBTAB=$K/fbtabH_$c.txt
UIC=1 TRST=24.625 python3 lock.py $t $T $V1 > $t.out 2>&1; [ -s $t/t.sp ] || { tail -3 $t.out; exit 1; }; export PATH=${PATH#/tmp/nospice:}
python3 - $t $V1 $V2 $PHI <<'PYEND' || exit 1
import re, sys
d, v1, v2, phi = sys.argv[1:]; s = open(d + "/t.sp").read(); a = f"BPRE VCTRL 0 I = (time < 10u) ? (v(vctrl)-{v1})/1k : 0"; assert s.count(a) == 1 and s.count(".ic v(ph)=0\n") == 1
open(d + "/t.sp", "w").write(s.replace(a, a.replace("10u", "26u")).replace(".ic v(ph)=0\n", f".ic v(ph)={phi}\n")); L = open(d + "/loop.spice").read(); m = re.findall(r"^BPREC2 .*$", L, re.M); assert len(m) == 1, m
n = m[0].replace("(time < 10u)", "(time < 26u)").replace(f"-{v1})/10k", f"-{v2})/2k"); assert n.count("26u") == 1 and n.count(v2 + ")/2k") == 1, n; open(d + "/loop.spice", "w").write(L.replace(m[0], n)); print(d, "start:", n)
PYEND
python3 $P/calfix6/paper/lockstream.py $K/$t || exit 1; cp $from/end.json $t/start.json; grep "^BPRE\|^\.ic\|^Vrstn\|^\.tran" $t/t_stream.sp; [ -n "$DRY" ] && exit
cd $t && echo "$(date +%T) $t start" && nice -n 3 ngspice -b -r wave.raw t_stream.sp > log.txt 2>&1; echo "$(date +%T) $t ended: $(tr '\r' '\n' < log.txt | grep -i 'timestep too small' | tail -1)"
}
main "$@"; exit
