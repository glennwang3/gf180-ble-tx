"""Metal spaces below the wide-metal limit (Mn.2b 0.3 um, MT.2b 0.6 um) next to every connected piece of metal that holds a 10 x 10 um square anywhere.  The rule is about the wide part
only; this is the strictest way to read it.   python3 wide.py FILE.gds"""
import sys
import klayout.db as db
ly = db.Layout(); ly.read(sys.argv[1]); top = ly.cell("E03"); U = 1000; bad = 0
for n, l, lim in (("Metal1", 34, .3), ("Metal2", 36, .3), ("Metal3", 42, .3), ("Metal4", 46, .3), ("Metal5", 81, .6)):
    m = db.Region(top.begin_shapes_rec(ly.layer(l, 0))).merged(); core = m.sized(-5 * U).sized(5 * U).merged() & m; wide = m.interacting(core); other = m - wide
    for what, e in (("to another piece", wide.separation_check(other, int(lim * U), False, db.Region.Euclidian)), ("between wide pieces", wide.isolated_check(int(lim * U), False, db.Region.Euclidian))):
        for q in e.each(): bad += 1; print(f"{n} {what}: space {q.distance() / U:.3f} um, limit {lim}, at {q.bbox().to_dtype(0.001)}")
    print(f"{n}: {wide.count()} pieces hold a 10 um square")
print("spaces below the limit:", bad)
