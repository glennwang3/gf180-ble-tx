#!/bin/bash
# ext_rc.sh (2026-12-07): full-chip RC extraction of PLL_C5 for pins-only runs with wire resistance. Same flat GDS and
# tech as chip_res4/ext_chip.sh (C only), recipe as layout/lm5/pex_rf6_int/ext.tcl (the sign-off RF partition):
# extract do resistance, extresist tolerance 1, ext2spice extresist on; cthresh 0.5 fF as the C-only full chip.
# Memory capped (ulimit -v 3 GB) and nice 19 so the running simulations are not starved.
cd /foss/designs/pll_compact/sim/chip5/chip_rc
GDS=/foss/designs/pll_compact/layout/trk/out_res4/lvs_top/PLL_C5_flat.gds
cp ../chip_res4/magicrc magicrc
cat > ext.tcl <<TCL
gds read $GDS
load PLL_C5
select top cell
extract do resistance
extract all
ext2sim labels on
ext2sim
extresist tolerance 1
extresist all
ext2spice lvs
ext2spice cthresh 0.5
ext2spice extresist on
ext2spice -o chip_rcpex.spice
quit -noprompt
TCL
ulimit -v 3000000
START=$(date +%s)
nice -n 19 timeout 4h magic -dnull -noconsole -rcfile magicrc ext.tcl > magic.log 2>&1
echo "rc=$? $(( $(date +%s) - START )) s" > done.txt
for k in X R C D; do echo "$k $(grep -c "^$k" chip_rcpex.spice)"; done >> done.txt
