#!/usr/bin/env python3
"""Separate supply wires for the digital part (2027-01-01).  Metal5, Via4 and nothing else: no device, no schematic change.

Until now the UART / modulator, the DAC with its drivers, the phase detector, the charge pump and the bias block drew their current through the same vdd strap and vss wires as the
VCO's regulator (1.6 ohm of vdd and 1.7 ohm of vss wiring in common).  The DAC's supply current changes with every code (+-24 uA) and the logic draws 14 pC at each rising clock edge.
Both moved the regulator's supply, the regulator passes that on to VDD_VCO (x 0.42 below 0.1 MHz, x 2 at 1 MHz, x 5 at 8 - 30 MHz), and the VCO turned it into 0.3 - 0.6 MHz of
frequency error per 125 ns slot while a packet was sent.  Now these blocks (the "west side") have their own wires from the vdd and vss pads:
  CUT    vdd: the Metal5 link to the chain's rail at x = -66 .. -61;  vss: the crossing at (-75, 57) is regrouped (west + bias on one side, regulator + VCO on the other)
  VDD    Metal5 from the vdd pad down beside the old strap, between the regulator and the 100 pF capacitor (inside the block's old outline), along the loop filter's lower edge and up
         to the UART's vdd.  It does not cross ANT
  VSS    6 um Metal5 from the vss pad's bar down over the UART to its vss bar, and a 9 um wire below the pad bar to the ground rail of the DAC's drivers (its code-dependent current
         through a long ground path would cost linearity: 5 steps at 19 ohm, 2 at the 8 ohm of the old wiring, 0.8 at 2.5 ohm)
  UART   the UART's lower vdd bar now belongs to the wide vdd wire.  A signal track of the UART runs 0.52 um below it for 31 um.  Next to wide Metal5 the rule is 0.60 um (MT.2b); the bar itself
         is 1.6 um wide, so the rule does not apply there, but if a tool counted the whole piece of metal as wide, it would.  The bar is trimmed by 0.14 um along the track: 0.66 um
Coordinates: PLL frame, um.      apply(ly, top)  or  python3 starwire.py IN.gds OUT.gds"""
import sys
import klayout.db as db

M4, V4, M5 = (46, 0), (41, 0), (81, 0)
CUT5 = [(-66.00, 65.90, -61.00, 68.70),                                        # vdd link west side - chain
        (-76.20, 55.50, -75.15, 57.80), (-76.00, 57.72, -73.80, 58.72),        # vss crossing: west arm and bias arm away from the regulator's / VCO's arms
        (-68.50, -153.80, -43.50, -150.70)]                                    # notch in the lower left corner of the regulator's vdd bar, for the new wire to pass
ADD5 = [(-78.20, 55.72, -76.20, 60.72), (-78.20, 58.72, -73.90, 60.72),        # vss: west arm to the bias arm
        (92.00, -159.70, 102.00, 226.00), (-45.40, -159.70, 102.00, -154.60), (-45.40, -155.00, -44.10, -151.30), (-93.50, -153.68, -44.10, -151.30),   # vdd, west side
        (-93.50, -160.10, -76.60, -151.30), (-323.40, -166.70, -83.50, -156.70), (-323.40, -166.70, -319.00, 48.30),
        (-324.60, -125.49, -323.30, -123.89),                                  # ... also to the UART's lower vdd bar
        (-563.50, 131.30, -557.50, 200.60), (-563.50, 31.00, -557.50, 129.10), (-557.60, 44.97, -488.00, 50.97),                                        # vss, west side
        (-563.50, 188.50, -182.00, 197.50), (-190.40, 111.00, -182.00, 189.00)]                                                                         # ... and to the vss rail of the DAC's drivers (TRKDAC)
VIA4 = [((-561.84, 131.40, -560.24, 141.10), 0.70), ((-561.84, 119.30, -560.24, 129.00), 0.70),       # on the UART's vss strap (Metal4), both sides of the signal at y = 130
        ((-190.40, 112.10, -182.00, 113.30), 0.60)]                             # on TRKDAC's vss rail (Metal4)
