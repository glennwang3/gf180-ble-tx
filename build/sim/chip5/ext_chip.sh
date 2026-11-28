#!/bin/bash
# Full-chip extraction of PLL_C5 (5LM) for the pins-only simulations: the lvs_top flat GDS (every top-level net
# labelled), magic with the 5LM Schottky-fix tech, device extraction + parasitic capacitance to substrate / coupling
# (cthresh 0.5 fF), no resistance.  Output: chip_cpex.spice (subckt PLL_C5, ports = the labelled nets).
cd /foss/designs/pll_compact/sim/chip5
GDS=/foss/designs/pll_compact/layout/lm5/lvs_top_c5/PLL_C5_flat.gds
printf 'crashbackups stop\ntech load {/foss/designs/pll_compact/layout/lm5/tech/gf180mcuD_sk.tech}\nscalegrid 1 10\ndrc off\n' > magicrc
cat > ext.tcl <<TCL
gds read $GDS
load PLL_C5
select top cell
extract all
ext2spice lvs
ext2spice cthresh 0.5
ext2spice -o chip_cpex.spice
quit -noprompt
TCL
magic -dnull -noconsole -rcfile magicrc ext.tcl > magic.log 2>&1
echo "devices X: $(grep -c '^X' chip_cpex.spice)  C: $(grep -c '^C' chip_cpex.spice)"
grep -m1 '^.subckt' chip_cpex.spice | cut -c1-300
