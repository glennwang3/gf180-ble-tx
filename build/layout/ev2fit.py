#!/usr/bin/env python3
"""Does E03 connect to the 2026 padframe by abutment?  Puts the PDK's pad cells above the block where the padframe puts
them (chip coordinates: EV2 at (965, 1980); north pads rotated by 180 degrees, cell origin x = 455 + 100 (n - 1), y = 2935;
N07 .. N14 with the cells of info.yaml, N06 / N15 analog placeholders; fill5 in the gaps, brk5 around the project) and checks
  1. the block: PR boundary 1005 x 605 um at (0, 0), nothing outside it, one label per pin, the padframe's names
  2. every pin shape of the padframe (ev2pads.py): Metal2 of the block covers the whole terminal over the last 1 um
  3. connectivity (Metal1..5 + vias of block + pads): each pad terminal is joined to the block's net with that pin's label,
     and to no other pin's net
Writes lm5/ev2fit.gds (top cell EV2FIT) for DRC.        python3 ev2fit.py E03.gds
"""
import json
import os
import sys
import klayout.db as db
import ev2pads

HERE = os.path.dirname(os.path.abspath(__file__))
IOG = "/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_io/gds/gf180mcu_fd_io.gds"
LD = {"Metal1": (34, 0), "Via1": (35, 0), "Metal2": (36, 0), "Via2": (38, 0), "Metal3": (42, 0), "Via3": (40, 0),
      "Metal4": (46, 0), "Via4": (41, 0), "Metal5": (81, 0)}
src = sys.argv[1]
T = ev2pads.table()
B = T["block"]
W, H = round(B["w"] * 1000), round(B["h"] * 1000)
bad = []

ly = db.Layout()
ly.read(src)
e03 = ly.cell("E03")
assert e03 is not None and [c.name for c in ly.top_cells()] == ["E03"], [c.name for c in ly.top_cells()]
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
            texts.setdefault(s.text.string, []).append((str(ly.get_info(li)), s.text.x / 1000, s.text.y / 1000))
want = set(T["pins"])
have = set(texts)
print(f"pin labels: {len(have)}; missing {sorted(want - have) or 'none'}; not expected by the padframe {sorted(have - want) or 'none'}; "
      f"more than once {[k for k, v in texts.items() if len(v) > 1] or 'none'}")
if want != have or any(len(v) > 1 for v in texts.values()):
    bad.append("labels")
# ---- 2. metal on the terminals
m2 = db.Region(e03.begin_shapes_rec(ly.layer(36, 0))).merged()
edge = db.Region(db.Box(0, H - 1, W, H))
cov = {}
for n, p in T["pins"].items():
    for lay, a, b in p["rects"]:
        assert lay == "Metal2", (n, lay)
        r = db.Region(db.Box(round(a * 1000), H - 1000, round(b * 1000), H))
        miss = (r - m2)
        cov.setdefault(n, []).append(miss.area())
miss = {n: v for n, v in cov.items() if any(v)}
print(f"padframe pin shapes covered by the block's Metal2 (last 1 um): {sum(len(v) for v in cov.values())} rectangles on {len(cov)} pins, "
      f"not fully covered: {miss or 'none'}")
if miss:
    bad.append("terminal coverage")
other = {k: (db.Region(e03.begin_shapes_rec(ly.layer(*LD[k]))).merged() & db.Region(db.Box(0, H - 950, W, H))).area()
         for k in ("Metal1", "Metal3", "Metal4", "Metal5")}
print("other metal within 0.95 um of the top edge (um2):", {k: round(v / 1e6, 2) for k, v in other.items()})
# ---- trial assembly
io = db.Layout()
io.read(IOG)
chip = ly.create_cell("EV2FIT")
chip.insert(db.CellInstArray(e03.cell_index(), db.Trans(round(B["x"] * 1000), round(B["y"] * 1000))))
cells = {}


def iocell(name):
    if name not in cells:
        c = ly.create_cell("gf180mcu_fd_io__" + name)
        c.copy_tree(io.cell("gf180mcu_fd_io__" + name))
        cells[name] = c
    return cells[name]


