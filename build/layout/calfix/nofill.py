#!/usr/bin/env python3
"""Fill marker over the VCO and the RF chain: added metal would slow both.      python3 nofill.py IN.gds OUT.gds"""
import sys
import klayout.db as db


def nofill(ly, top, cells=("RF_CHAIN_PA", "Differential_VCO_LC")):
    """marker PMNDMY (152/5) over the VCO and the RF chain: the fill generator keeps its metal 6 um away from it"""
    n = 0
    for i in top.each_inst():
        if ly.cell(i.cell_index).name in cells: top.shapes(ly.layer(152, 5)).insert(i.bbox()); n += 1
    assert n == len(cells), n; print(f"  fill marker over {n} cells")


if __name__ == "__main__":
    ly = db.Layout(); ly.read(sys.argv[1]); nofill(ly, ly.top_cell()); ly.write(sys.argv[2]); print("wrote", sys.argv[2])
