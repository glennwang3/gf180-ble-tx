#!/usr/bin/env python3
"""flat.py IN.gds CELL OUT.gds: flatten CELL, keep only the top cell's own labels (as export_e03.check does)."""
import sys
import klayout.db as db
src, cell, out = sys.argv[1:4]
ly = db.Layout(); ly.read(src)
top = ly.cell(cell)
keep = [(li, s.text.dup()) for li in ly.layer_indexes() for s in top.shapes(li).each() if s.is_text()]
print("top-cell labels:", len(keep))
for li, t in keep:
    print("  ", ly.get_info(li), t.string, t.x * ly.dbu, t.y * ly.dbu)
top.flatten(True)
for li in ly.layer_indexes():
    sh = top.shapes(li)
    for s in [s for s in sh.each() if s.is_text()]:
        sh.erase(s)
for li, t in keep:
    top.shapes(li).insert(t)
ly.cleanup()
ly.write(out)