# tests of this check itself: EV2FIT_TEST=shift (every pad one position to the right) and =short (a Metal3 bridge from vdd to
# vss) must both be reported as PROBLEMS
TEST = os.environ.get("EV2FIT_TEST", "")
PADS = {6: "asig_5p0", 15: "asig_5p0"}
PADS.update({B["first_pad"] + k: c for k, (_, c) in enumerate(ev2pads.PINS)})
if TEST == "shift":
    PADS = {n + 1: c for n, c in PADS.items()}
if TEST == "short":                                      # joins the vdd and vss plates above the signal tracks
    xv = [T["pins"][n]["rects"] for n in ("vss", "vdd")]
    chip.shapes(ly.layer(42, 0)).insert(db.Box(round((B["x"] + xv[0][0][1]) * 1000), round((B["y"] + B["h"] - 6.0) * 1000),
                                               round((B["x"] + xv[1][-1][2]) * 1000), round((B["y"] + B["h"] - 5.0) * 1000)))
for n, c in PADS.items():
    x = 455.0 + 100.0 * (n - 1)
    chip.insert(db.CellInstArray(iocell(c).cell_index(), db.Trans(2, False, round(x * 1000), 2935000)))
for n in range(6, 15):                                   # the 25 um gaps: 5 x fill5, brk5 at the project's two ends
    for k in range(5):
        x = 455.0 + 100.0 * (n - 1) + 5.0 * (k + 1)
        chip.insert(db.CellInstArray(iocell("brk5" if n in (6, 14) else "fill5").cell_index(), db.Trans(2, False, round(x * 1000), 2935000)))
out = os.path.join(HERE, "lm5", "ev2fit" + ("_" + TEST if TEST else "") + ".gds")
ly.write(out)
# ---- 3. connectivity of block + pads
f = db.Layout()
f.read(out)
top = f.cell("EV2FIT")
l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(f, top, []))
l2n.threads = 2
R = {k: l2n.make_layer(f.layer(*v), k) for k, v in LD.items()}
# MIM capacitors: a Via4 over FuseTop lands on the capacitor's top plate, not on the Metal4 bottom plate; without this the
# trace would join both plates (the 100 pF capacitor sits between vdd and vss)
fuse = l2n.make_layer(f.layer(75, 0), "FuseTop")
via4 = R["Via4"]
R["Via4"] = via4 - fuse
l2n.register(R["Via4"], "Via4_no_MIM")
for k in R:
    l2n.connect(R[k])
o = list(LD)
for a, b in zip(o, o[1:]):
    l2n.connect(R[a], R[b])
l2n.extract_netlist()
LAYNAME = {"36/10": "Metal2", "36/0": "Metal2", "81/10": "Metal5", "46/10": "Metal4", "42/10": "Metal3", "34/10": "Metal1"}


def net(layer, x, y):
    n = l2n.probe_net(R[layer], db.Point(round((x + B["x"]) * 1000), round((y + B["y"]) * 1000)))
    return None if n is None else (n.circuit().name, n.cluster_id)


lab = {}
for n, v in texts.items():
    l, x, y = v[0]
    key = l.split(" ")[0] if "/" in l else l
    key = key[key.index("(") + 1:key.index(")")] if "(" in l else key
    lab[n] = net(LAYNAME.get(key, "Metal2"), x, y)
wrong, padnet = [], {}
for n, p in T["pins"].items():
    for lay, a, b in p["rects"]:
        q = net(lay, (a + b) / 2, B["h"] + 0.5)            # 0.5 um inside the PAD CELL
        padnet.setdefault(n, set()).add(q)
        if q is None or q != lab.get(n):
            wrong.append((n, a, b, q, lab.get(n)))
ids = {}
for n, q in lab.items():
    ids.setdefault(q, []).append(n)
short = [v for k, v in ids.items() if len(v) > 1]
print(f"pad cells joined to the labelled net of the block: {sum(len(v) == 1 and None not in v and v == {lab[n]} for n, v in padnet.items())} of {len(padnet)} pins; "
      f"wrong or open: {wrong[:6] or 'none'}; pins shorted together: {short or 'none'}")
if wrong or short:
    bad.append("connectivity")
print("EV2FIT:", "ALL OK" if not bad else f"PROBLEMS: {bad}")
sys.exit(1 if bad else 0)
