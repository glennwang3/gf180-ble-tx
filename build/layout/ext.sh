#!/bin/bash
# ext.sh <gds> <cell> <outdir>: magic (gf180mcuD 5LM tech) flat LVS extraction -> <outdir>/<cell>.spice
gds=$(readlink -f $1); cell=$2; out=$3
HERE=$(dirname $(readlink -f $0))
mkdir -p $out; cd $out
TECH=${EXT_TECH:-$HERE/lm5/tech/gf180mcuD_sk.tech}    # = lm.TECH
printf 'crashbackups stop\ntech load {%s}\nscalegrid 1 10\ndrc off\n' "$TECH" > magicrc_e
cat > ext.tcl <<TCL
gds read $gds
load $cell
select top cell
extract all
ext2spice lvs
ext2spice -o ${cell}.spice
quit -noprompt
TCL
magic -dnull -noconsole -rcfile magicrc_e ext.tcl > magic.log 2>&1
grep -c "^X" ${cell}.spice
