#!/usr/bin/env python3
"""Control layout for the antenna rules: two 3.3 V gates of 0.3 x 1 um (0.3 um2).
    bad    its poly is joined to a 100 x 100 um Metal1 plate (ratio about 33,000)
    good   its poly is joined to a 1 x 1 um Metal1 piece     (ratio about 3)
    python3 mk_drc_control_ant.py OUT.gds"""
import sys
import klayout.db as kdb

ly = kdb.Layout()
ly.dbu = 0.001
top = ly.create_cell("CONTROL_ANT")
comp, nplus, poly, cont, m1 = (ly.layer(n, 0) for n in (22, 32, 30, 33, 34))


def gate(x, plate):
    b = lambda layer, *q: top.shapes(layer).insert(kdb.DBox(x + q[0], q[1], x + q[2], q[3]))   # noqa: E731
    b(comp, 0, 0, 3, 1)
    b(nplus, -0.5, -0.5, 3.5, 1.5)
    b(poly, 1.35, -0.5, 1.65, 5)
    b(poly, 1.0, 5, 2.0, 6)
    b(cont, 1.39, 5.39, 1.61, 5.61)
    b(m1, *plate)


gate(0, (1.0, 5, 101, 105))
gate(150, (1.0, 5, 2.0, 6))
top.shapes(ly.layer(0, 0)).insert(kdb.DBox(-10, -10, 170, 120))
ly.write(sys.argv[1])
print("wrote", sys.argv[1], "(bad gate near x = 1.5, good gate near x = 151.5)")
