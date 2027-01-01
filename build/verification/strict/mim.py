"""MIM rules of the manual (option B), read strictly, for every capacitor: markers, overlaps, via spacing on the top plate, areas.   python3 mim.py FILE.gds [FILE.gds]"""
import sys
import klayout.db as db
u = lambda v: int(round(v * 1000)); SQ = db.Region.Square
for f in sys.argv[1:]:
    ly = db.Layout(); ly.read(f); top = ly.cell("E03"); R = lambda l, d=0: db.Region(top.begin_shapes_rec(ly.layer(l, d))).merged() if ly.find_layer(l, d) is not None else db.Region()
    ft, m4, v4, v3, m5, mk, lm = R(75), R(46), R(41), R(40), R(81), R(117, 5), R(117, 10); plates = m4.interacting(ft); on = v4 & ft; off = v4.interacting(plates) - v4.interacting(ft); P = {}
    P["capacitors / bottom plates"] = (ft.count(), plates.count())
    P["MIMTM.7 FuseTop not inside CAP_MK"] = (ft - mk).count()
    P["MIMTM.12 capacitors without a MIM_L_MK length mark"] = (ft - ft.interacting(lm)).count(); P["   length marks"] = lm.count()
    P["MIMTM.3 bottom plate beyond FuseTop < 0.6"] = (ft.sized(u(.6)) - plates).count()
    P["MIMTM.4 FuseTop beyond its Via4 < 0.4"] = (on.sized(u(.4)) - ft).count()
    P["MIMTM.2 bottom plate beyond its Via4 < 0.4"] = (off.sized(u(.4)) - plates).count(), "of", off.count()
    P["MIMTM.5 FuseTop to the bottom plate's Via4 < 0.4"] = off.separation_check(ft, u(.4), False, SQ).count()
    P["MIMTM.9 Via4 on the top plate closer than 0.5 (square metric)"] = on.space_check(u(.5), False, SQ).count(), "smallest", next((d / 1000 for d in range(260, 1000, 20) if on.space_check(d + 20, False, SQ).count()), None)
    P["MIMTM.1 bottom plate to other Metal4 < 1.2"] = plates.separation_check(m4 - plates, u(1.2), False, SQ).count() + plates.space_check(u(1.2), False, SQ).count()
    P["MIMTM.6 FuseTop to FuseTop < 0.6"] = ft.space_check(u(.6), False, SQ).count()
    P["MIMTM.8a/8b area (um2)"] = (round(min(p.area() for p in ft.each()) / 1e6, 1), round(max(p.area() for p in ft.each()) / 1e6, 1))
    P["MIMTM.11 plates with more than one FuseTop"] = sum(1 for p in plates.each() if (ft & db.Region(p)).count() > 1)
    P["MIMTM.10 Via3 touching a bottom plate"] = v3.interacting(plates).count()
    P["MSLOT.9 FuseTop not covered by Metal5"] = (ft - m5).count(); P["   holes in Metal5 within 5 um of a FuseTop, drawn as closed openings"] = (m5.holes() & ft.sized(u(5))).count()
    print("==", f); [print("  ", k, v) for k, v in P.items()]
