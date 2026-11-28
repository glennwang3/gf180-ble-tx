"""Pin-escape A* for the top-level router (2026-11-28): the A01 integration router's Router.access
(/foss/designs/pll_integration_repo/build/assemble_layout.py, 6LM, escapes to MetalTop) re-parametrised for the stack in
use.  5LM (lm.LM5): metals M1..M5, escapes end on Metal5 (z = 4); MIM-B bottom plates are Metal4 (z = 3): they block M4
(+1.25 um, MIMTM.1) and no via4 may land within 1.2 um of a FuseTop (MIMTM.5 needs 0.4 um)."""
from collections import defaultdict
import heapq
import klayout.db as db
import lm

if lm.LM5:
    METALS = (34, 36, 42, 46, 81)
    VIAS = (35, 38, 40, 41)
    SPACING = (300, 300, 300, 300, 650)
    WIDTH = (450, 450, 450, 450, 800)
    ZB = 3                                  # MIM bottom-plate metal index (M4)
else:
    METALS = (34, 36, 42, 46, 81, 53)
    VIAS = (35, 38, 40, 41, 82)
    SPACING = (300, 300, 300, 300, 350, 650)
    WIDTH = (450, 450, 450, 450, 520, 800)
    ZB = 4
TOPZ = len(METALS) - 1
CUT = 260
VIA_SPACING = 280
VIA_TO_FUSE = 1200


def rect(a, b, w):
    h = w // 2
    return db.Box(min(a[0], b[0]) - h, min(a[1], b[1]) - h, max(a[0], b[0]) + h, max(a[1], b[1]) + h)


class Router:
    """Escape each pin to the top metal (TOPZ)."""

    def __init__(self, layout, top, terminals):
        self.layout = layout
        self.top = top
        self.width = WIDTH
        self.native = [db.Region(top.begin_shapes_rec(layout.layer(m, 0))).merged() for m in METALS]
        self.cuts = [db.Region(top.begin_shapes_rec(layout.layer(v, 0))) for v in VIAS]
        self.owned = [defaultdict(db.Region) for _ in METALS]
        self.added = [defaultdict(db.Region) for _ in METALS]
        fuse = db.Region(top.begin_shapes_rec(layout.layer(75, 0)))
        self.fuse_near = fuse.sized(VIA_TO_FUSE)
        self.mim_bottom = self.native[ZB].interacting(fuse)
        for t in terminals:
            for p in t["pins"]:
                z = p["level"]
                point = tuple(p["xy"])
                owned = self.native[z].interacting(db.Region(rect(point, point, 2)))
                if owned.is_empty():
                    raise ValueError(f"No pin metal at {t['block']}.{t['pin']} {p}")
                self.owned[z][t["net"]] += owned

    def foreign(self, z, net, window):
        mine = self.owned[z][net] + self.added[z][net]
        native = (self.native[z] & window) - mine
        for name, reg in self.added[z].items():
            if name != net:
                native += reg & window
        return native.merged()

    def trace(self, z, net, a, b, width=None):
        box = rect(a, b, width or self.width[z])
        self.top.shapes(self.layout.layer(METALS[z], 0)).insert(box)
        self.added[z][net].insert(box)

    def via(self, z, xy):
        cut = rect(xy, xy, CUT)
        self.top.shapes(self.layout.layer(VIAS[z], 0)).insert(cut)
        self.cuts[z].insert(cut)

    def access(self, p, net, track=None, endpoint_width=800, radius=4200, goalz=None):
        x0, y0 = p["xy"]
        start = (x0, y0, p["level"])
        step = 200
        lo = (x0 - radius, y0 - radius); hi = (x0 + radius, y0 + radius)
        window = db.Region(db.Box(lo[0] - 1200, lo[1] - 1200, hi[0] + 1200, hi[1] + 1200))
        blockers = [self.foreign(z, net, window).sized(SPACING[z]) for z in range(len(METALS))]
        blockers[ZB] += (self.mim_bottom & window).sized(1250)
        cut_blockers = [(cuts & window).sized(VIA_SPACING) for cuts in self.cuts]

        def clear(reg, box):
            return (reg & db.Region(box)).is_empty()

        if not clear(blockers[start[2]], rect(start, start, self.width[start[2]])):
            return None
        costs = {start: 0}
        previous = {}
        queue = [(0, 0, start)]
        while queue:
            _, g, node = heapq.heappop(queue)
            if costs[node] != g:
                continue
            x, y, z = node
            if z == (TOPZ if goalz is None else goalz):
                path = [node]
                while path[-1] in previous:
                    path.append(previous[path[-1]])
                return list(reversed(path))
            moves = [(x + dx, y + dy, z) for dx, dy in ((step, 0), (-step, 0), (0, step), (0, -step))]
            if z < (TOPZ if goalz is None else goalz):
                moves.append((x, y, z + 1))
            for dest in moves:
                ex, ey, ez = dest
                if abs(ex - x0) > radius or abs(ey - y0) > radius:
                    continue
                ascent = ez > z
                if not clear(blockers[ez], rect(node, dest, self.width[ez])):
                    continue
                if ascent and not clear(cut_blockers[z], rect(node, node, CUT)):
                    continue
                if ascent and z >= ZB:
                    # the via above the MIM bottom-plate metal must stay off the fuse (MIMTM.5)
                    if not clear(self.fuse_near, rect(node, node, CUT)):
                        continue
                cost = g + (3 if ascent else 1)
                if cost >= costs.get(dest, 1e9):
                    continue
                costs[dest] = cost
                previous[dest] = node
                heapq.heappush(queue, (cost + 3 * ((TOPZ if goalz is None else goalz) - ez), cost, dest))
        return None
