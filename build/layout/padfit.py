#!/usr/bin/env python3
"""Does E03 connect to the padframe by abutment?  Puts the PDK's pad cells above the block where the padframe puts them
(padpins.py; PADFRAME=v9 or ev2): north pads rotated by 180 degrees, cell origin x = 455 + 100 (n - 1), y = 2935, the project's
cells, its neighbours, fill5 in the gaps and brk5 around the project, and checks
  1. the block: one PR boundary box (0/0) of the block's size at (0, 0), nothing outside it, one label per pin, the names
     the padframe generates
  2. every pin shape of the padframe: the block's Metal2 covers the whole terminal over the last 1 um (hand-strapped pins: the
     corner pin itself)
  3. connectivity (Metal1..5 + vias of block + pads): each pad terminal is joined to the block's net with that pin's label
     and to no other pin's net.  A pin with a hand strap (v_ctrl -> N06 in the v9 frame) must be open without the strap and
     joined, alone, with it.  The trial strap (chip coordinates, Metal2) is printed.
Writes lm5/padfit.gds (top cell PADFIT, with the trial strap) for DRC.        python3 padfit.py E03.gds
PADFIT_TEST=shift (every pad one position to the right) and =short (a vdd - vss bridge) must be reported as PROBLEMS.
"""
import os
import sys
import klayout.db as db
import padpins

HERE = os.path.dirname(os.path.abspath(__file__))
IOG = "/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_io/gds/gf180mcu_fd_io.gds"
LD = {"Metal1": (34, 0), "Via1": (35, 0), "Metal2": (36, 0), "Via2": (38, 0), "Metal3": (42, 0), "Via3": (40, 0),
      "Metal4": (46, 0), "Via4": (41, 0), "Metal5": (81, 0)}
src = sys.argv[1]
TEST = os.environ.get("PADFIT_TEST", "")
T = padpins.table()
B = T["block"]
W, H = round(B["w"] * 1000), round(B["h"] * 1000)
U = 1000
bad = []

ly = db.Layout()
ly.read(src)
e03 = ly.cell("E03")
assert e03 is not None and [c.name for c in ly.top_cells()] == ["E03"], [c.name for c in ly.top_cells()]
print(f"padframe {T['frame']}: block {B['name']} at ({B['x']:g}, {B['y']:g})")
# ---- 1. frame, outline, labels
pr = [s.box if s.is_box() else s.polygon.bbox() for s in e03.shapes(ly.layer(0, 0)).each()]
print("PR boundary:", [str(b) for b in pr], "cell box:", e03.dbbox())
if [(b.left, b.bottom, b.right, b.top) for b in pr] != [(0, 0, W, H)]:
    bad.append("PR boundary")
if not e03.bbox().inside(db.Box(0, 0, W, H)):
    bad.append("shapes outside the block")
texts = {}
for li in ly.layer_indexes():
    for s in e03.shapes(li).each():
        if s.is_text():
            i = ly.get_info(li)
            texts.setdefault(s.text.string, []).append((i.layer, s.text.x / U, s.text.y / U))
want, have = set(T["pins"]), set(texts)
print(f"pin labels: {len(have)}; missing {sorted(want - have) or 'none'}; not expected {sorted(have - want) or 'none'}; "
      f"more than once {[k for k, v in texts.items() if len(v) > 1] or 'none'}")
if want != have or any(len(v) > 1 for v in texts.values()):
    bad.append("labels")
# ---- 2. metal on the terminals
m2 = db.Region(e03.begin_shapes_rec(ly.layer(36, 0))).merged()
miss, nrect = {}, 0
for n, p in T["pins"].items():
    h = p.get("height", 1.0)
    for lay, a, b in p["rects"]:
        assert lay == "Metal2", (n, lay)
        nrect += 1
        r = db.Region(db.Box(round(a * U), H - round(h * U), round(b * U), H)) - m2
        if not r.is_empty():
            miss.setdefault(n, []).append(round(r.area() / 1e6, 3))
print(f"pin shapes covered by the block's Metal2: {nrect} rectangles on {len(T['pins'])} pins, not fully covered: {miss or 'none'}")
if miss:
    bad.append("terminal coverage")

# ---- trial assembly
io = db.Layout()
io.read(IOG)
chip = ly.create_cell("PADFIT")
chip.insert(db.CellInstArray(e03.cell_index(), db.Trans(round(B["x"] * U), round(B["y"] * U))))
cells = {}


def iocell(name):
    if name not in cells:
        c = ly.create_cell("gf180mcu_fd_io__" + name)
        c.copy_tree(io.cell("gf180mcu_fd_io__" + name))
        cells[name] = c
    return cells[name]


own = {n: c for n, _, c in padpins.FRAMES[T["frame"]]["pads"]}
first, last = min(own), max(own)
PADS = {first - 1: "asig_5p0", last + 1: {"v9": "dvdd", "ev2": "asig_5p0"}[T["frame"]]}      # v9: N06 = v_ctrl, N14 = E02's VDD
PADS.update(own)
if TEST == "shift":
    PADS = {n + 1: c for n, c in PADS.items()}
