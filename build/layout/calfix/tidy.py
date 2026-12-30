"""Clean-up of the file without touching a mask (2026-12-30).   python3 tidy.py IN.gds OUT.gds"""
import sys
import klayout.db as db


def tidy(ly, log=print):
    """shapes without area, empty labels, boxes off the 5 nm grid, repeated points in paths, polygons over 200 points, shapes drawn twice,
    empty cells"""
    up, down = (lambda v: -(-v // 5) * 5), (lambda v: v // 5 * 5)
    n = {}
    for c in ly.each_cell():
        for li in ly.layer_indexes():
            sh = c.shapes(li)
            for s in list(sh.each()):
                new = what = None
                if s.is_text():
                    if not s.text.string.strip():
                        new, what = [], "empty label removed"
                elif s.area() == 0:
                    new, what = [], "shape without area removed"
                elif s.is_box() and any(v % 5 for v in (s.box.left, s.box.bottom, s.box.right, s.box.top)):
                    b = s.box
                    new, what = [db.Box(up(b.left), up(b.bottom), down(b.right), down(b.top))], "box moved onto the 5 nm grid"
                elif s.is_path():
                    p = list(s.path.each_point())
                    q = [p[0]] + [b for a, b in zip(p, p[1:]) if a != b]
                    if len(q) < len(p):
                        new, what = [db.Path(q, s.path.width, s.path.bgn_ext, s.path.end_ext, s.path.is_round())], "repeated path point removed"
                elif s.is_polygon() and s.polygon.num_points() > 199:
                    new, what = cut(s.polygon), "polygon over 200 points cut"
                if what:
                    n[(what, c.name, ly.get_info(li).to_s())] = n.get((what, c.name, ly.get_info(li).to_s()), 0) + 1
                    sh.erase(s)
                    for q in new:
                        sh.insert(q)
            seen = set()
            for s in list(sh.each()):
                k = ("label", str(s.text)) if s.is_text() else str(s.polygon)
                if k in seen:
                    n[("second copy removed", c.name, ly.get_info(li).to_s())] = n.get(("second copy removed", c.name, ly.get_info(li).to_s()), 0) + 1
                    sh.erase(s)
                seen.add(k)
    for c in [c for c in ly.each_cell() if c.is_empty()]:
        n[("empty cell removed", c.name, "")] = 1
        ly.delete_cell(c.cell_index())
    for k, v in sorted(n.items()):
        log("tidy:", v, "x", *k)
    return n


def cut(p):
    """two halves at a horizontal line on the grid that stays as far as possible from every corner, until each part has at most 199 points"""
    if p.num_points() <= 199:
        return [p]
    b, ys = p.bbox(), sorted({q.y for q in p.each_point_hull()})
    lo, hi = b.bottom + b.height() // 3, b.top - b.height() // 3
    gaps = [(y1 - y0, y0 + (y1 - y0) // 10 * 5) for y0, y1 in zip(ys, ys[1:]) if y0 >= lo and y1 <= hi]
    y = max(gaps)[1]
    r = db.Region(p)
    parts = [q for half in (db.Box(b.left, b.bottom, b.right, y), db.Box(b.left, y, b.right, b.top)) for q in (r & db.Region(half)).each()]
    return [t for q in parts for t in cut(q)]


if __name__ == "__main__":
    ly = db.Layout()
    ly.read(sys.argv[1])
    tidy(ly)
    assert len(ly.top_cells()) == 1
    ly.write(sys.argv[2])
