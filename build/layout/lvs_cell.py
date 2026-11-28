#!/usr/bin/env python3
"""lvs_cell.py <gds> <cell> <ref.spice> <outdir>: flatten (keeping top labels) then magic+netgen LVS (gf180mcuE)."""
import os, sys, subprocess
import klayout.db as db
gds, cell, ref, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
ly = db.Layout(); ly.read(gds); top = ly.cell(cell)
if os.environ.get("DROP_SUB_LABELS") == "1":        # subcell labels would join nets across instances (TS_PFD)
    for c in ly.each_cell():
        if c.cell_index() != top.cell_index():
            for li in ly.layer_indexes():
                sh = c.shapes(li)
                for s in [s for s in sh.each() if s.is_text()]:
                    sh.erase(s)
top.flatten(True)
ly.cleanup()
flat = os.path.join(out, cell + "_flat.gds")
ly.write(flat)
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import lm  # noqa: E402  (LM5=1: gf180mcuD 5LM magic tech; LM5=0: the 6LM gf180mcuE tech)
os.environ["TECH"] = lm.TECH
subprocess.run(["bash", os.path.join(here, "lvs.sh"), flat, cell, ref, out], check=False)
