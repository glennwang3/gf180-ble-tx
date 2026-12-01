#!/usr/bin/env python3
"""Control layout for a DRC setup: one good and two deliberately bad shapes, so a clean result on the chip means something.
    good  Metal1 1 x 20 um
    bad   Metal1 0.10 um wide (too narrow), two Metal2 lines 0.10 um apart (too close)
    python3 mk_drc_control.py OUT.gds"""
import sys
import klayout.db as kdb

ly = kdb.Layout()
ly.dbu = 0.001
top = ly.create_cell("CONTROL")
m1, m2 = ly.layer(34, 0), ly.layer(36, 0)
top.shapes(ly.layer(0, 0)).insert(kdb.DBox(-5, -5, 45, 25))
top.shapes(m1).insert(kdb.DBox(0, 0, 1, 20))
top.shapes(m1).insert(kdb.DBox(10, 0, 10.10, 20))
top.shapes(m2).insert(kdb.DBox(20, 0, 21, 20))
top.shapes(m2).insert(kdb.DBox(21.10, 0, 22.10, 20))
ly.write(sys.argv[1])
print("wrote", sys.argv[1])
