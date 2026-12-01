#!/usr/bin/env python3
"""Summary of a KLayout DRC report (.lyrdb): violations per rule, the rule's text, and where the first ones are (um,
in the coordinates of the cell they are reported in).      python3 drcsum.py REPORT.lyrdb [MAX_PLACES]"""
import sys
import klayout.db  # noqa: F401  (shape types)
import klayout.rdb as krdb

rep = krdb.ReportDatabase("r")
rep.load(sys.argv[1])
n_max = int(sys.argv[2]) if len(sys.argv) > 2 else 5
by = {}
for it in rep.each_item():
    by.setdefault(it.category_id(), []).append(it)
total = 0
for cid, items in sorted(by.items(), key=lambda q: -len(q[1])):
    c = rep.category_by_id(cid)
    total += len(items)
    text = " ".join(c.description.split())[:170]
    print(f"{c.name():22s} {len(items):6d}   {text}")
    for it in items[:n_max]:
        box = None
        for v in it.each_value():
            s = v.edge_pair().bbox() if v.is_edge_pair() else v.polygon().bbox() if v.is_polygon() else \
                v.box() if v.is_box() else v.edge().bbox() if v.is_edge() else None
            if s is not None:
                box = s if box is None else box + s
        cell = rep.cell_by_id(it.cell_id()).name()
        print(f"      {cell}: " + (f"({box.left:.2f}, {box.bottom:.2f}) .. ({box.right:.2f}, {box.top:.2f})" if box is not None else "no shape (whole chip)"))
print(f"TOTAL {total} violations in {len(by)} rules")
