#!/bin/bash
# loop (and RF) partition of both layouts, pads fed on all six terminals, ground as wiring only
main() {
  P=/foss/designs/pll_compact; S=$P/sim; F=$P/calfix8; Y=$P/calfix4/py; export PYTHONDONTWRITEBYTECODE=1
  for g in DACR4 TRKDAC TRKSEN VTN4; do for d in $P/calfix6/out_a $P/calfix5/out_final $P/layout/trk/out_res4; do [ -s $d/$g.gds ] && { cp $d/$g.gds $F/out_a/; break; }; done; done
  for v in ${VERS:-new}; do ( A=$F/out_a; [ $v = old ] && A=$F/old_a; for m in loop rf; do C=$([ $m = loop ] && echo LOOP_PART || echo RF_PART); D=$F/wire/${v}_$m
      nice -n 8 python3 $F/ext8.py $m $A > $A/ext8_$m.log 2>&1 || { echo "STOPPED: $v $m"; tail -4 $A/ext8_$m.log; exit 1; }
      rm -rf $D; mkdir -p $D; cd $D || exit 1; nice -n 8 python3 $Y/cuttaps.py $A/pex_$m/$C.gds $D/$C.gds $C || exit 1
      cp $A/pex_$m/magicrc_e .; sed "s#gds read .*#gds read $D/$C.gds#" $A/pex_$m/ext.tcl > ext.tcl; nice -n 8 magic -dnull -noconsole -rcfile magicrc_e ext.tcl > magic.log 2>&1 < /dev/null; [ -s ${C}_rcpex.spice ] || { echo "$v $m: no netlist"; exit 1; }
      python3 $Y/subtie.py ${C}_rcpex.spice a.spice
      [ $m = loop ] && { python3 $S/lock/linmoscap.py a.spice b.spice "$v layout, wiring-only ground, LOOP_PART" > lin.log 2>&1; grep -v -E "^D[^ ]* .* diode_(nd2ps|pd2nw)_06v0 " b.spice > c.spice; echo "$(date +%T) $v: $(grep -c "^R" c.spice) resistors, $(grep -c "^X" c.spice) devices"; python3 $F/rt.py c.spice LOOP_PART.res.ext | grep -A6 "^VDD\|^VSS" | grep -v nets; }
    done ) > $F/prep8b_$v.txt 2>&1 & done; wait; for v in ${VERS:-new}; do cat $F/prep8b_$v.txt; done; echo PREP8BDONE
}
main "$@"; exit
