#!/bin/bash
# the slim supply layout against main 4b021ff.   slim_checks.sh STAGE ...   stages: geo (areas, vias, ANT overlap), paths (solve5.py),
# rf (extraction + capacitance), run (channel 37, 15 ns, VDD_VCO held, and 60 ns with the real regulator)
main() {
  P=/foss/designs/pll_compact; L=$P/layout; B=$L/lm5/backup_main_4b021ff; N=$L/lm5/PLL_C5.gds
  cd $L && export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10 PADFRAME=v9
  echo "PLL_C5.gds $(md5sum < $N | cut -c1-32)"
  for st in "$@"; do case $st in
  geo)
    for g in $B/PLL_C5.gds $N; do python3 pwrstat.py $g 2>&1 | grep -v power_metal; done;;
  paths)
    cd $P/sim/bars
    for n in VSS VDD ANT; do
      python3 solve5.py $n $N > paths_slim_$n.txt 2>&1
      for w in v9 slim; do echo "$n $w: $(grep -E 'IR drop|ohm to the pin|in total' paths_${w}_$n.txt | sed 's/^ *//' | tr '\n' ' ' | cut -c1-330)"
        grep -E "^ +via[1-4]:|over its limit|^ +M[1-5]" paths_${w}_$n.txt | cut -c1-150 | sed "s/^/    /" | grep -E "via|M[2-5]" | head -${NSHOW:-14}; done
    done; cd $L;;
  rf)
    rm -rf lm5/pex_slim_rf
    PEX_OUT=pex_slim_rf PEX_PADS=1 python3 extract_rf.py > lm5/pex_slim_rf.log 2>&1; grep -E "devices|Traceback|Error" lm5/pex_slim_rf.log
    python3 - <<'PY'
import re
from collections import defaultdict
def tot(p):
    d, pair = defaultdict(float), defaultdict(float)
    for ln in re.sub("[" + chr(10) + "][+]", " ", open(p).read()).splitlines():
        t = ln.split()
        if t and t[0][0] == "C" and len(t) >= 4:
            m = re.match(r"([0-9.eE+-]+)([a-z]?)", t[3])
            v = float(m.group(1)) * {"f": 1, "p": 1e3, "a": 1e-3, "": 1e15}[m.group(2)]
            a, b = sorted(x.split(".")[0] for x in t[1:3])
            for n in {a, b}: d[n] += v
            if a != b: pair[(a, b)] += v
    return d, pair
(a, pa), (b, pb) = tot("lm5/pex_v9_rf/RF_PART_rcpex.spice"), tot("lm5/pex_slim_rf/RF_PART_rcpex.spice")
print("ANT capacitance (fF): main 4b021ff", round(a["PA_DRAIN"], 1), " slim", round(b["PA_DRAIN"], 1), f"({b['PA_DRAIN'] - a['PA_DRAIN']:+.1f})")
for q in ("VDD", "VSS"):
    k = tuple(sorted(("PA_DRAIN", q)))
    print(f"  ANT to {q}: {pa[k]:.1f} -> {pb[k]:.1f} fF")
print("  largest signal couplings to ANT:", {k: f"{pa[k]:.2f} -> {v:.2f}" for k, v in sorted(pb.items(), key=lambda t: -t[1]) if "PA_DRAIN" in k and "VSS" not in k and "VDD" not in k and v > 0.3})
print("capacitance change of the RF nets (fF):", {n: round(b[n] - a[n], 2) for n in ("D1", "RF_DRV1", "CORE_CLK", "VTUNE", "TAIL_BIAS", "VDD_VCO", "O1P", "O2P", "DOUBLER_K", "PRESCALED", "VCTRL", "DAC_M", "CP_IBIAS")})
PY
    ;;
  run)
    cd $P/sim/bars
    export NET_PADS=$L/lm5/pex_slim_rf BOARD=1
    for c in "ss50 0.0500 1.90 2.93" "ff-40 0.0549 0.60 1.82" "tt27 0.0511 1.00 2.34" "tt50 0.0510 1.10 2.42"; do set -- $c
      ( rm -rf s_$1; TFIRST=0.015 VCOCLAMP=$4 bash ../signoff/slotrun.sh python3 bars.py s_$1 bond $1 $2 $3 > s_$1.out 2>&1; echo "$(python3 quickres.py s_$1 | sed 's/per 2 ns: ripple/ripple/; s/, output [0-9 ]* mV; PA ground/; PA ground/')" ) &
      sleep 1
    done
    wait
    echo "=== same VDD_VCO: main 4b021ff (v_*) and slim (s_*)"
    for c in tt27 ff-40 tt50 ss50; do python3 speccmp.py v_$c s_$c; done; cd $L;;
  esac; done
  echo "SLIMCHECKSDONE ($*)"
}
main "$@"; exit
