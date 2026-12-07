#!/bin/bash
# ext_unique.sh: flat magic extraction of the tapeout GDS (top labels only), twice:
#   plain/   as the sign-off flow (export_e03.check)
#   unique/  with "extract unique" first: same-name labels on pieces of metal that are not connected get _uqN suffixes
cd /foss/designs/pll_compact/audit_1206
python3 flat.py A01_topcell.gds E03 E03_flat.gds > flat.log 2>&1 || exit 1
TECH=/foss/designs/pll_compact/layout/lm5/tech/gf180mcuD_sk.tech
for m in plain unique; do
  mkdir -p $m; cd $m
  printf 'crashbackups stop\ntech load {%s}\nscalegrid 1 10\ndrc off\n' "$TECH" > magicrc_e
  { echo "gds read ../E03_flat.gds"; echo "load E03"; echo "select top cell"
    [ $m = unique ] && echo "extract unique"
    echo "extract all"; echo "ext2spice lvs"; echo "ext2spice -o E03.spice"; echo "quit -noprompt"; } > ext.tcl
  magic -dnull -noconsole -rcfile magicrc_e ext.tcl > magic.log 2>&1
  echo "$m: $(grep -c '^X' E03.spice) devices"
  cd ..
done
echo EXTDONE
