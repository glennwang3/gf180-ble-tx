#!/usr/bin/env python3
"""RF driver (the inverter between the doubler and the RF chain, in Differential_VCO_LC) made twice as wide: NFET 1 -> 2 um, PFET 2 -> 4 um.

Why: with the correct wiring capacitance (docs/extraction_correction.md) the RF chain has about 6 dB less gain than the post-layout simulations showed.
This inverter brings part of it back, chain12.py the rest.  Both transistors grow to the left on the same gate line; their two well taps move out of the way with their via stacks,
and the unused ends of the old output wire are cut.      python3 driver2x.py IN.gds OUT.gds"""
import sys
import klayout.db as db
CELL = "Differential_VCO_LC"


def driver2x(ly, verbose=True):
    c = ly.cell(CELL); assert c is not None and abs(ly.dbu - 0.001) < 1e-9
    S = lambda l: c.shapes(ly.layer(l, 0)); B = db.Box

    def swap(l, old, new):
        """replace one existing box; it has to be there exactly once"""
        hit = [s for s in S(l).each() if not s.is_text() and s.is_box() and s.box == B(*old)]
        assert len(hit) == 1, (l, old, len(hit)); S(l).erase(hit[0])
        if new: S(l).insert(B(*new))
    # the two taps with their stacks up to the Metal4 rails
    def move(layers, box, dx):
        w = B(*box); n = 0
        for l in layers:
            for s in [s for s in S(l).each() if not s.is_text() and s.is_box() and s.box.inside(w)]: b = s.box.moved(dx, 0); S(l).erase(s); S(l).insert(b); n += 1
        return n
    n1 = move((22, 33, 34, 35, 36, 38, 42, 40, 31), (-19240, 3310, -18460, 4090), -400); n2 = move((22, 33, 34, 35, 36, 38, 42, 40, 32), (-19710, 7020, -18930, 7800), -1900)
    # NFET: 1.0 um more to the left
    for y0, y1 in ((3500, 3920), (3920, 4580), (4580, 5000)): swap(22, (-17330, y0, -16330, y1), (-18330, y0, -16330, y1))
    swap(30, (-17630, 4110, -16030, 4390), (-18630, 4110, -16030, 4390)); swap(32, (-17570, 3330, -16090, 5170), (-18570, 3330, -16090, 5170))
    for x in (-17450, -17960):
        for y in (3600, 4680): S(33).insert(B(x, y, x + 220, y + 220))
    S(34).insert(B(-18040, 3520, -16640, 3900)); S(34).insert(B(-18040, 4600, -16640, 4980))
    # PFET: 2.0 um more to the left
    for y0, y1 in ((6040, 6500), (6500, 7160), (7160, 7620)): swap(22, (-18340, y0, -16340, y1), (-20340, y0, -16340, y1))
    swap(30, (-18640, 6690, -16040, 6970), (-20640, 6690, -16040, 6970)); swap(31, (-18580, 5870, -16100, 7790), (-20580, 5870, -16100, 7790))
    for x in (-18470, -18980, -19490, -20000):
        for y in (6160, 7280): S(33).insert(B(x, y, x + 220, y + 220))
    S(34).insert(B(-20080, 6080, -16640, 6460)); S(34).insert(B(-20080, 7200, -16640, 7580))
    # dead ends of the output wire
    cut = db.Region(B(-20040, 6460, -19660, 7020)) + db.Region(B(-20040, 4060, -19660, 5400)); m = db.Region()
    for s in [s for s in S(34).each() if not s.is_text() and s.bbox().touches(B(-20040, 4060, -19660, 7020)) and s.bbox().right > -18000 and s.bbox().height() > 2000]: m.insert(s.polygon); S(34).erase(s)
    assert m.count() == 1; S(34).insert(m - cut)
    if verbose: print(f"  RF driver: NFET 2 um, PFET 4 um; {n1} + {n2} tap shapes moved")


if __name__ == "__main__":
    ly = db.Layout(); ly.read(sys.argv[1]); driver2x(ly); ly.write(sys.argv[2]); print("wrote", sys.argv[2])
