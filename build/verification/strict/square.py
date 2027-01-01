"""Spacing rules in the strictest metric: corner to corner measured as a square (a tool may do that), for the layout Calibre checked and the new one.   python3 square.py OLD.gds NEW.gds"""
import sys
import klayout.db as db
S, EU = db.Region.Square, db.Region.Euclidian; u = lambda v: int(round(v * 1000)); out = []
for f in sys.argv[1:3]:
    ly = db.Layout(); ly.read(f); top = ly.cell("E03"); c = {}
    def R(l, d=0):
        if (l, d) not in c: i = ly.find_layer(l, d); c[(l, d)] = db.Region(top.begin_shapes_rec(i)).merged() if i is not None else db.Region()
        return c[(l, d)]
    comp, poly, nw, np_, pp, co, sab = R(22), R(30), R(21), R(32), R(31), R(33), R(49); gate = poly & comp; lvc = comp; T = {}
    M = {"Metal1": (R(34), .23), "Metal2": (R(36), .28), "Metal3": (R(42), .28), "Metal4": (R(46), .28), "Metal5": (R(81), .46)}; V = {"Via1": R(35), "Via2": R(38), "Via3": R(40), "Via4": R(41)}
    sp = [("n-well space 0.6", nw, .6), ("COMP space 0.28", comp, .28), ("Poly2 space 0.24", poly, .24), ("Nplus space 0.4", np_, .4), ("Pplus space 0.4", pp, .4), ("contact space 0.25", co, .25), ("FuseTop space 0.6", R(75), .6), ("SAB space 0.42", sab, .42)] + [(f"{n} space {d}", r, d) for n, (r, d) in M.items()] + [(f"{n} space 0.26", r, .26) for n, r in V.items()]
    for n, r, d in sp: T[n] = [list(r.space_check(u(d), False, m).each()) for m in (S, EU)]
    for n, a, b, d in (("field Poly2 - COMP 0.1", poly, comp, .1), ("contact - gate 0.15", co & comp, gate, .15), ("contact on Poly2 - COMP 0.17", co & poly, comp - poly, .17), ("Nplus - p+ COMP 0.16", np_, comp & pp, .16), ("Pplus - n+ COMP 0.16", pp, comp & np_, .16), ("n-well - n+ COMP outside 0.43", nw, (comp & np_) - nw, .43), ("n-well - p+ tap outside 0.12", nw, (comp & pp) - nw, .12)):
        T[n] = [list(a.separation_check(b, u(d), False, m).each()) for m in (S, EU)]
    out.append(T)
bad = 0
for n in out[0]:
    o, w = out; a, b = len(o[n][0]), len(w[n][0]); bad += b > a; old = {str(e.bbox()) for e in o[n][0]}; new = [e.bbox().to_dtype(0.001) for e in w[n][0] if str(e.bbox()) not in old]
    print(f"{n:32s} square metric: {a} in the checked layout, {b} now; euclidean: {len(o[n][1])}, {len(w[n][1])}" + (f"   new places: {len(new)} e.g. " + " ".join(str(x) for x in new[:3]) if new else ""))
print("rules with more places than the checked layout:", bad)
