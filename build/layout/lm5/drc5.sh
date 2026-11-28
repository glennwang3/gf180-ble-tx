#!/bin/bash
# drc5.sh <gds> <topcell> <outdir> [extra run_drc args]  -> GF180MCU KLayout DRC, variant D (5LM, 11K top, MIM-B):
# the Chipathon 2026 shuttle stack.  Also flags any 6LM-only shape (MetalTop 53/0, Via5 82/0), which variant D ignores.
gds=$1; top=$2; out=$3; shift 3
mkdir -p $out
python3 $PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py --path=$gds --variant=D --topcell=$top \
    --run_dir=$out --thr=4 --run_mode=deep "$@" > $out/drc.log 2>&1
python3 /foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py $out/*_main.lyrdb 2>/dev/null || \
    python3 /foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py $out/*.lyrdb
python3 - "$gds" "$top" <<'EOF'
import sys, klayout.db as db
ly = db.Layout(); ly.read(sys.argv[1])
c = ly.cell(sys.argv[2])
for (l, d, n) in ((53, 0, "MetalTop"), (82, 0, "Via5"), (53, 10, "MetalTop label")):
    li = ly.find_layer(l, d)
    k = 0 if li is None else sum(1 for _ in c.begin_shapes_rec(li))
    if k:
        print(f"6LM-ONLY {n} ({l}/{d}): {k} shapes")
EOF