TRIM5 = (-559.56, -125.60, -526.72, -125.35)                                    # the UART's vdd bar (y -125.49 .. -123.89) along its signal track (y -126.45 .. -126.01)
W, ENC = 0.26, 0.12                                                             # via4 size, distance to the Metal4 edge


def box(b):
    return db.Box(*[int(round(v * 200)) * 5 for v in b])


def trim(ly, top):
    """cut TRIM5 out of the UART's own Metal5; the cell is used once"""
    l5, l4v = ly.layer(*M5), ly.layer(*V4); w = db.Region(box(TRIM5)); it = top.begin_shapes_rec_touching(l5, box(TRIM5)); hit = []
    while not it.at_end():
        if not (db.Region(it.shape().polygon.transformed(it.itrans())) & w).is_empty(): hit.append((it.cell(), it.itrans(), it.shape().polygon))
        it.next()
    assert len(hit) == 1, hit; cell, t, poly = hit[0]; assert sum(i.size() for c in ly.each_cell() for i in c.each_inst() if i.cell.cell_index() == cell.cell_index()) == 1, "the cell is used more than once"
    near = db.Region(top.begin_shapes_rec_touching(l4v, box(TRIM5).enlarged(300, 300))); assert near.is_empty(), "a via4 near the trimmed edge"
    old = db.Region(poly); new = (old - w.transformed(t.inverted())).merged(); sh = cell.shapes(l5); s = [s for s in sh.each() if s.is_box() and s.polygon == poly or s.is_polygon() and s.polygon == poly]; assert len(s) == 1; sh.erase(s[0]); sh.insert(new)
    print(f"starwire: {cell.name}: Metal5 bar trimmed by {(old - new).area() / 1e6:.2f} um2")


def apply(ly, top):
    l5, l4, v4 = (ly.layer(*x) for x in (M5, M4, V4)); before = {n: db.Region(top.begin_shapes_rec(l)).merged() for n, l in (("m5", l5), ("m4", l4), ("v4", v4))}
    cut, add = db.Region([box(b) for b in CUT5]), db.Region([box(b) for b in ADD5]).merged()
    assert (before["v4"] & cut).is_empty(), "a via4 lies in a cut"
    # the cuts lie on the top level's own Metal5
    sh = top.shapes(l5); touched = [s for s in sh.each_touching(cut.bbox()) if not (db.Region(s.polygon) & cut).is_empty()]
    own = db.Region([s.polygon for s in touched]).merged(); inside = (before["m5"] & cut).merged(); assert (inside - own).is_empty(), "cut metal belongs to a block"
    for s in touched: sh.erase(s)
    sh.insert((own - cut).merged()); sh.insert(add); n = 0
    for b, P in VIA4:
        q = box(b); pl = before["m4"] & db.Region(q); assert pl.area() == q.area(), ("no Metal4 under the vias", b)
        nx, ny = int((b[2] - b[0] - 2 * ENC - W) / P) + 1, int((b[3] - b[1] - 2 * ENC - W) / P) + 1; x0, y0 = (b[0] + b[2]) / 2 - (nx - 1) * P / 2, (b[1] + b[3]) / 2 - (ny - 1) * P / 2
        for i in range(nx):
            for k in range(ny):
                x, y = x0 + i * P, y0 + k * P; top.shapes(v4).insert(box((x - W / 2, y - W / 2, x + W / 2, y + W / 2))); n += 1
    after = db.Region(top.begin_shapes_rec(l5)).merged(); new = (after - before["m5"]).merged(); gone = (before["m5"] - after).merged()
    # new metal may touch only vdd / vss: checked by the caller with the net list; here only the distance to other Metal5
    trim(ly, top); print(f"starwire: {n} via4, Metal5 +{new.area() / 1e6:.0f} / -{gone.area() / 1e6:.1f} um2, {new.count()} new pieces, {gone.count()} cuts"); return new, gone


if __name__ == "__main__":
    ly = db.Layout(); ly.read(sys.argv[1]); apply(ly, ly.cell("PLL_C5")); ly.write(sys.argv[2])
