#!/bin/bash
# RF netlist of a layout for runs with supply current: pads fed on all six terminals, ground as wiring only (tap contacts removed), every wiring capacitance once, field solver values on
# the ring, varactor and well junctions.  Same steps as mkrf.sh + junctions.py.      txprep8.sh old|new   -> calfix8/tx_<v>/pex_rf
main() {
  P=/foss/designs/pll_compact; F=$P/calfix8; Y=$P/calfix4/py; v=$1; D=$F/wire/${v}_rf; X=$F/tx_$v/pex_rf; mkdir -p $X $D/conly; cd $D/conly || exit 1; export PYTHONDONTWRITEBYTECODE=1
  cp ../magicrc_e .; printf "gds read $D/RF_PART.gds\nload RF_PART\nselect top cell\nextract all\next2spice lvs\next2spice cthresh 0\next2spice rthresh 0\next2spice -o c.spice\nquit -noprompt\n" > c.tcl
  nice -n 8 magic -dnull -noconsole -rcfile magicrc_e c.tcl > magic.log 2>&1 < /dev/null; cd $D
  sub=$(python3 $Y/subtie.py RF_PART_rcpex.spice /dev/null | grep -o "w_n[0-9]*_n[0-9]*#\?" | sort -u | head -1); echo "$v: substrate net $sub"
  python3 $Y/rebuild.py RF_PART_rcpex.spice RF_PART.res.ext conly/c.spice once.spice "${sub%#}=VSS" | sed -n 1,3p && python3 $Y/fsnet.py once.spice fs.spice $P/calfix4/once/fc/fc01.log | tail -2 && python3 $Y/subtie.py fs.spice tied.spice | cut -c1-200 && python3 $P/calfix6/junctions.py tied.spice $X/RF_PART_rcpex.spice && cp RF_PART.res.ext $X/
  ls -la $X; grep -m1 "^.subckt" $X/RF_PART_rcpex.spice | cut -c1-300; echo "plain version's ports:"; grep -m1 "^.subckt" $P/calfix6/tx/pex_rf/RF_PART_rcpex.spice | cut -c1-300
}
main "$@"; exit