for n, c in PADS.items():
    chip.insert(db.CellInstArray(iocell(c).cell_index(), db.Trans(2, False, round((455.0 + 100.0 * (n - 1)) * U), 2935000)))
for n in range(first - 1, last + 1):                     # the 25 um gaps: 5 x fill5, or brk5 at the project's two ends
    for k in range(5):
        chip.insert(db.CellInstArray(iocell("brk5" if n in (first - 1, last) else "fill5").cell_index(),
                                     db.Trans(2, False, round((455.0 + 100.0 * (n - 1) + 5.0 * (k + 1)) * U), 2935000)))
if TEST == "short":                                      # Metal3 from the vss plate to the vdd plate
    a, b = T["pins"]["vss"]["rects"][0][1], T["pins"]["vdd"]["rects"][-1][2]
    chip.shapes(ly.layer(42, 0)).insert(db.Box(round((B["x"] + a) * U), round((B["y"] + B["h"] - 6.0) * U),
                                               round((B["x"] + b) * U), round((B["y"] + B["h"] - 5.0) * U)))
ytop = B["y"] + B["h"]
hand = {n: p for n, p in T["pins"].items() if p.get("hand")}


def straps():
    """Metal2 strap of each hand-strapped pin: over the end of the pad's nearest finger (1 um into the pad cell), then 2 um wide
    along the block's top edge into the corner pin"""
    out = []
    for n, p in hand.items():
        a, b = p["pad_rects"][-1][1], p["pad_rects"][-1][2]          # the finger closest to the block
        out.append((n, (B["x"] + a, ytop - 2.5, B["x"] + b, ytop + 1.0)))
        out.append((n, (B["x"] + a, ytop - 2.5, B["x"] + p["rects"][0][2], ytop - 0.5)))
    return out


def trace(with_strap, out):
    sh = []
    if with_strap:
        for _, (x1, y1, x2, y2) in straps():
            sh.append(chip.shapes(ly.layer(36, 0)).insert(db.Box(round(x1 * U), round(y1 * U), round(x2 * U), round(y2 * U))))
    ly.write(out)
    f = db.Layout()
    f.read(out)
    l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(f, f.cell("PADFIT"), []))
    l2n.threads = 2
    R = {k: l2n.make_layer(f.layer(*v), k) for k, v in LD.items()}
    # MIM capacitors: a Via4 over FuseTop lands on the top plate, not on the Metal4 bottom plate (the 100 pF capacitor sits
    # between vdd and vss)
    fuse = l2n.make_layer(f.layer(75, 0), "FuseTop")
    R["Via4"] = R["Via4"] - fuse
    l2n.register(R["Via4"], "Via4_no_MIM")
    for k in R:
        l2n.connect(R[k])
    o = list(LD)
    for a, b in zip(o, o[1:]):
        l2n.connect(R[a], R[b])
    l2n.extract_netlist()

    def net(layer, x, y):
        n = l2n.probe_net(R[layer], db.Point(round((x + B["x"]) * U), round((y + B["y"]) * U)))
        return None if n is None else (n.circuit().name, n.cluster_id)

    lab = {n: net({36: "Metal2", 42: "Metal3", 46: "Metal4", 81: "Metal5"}.get(v[0][0], "Metal2"), v[0][1], v[0][2]) for n, v in texts.items()}
    wrong, joined = [], 0
    for n, p in T["pins"].items():
        rects = p["pad_rects"] if p.get("hand") else p["rects"]
        nets = {net(lay, (a + b) / 2, B["h"] + 0.5) for lay, a, b in rects}          # 0.5 um inside the pad cell
        is_joined = nets == {lab.get(n)} and None not in nets
        expect = with_strap or not p.get("hand")
        joined += is_joined
        # (a hand-strapped pad: its eight fingers are one net inside the pad cell)
        if is_joined != expect:
            wrong.append((n, "joined" if is_joined else "not joined", "expected joined" if expect else "expected open"))
    ids = {}
    for n, q in lab.items():
        ids.setdefault(q, []).append(n)
    short = [v for k, v in ids.items() if len(v) > 1]
    for s in sh:
        chip.shapes(ly.layer(36, 0)).erase(s)
    return joined, wrong, short


runs = [(False, "without a hand strap")] + ([(True, "with the hand strap")] if hand else [])
for strap, what in runs:
    f = os.path.join(HERE, "lm5", "padfit" + ("_" + TEST if TEST else "") + ("" if strap or not hand else "_open") + ".gds")
    joined, wrong, short = trace(strap, f)
    print(f"{what}: {joined} of {len(T['pins'])} pins joined to their pads (expected {len(T['pins']) - (0 if strap else len(hand))}); "
          f"wrong: {wrong[:5] or 'none'}; pins shorted together: {short or 'none'}")
    if wrong or short:
        bad.append("connectivity " + what)
for n, b in straps():
    print(f"trial strap {n} (Metal2, chip um): " + ", ".join(f"{v:.2f}" for v in b))
print("PADFIT:", "ALL OK" if not bad else f"PROBLEMS: {bad}")
sys.exit(1 if bad else 0)
