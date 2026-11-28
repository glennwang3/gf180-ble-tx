#!/bin/bash
# E03 tape-out export of PLL_C5 (5LM) -> pll_compact/tapeout_e03_c5, then checks on the exported GDS:
# flat LVS vs the delivered reference (export_e03.py check), DRC variant D, antenna.  Log: export5.log
cd /foss/designs/pll_compact/layout
export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10
R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
python3 export_e03.py check 2>&1 | grep -v "patch_class\|Warning"
T=/foss/designs/pll_compact/tapeout_e03_c5
cd $T
rm -rf drc drc_ant
python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc --thr=4 --run_mode=deep > drc.log 2>&1
echo "E03 DRC: $(python3 /foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py drc/*_main.lyrdb | tail -1)"
python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc_ant --thr=2 --run_mode=deep --antenna_only > drc_ant.log 2>&1
echo "E03 antenna: $(python3 /foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py drc_ant/*.lyrdb | tail -1)"
python3 - <<'EOF'
import klayout.db as db
ly = db.Layout(); ly.read("gds/E03.gds")
t = ly.top_cells()
c = ly.cell("E03")
print("top cells:", [x.name for x in t], " bbox", c.dbbox())
for (l, d, n) in ((53, 0, "MetalTop"), (82, 0, "Via5")):
    li = ly.find_layer(l, d)
    k = 0 if li is None else sum(1 for _ in c.begin_shapes_rec(li))
    print(f"6LM-only {n}: {k} shapes")
pins = sorted({s.shape().text.string for li in ly.layer_indexes() if ly.get_info(li).datatype == 10
               for s in [it for it in [c.begin_shapes_rec(li)]][0].each() if s.shape().is_text()} if False else [])
EOF
python3 - <<'EOF'
import klayout.db as db
ly = db.Layout(); ly.read("gds/E03.gds"); c = ly.cell("E03")
names = []
for li in ly.layer_indexes():
    for s in c.shapes(li).each():
        if s.is_text():
            names.append((s.text.string, ly.get_info(li).layer))
print("E03 pin labels:", sorted(names))
EOF
echo EXPORTDONE
