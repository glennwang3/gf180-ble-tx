#!/bin/bash
# DRC + LVS of the E03 analog cells.  Log: check_cells.log
cd /foss/designs/pll_compact/layout/dac
for c in DACR VTN VCR; do
  bash ../drc.sh dac_cells.gds $c drc_$c > drc_$c.out 2>&1
  echo "$c DRC: $(tail -1 drc_$c.out)"
  python3 ../lvs_cell.py dac_cells.gds $c dac_cells.spice lvs_$c > lvs_$c.out 2>&1
  echo "$c LVS: $(grep -E "match uniquely|do not match|Property errors" lvs_$c.out | tail -2 | tr '\n' ' ')"
done
