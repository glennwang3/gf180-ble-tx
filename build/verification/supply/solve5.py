#!/usr/bin/env python3
"""Average (DC) current in every via and on Metal1..5 of VDD, VSS and ANT of the full PLL_C5, solved on the layout's own
shapes (flat connectivity, layout/pwrmetal.py; magic-tech resistances: Metal1..4 90, Metal5 40 mohm/sq, vias 4.5 ohm).
Non-uniform grid: 0.07 um in the PA, 0.10 um along the PA driver chain, 0.25 um elsewhere (Metal1 / Metal2 only there
and in the corridor up to the pins).  Loads (assumed worst case, mA; 14 in total from vdd, as in viascan.py):
  PA 12 (drain contacts -> ANT, source contacts -> VSS), chain 7.2 at its transistor contacts (split over the stages by
  switched width), every other block at its landing.  The currents leave at the pins (frame edge; ANT: the eight
  asig_5p0 Metal2 fingers).  Limits: PDK tech LEF, DC average.
    python3 solve5.py NET [GDS] [PNG]        NET = ANT | VSS | VDD        env IPA = PA current (default 12), KLOAD = scale of all
    other loads (default 1; TT: IPA=5.8 KLOAD=0.7)"""
import os
import json
import sys
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla
from scipy import ndimage
import klayout.db as db
sys.path.insert(0, "/foss/designs/pll_compact/layout")
import pwrmetal  # noqa: E402

NET = sys.argv[1]
L5 = "/foss/designs/pll_compact/layout/lm5"
GDS = sys.argv[2] if len(sys.argv) > 2 else f"{L5}/PLL_C5.gds"
PNG = sys.argv[3] if len(sys.argv) > 3 else None
IPA = float(os.environ.get("IPA", "12"))
KLOAD = float(os.environ.get("KLOAD", "1"))
LOAD = {"reg": 2.9, "prescaler": 0.9, "tx": 0.8, "vco": 0.75, "vtn": 0.45, "divider": 0.45, "glue_a": 0.15,
        "glue_b": 0.15, "bias": 0.1, "pump": 0.1, "tspfd": 0.1}
if NET == "VSS":                                 # the regulator's output current comes back at the VCO's ground
    LOAD.update(reg=0.3, vco=3.35)
LOAD = {k: v * KLOAD for k, v in LOAD.items()}
TERMS = json.load(open("/foss/designs/pll_compact/sim/bars/terms.json"))[NET] if NET in ("VDD", "VSS") else {}
DETAIL = ("vco",)                                # blocks loaded at their device terminals (simulated split, terms.py)
ICHAIN = 7.2 * KLOAD
# chain stage -> share of the chain current (0.6 x own width + next stage's width)
SHARE = {"S1": 6.6, "S2": 10.4, "S3": 16.5, "S4": 28.2, "S5": 48.6, "S6": 81.6, "S7": 86.0}
j = json.load(open(os.environ.get("PINS", f"{L5}/pins_c5.json")))          # PINS: pin table of another layout
# vdd / vss / ANT leave at the Metal2 terminals of their pads (layout/padpins.py).  PADTAB=0: layouts before the pins sat
# on the terminals (the old v9 frame, main 28af651)
import padpins  # noqa: E402
EVJ = (None if os.environ.get("PADTAB") == "0" else
       padpins.table({705: "v9", 1005: "ev2"}[round(j["frame"][2] - j["frame"][0])]))
e = {n: (l, x, y) for n, l, x, y in j["p8_labels"]}
PIN = {"VDD": "vdd", "VSS": "vss", "ANT": "ANT"}
keep = pwrmetal.power_metal(GDS, "PLL_C5", {k: e[v] for k, v in PIN.items()})
sh = keep[2][NET]
ly, flat = keep[0], keep[0].top_cell()
LAY = [((34, 0), 0.090, 0.67), ((36, 0), 0.090, 0.67), ((42, 0), 0.090, 0.67), ((46, 0), 0.090, 0.67), ((81, 0), 0.040, 1.5)]
VIA = [((35, 0), 0), ((38, 0), 1), ((40, 0), 2), ((41, 0), 3)]
# M1 / M2 only in these windows (everywhere else the blocks' internal rails are left out)
low = db.Region()
for w in [(-46.0, 3.0, -12.0, 232.0), (-60.0, 200.0, -5.0, 232.0), (-26.0, -10.0, 9.0, 21.5)]:
    low.insert(db.Box(*[round(v * 1000) for v in w]))
px = {"VSS": e["vss"][1], "VDD": e["vdd"][1]}.get(NET)
if px is not None:
    if EVJ:                                                  # the plate over all six terminals
        _r = EVJ["pins"][PIN[NET]]["rects"]
        low.insert(db.Box(round((j["frame"][0] + _r[0][1] - 3) * 1000), 218000, round((j["frame"][0] + _r[-1][2] + 3) * 1000), 232000))
    else:
        low.insert(db.Box(round((px - 25) * 1000), 220000, round((px + 25) * 1000), 232000))
low.merge()
reg = []
for k, (ld, _, _) in enumerate(LAY):
    r = sh[ld].merged()
    reg.append((r & low) if k < 2 else r)


def edges(lo, hi, fine):
    """grid lines: 0.25 um, finer inside the (a, b, h) ranges"""
    out = [lo]
    while out[-1] < hi:
        h = 0.25
        for a, b, f in fine:
            if a - 1e-9 <= out[-1] < b:
                h = min(h, f)
            elif out[-1] < a < out[-1] + h:
                h = min(h, max(a - out[-1], 0.02))
        out.append(round(out[-1] + h, 4))
    return np.array(out)


bb = db.Box()
for r in reg:
    bb += r.bbox()
X = edges(bb.left / 1e3 - 0.1, bb.right / 1e3 + 0.1, [(-33.6, -28.2, 0.07), (-43.8, -41.3, 0.10), (-41.3, -35.8, 0.15), (-25.6, 8.6, 0.10)])
Y = edges(bb.bottom / 1e3 - 0.1, bb.top / 1e3 + 0.1, [(58.3, 74.8, 0.07), (-9.7, 58.3, 0.10)])
xc, yc = (X[1:] + X[:-1]) / 2, (Y[1:] + Y[:-1]) / 2
dx, dy = np.diff(X), np.diff(Y)


def span(c, a, b):
    return int(np.searchsorted(c, a / 1e3)), int(np.searchsorted(c, b / 1e3))


idx, n = [], 0
for r in reg:
    m = np.zeros((len(xc), len(yc)), bool)
    for t in r.decompose_trapezoids_to_region().each():
        b = t.bbox()
        i0, i1 = span(xc, b.left, b.right)
        k0, k1 = span(yc, b.bottom, b.top)
        m[i0:i1, k0:k1] = True
    q = -np.ones(m.shape, np.int64)
    q[m] = np.arange(n, n + m.sum())
    n += int(m.sum())
    idx.append(q)
R, C, G = [], [], []
for (ld, rs, _), q in zip(LAY, idx):
    a, b = q[:-1, :], q[1:, :]
    k = (a >= 0) & (b >= 0)
    g = dy[None, :] / (rs * (dx[:-1] + dx[1:])[:, None] / 2)
    R.append(a[k]); C.append(b[k]); G.append(np.broadcast_to(g, a.shape)[k])
    a, b = q[:, :-1], q[:, 1:]
    k = (a >= 0) & (b >= 0)
    g = dx[:, None] / (rs * (dy[:-1] + dy[1:])[None, :] / 2)
    R.append(a[k]); C.append(b[k]); G.append(np.broadcast_to(g, a.shape)[k])
vias, vr, vc, vg, miss = [], [], [], [], {}
for lv, (ld, a) in enumerate(VIA):
    vreg = sh[ld] if lv >= 2 else (sh[ld] & low)
    for p in vreg.each():
        b = p.bbox()
        i0, i1 = span(xc, b.left, b.right)
        k0, k1 = span(yc, b.bottom, b.top)
        if i1 <= i0:
            i0 = min(max(int(np.searchsorted(X, b.center().x / 1e3) - 1), 0), len(xc) - 1)
            i1 = i0 + 1
        if k1 <= k0:
            k0 = min(max(int(np.searchsorted(Y, b.center().y / 1e3) - 1), 0), len(yc) - 1)
            k1 = k0 + 1
        na, nb = idx[a][i0:i1, k0:k1].ravel(), idx[a + 1][i0:i1, k0:k1].ravel()
        ok = (na >= 0) & (nb >= 0)
        if not ok.any():
            miss[lv + 1] = miss.get(lv + 1, 0) + 1
            continue
        na, nb = na[ok], nb[ok]
        vias.append((lv + 1, b.center().x / 1e3, b.center().y / 1e3, len(vr), len(vr) + len(na)))
        vr.extend(na); vc.extend(nb); vg.extend([1 / 4.5 / len(na)] * len(na))
vr, vc, vg = np.array(vr), np.array(vc), np.array(vg)
r, c, g = np.concatenate(R + [vr]), np.concatenate(C + [vc]), np.concatenate(G + [vg])
W = sp.coo_matrix((np.r_[g, g], (np.r_[r, c], np.r_[c, r])), shape=(n, n)).tocsr()
_, lab = sp.csgraph.connected_components(W, directed=False)

# ---- pins (0 V)
ytop = max(y for _, _, y in e.values()) + 0.3                              # frame top edge
kt = int(np.searchsorted(yc, ytop)) - 1
if NET == "ANT":
    fing = [(s * a, s * b) for s in (1, -1) for a, b in ((2.58, 5.12), (8.26, 10.80), (13.94, 16.48), (19.62, 22.16))]
    sel = np.zeros(len(xc), bool)
    ax = j["frame"][0] + EVJ["pins"]["ANT"]["center"] if EVJ else e["ANT"][1]
    for a, b in fing:
        sel |= (xc > ax + min(a, b)) & (xc < ax + max(a, b))
    on = idx[1][:, kt] >= 0
    print(f"ANT: {dx[sel & on].sum():.1f} of the pad fingers' 20.3 um land on the ANT Metal2; Metal2 is {dx[on].sum():.1f} um wide at the edge")
    pin = idx[1][sel & on, kt] if (sel & on).any() else idx[1][on, kt]
else:
    if EVJ:
        sel = np.zeros(len(xc), bool)
        for _, a, b in EVJ["pins"][PIN[NET]]["rects"]:
            sel |= (xc > j["frame"][0] + a) & (xc < j["frame"][0] + b)
        pin = idx[1][sel, kt][idx[1][sel, kt] >= 0]
        print(f"{NET}: {dx[sel & (idx[1][:, kt] >= 0)].sum():.1f} of the pad terminals' "
              f"{sum(b - a for _, a, b in EVJ['pins'][PIN[NET]]['rects']):.1f} um land on the block's Metal2")
    else:
        sel = np.abs(xc - px) < 11
        pin = np.concatenate([q[sel, kt][q[sel, kt] >= 0] for q in idx[1:]])
main = lab == np.bincount(lab[pin]).argmax()
pin = pin[main[pin]]


def cell(x, y, layers, rad=3.0):
    best = None
    i0, i1 = np.searchsorted(xc, (x - rad, x + rad))
    k0, k1 = np.searchsorted(yc, (y - rad, y + rad))
    for l in layers:
        s = idx[l][i0:i1, k0:k1]
        o = np.argwhere(s >= 0)
        if len(o):
            o = o[main[s[o[:, 0], o[:, 1]]]]
        if len(o):
            d = np.hypot(xc[i0 + o[:, 0]] - x, yc[k0 + o[:, 1]] - y)
            m = int(np.argmin(d))
            if best is None or d[m] < best[0] - 0.5:
                best = (float(d[m]), int(s[tuple(o[m])]))
    return best


# ---- loads
rhs = np.zeros(n)
con = db.Region(flat.begin_shapes_rec(ly.layer(33, 0))).merged()
conn = con & sh[(34, 0)]                                                   # contacts under this net's Metal1


def inject(boxes, total, what, weight=None):
    if not boxes:
        print(f"  {what}: NO CONTACTS")
        return
    w = np.array([1.0] * len(boxes) if weight is None else weight)
    w = w / w.sum() * total
    for b, i in zip(boxes, w):
        i0, i1 = span(xc, b.left, b.right)
        k0, k1 = span(yc, b.bottom, b.top)
        q = idx[0][i0:i1, k0:k1].ravel()
        q = q[q >= 0]
        q = q[main[q]]
        assert len(q), (what, str(b))
        rhs[q] += i / len(q)
    print(f"  {what}: {total:.2f} mA into {len(boxes)} contacts")


ext = {}
inpa = [p.bbox() for p in (conn & db.Region(db.Box(-32800, 58400, -29600, 73400))).merged().each()]
if NET == "ANT":
    inject(inpa, IPA, "PA drains")
elif NET == "VSS":
    yy = [round(b.center().y / 1e3, 1) for b in inpa]
    inject(inpa, IPA, f"PA sources ({len(set(yy))} strips)", [0.5 if y in (min(yy), max(yy)) else 1.0 for y in yy])
if NET in ("VSS", "VDD"):
    xb = (-33200, -29600) if NET == "VSS" else (-41200, -35600)            # source strips (not the taps on the rail)
    # the chain's transistors, one diffusion per stage, from S1 (low y) to S7
    W2 = db.Box(xb[0], 4000, xb[1], 58300)
    comp = sorted((p.bbox().bottom, p.bbox().top) for p in
                  (db.Region(flat.begin_shapes_rec_touching(ly.layer(22, 0), W2)).merged() & db.Region(W2)).each())
    comp = [t for t in comp if t[1] - t[0] > 700]
    print("  chain diffusions (y):", [(a / 1e3, b / 1e3) for a, b in comp])
    assert len(comp) == 7
    tot = sum(SHARE.values())
    for s, (ya, yb) in zip(SHARE, comp):
        cs = [p.bbox() for p in (conn & db.Region(db.Box(xb[0], ya, xb[1], yb))).merged().each()]
        inject(cs, ICHAIN * SHARE[s] / tot, f"chain {s}")
    for blk, i in LOAD.items():
        if blk in DETAIL:
            T = TERMS[blk]
            tot, lost = sum(t[2] for t in T), 0.0
            for x, y, im in T:
                q = cell(x, y, (0,), 1.0)
                if q is None:
                    lost += im
                    continue
                rhs[q[1]] += i * im / tot
                ext.setdefault(blk, [])
            print(f"  {blk}: {i:.2f} mA at {len(T)} device terminals (simulated split); no Metal1 found for {lost / tot * 100:.0f} %")
            continue
        L = [(x, y) for nn, b, x, y in j["land"] if nn == NET and b == blk]
        for x, y in L:
            q = cell(0.0, 32.9, (3,)) if (blk == "prescaler" and NET == "VDD") else \
                (cell(x, y, (3,)) if blk == "vco" else cell(x, y, (4, 3, 2)))
            if q is None:
                print(f"  {blk}: no metal near its landing ({x}, {y})")
                continue
            rhs[q[1]] += i / len(L)
            ext.setdefault(blk, []).append(q[1])
isp = np.zeros(n, bool)
isp[pin] = True
nodes = np.nonzero(main & ~isp)[0]
deg = np.asarray(W.sum(1)).ravel()
A = (sp.diags(deg) - W).tocsr()[nodes][:, nodes].tocsc()
v = np.zeros(n)
v[nodes] = sla.splu(A, permc_spec="MMD_AT_PLUS_A", options={"SymmetricMode": True}).solve(rhs[nodes])      # mV
print(f"{NET}: {rhs.sum():.1f} mA in total, {len(nodes)} nodes, vias outside the grid {miss}")
w = rhs > 0
print("  IR drop (mV): " + ", ".join(f"{b} {'/'.join('%.0f' % v[q] for q in qs)}" for b, qs in ext.items())
      + f"; highest {v.max():.0f} mV")
if NET in ("ANT", "VSS"):
    pc = np.zeros(n, bool)
    for b in inpa:
        i0, i1 = span(xc, b.left, b.right)
        k0, k1 = span(yc, b.bottom, b.top)
        q = idx[0][i0:i1, k0:k1].ravel()
        pc[q[q >= 0]] = True
    print(f"  PA contacts: average {v[pc].mean():.1f} mV -> {v[pc].mean() / (IPA if NET == 'ANT' else rhs.sum()):.2f} ohm to the pin"
          f" (total current {rhs.sum():.1f} mA)")
ig = (v[vr] - v[vc]) * vg
cur = [(abs(float(ig[a:b].sum())), l, x, y) for l, x, y, a, b in vias]
for l in (1, 2, 3, 4):
    q = sorted((t for t in cur if t[1] == l), reverse=True)
    if not q:
        continue
    over = [t for t in q if t[0] > 0.18]
    print(f"  via{l}: {len(q)}, max {q[0][0]:.3f} mA, over 0.18 mA: {len(over)}" + ("" if not over else "   " +
          " ".join(f"{t[0]:.2f}@({t[2]:.1f},{t[3]:.1f})" for t in over[:12])))
J = []
print("  metal over its limit (90th percentile J, mA/um; box PLL um, area um2):")
NM = ("M1", "M2", "M3", "M4", "M5")
for (ld, rs, lim), q, nm in zip(LAY, idx, NM):
    V = np.where(q >= 0, v[q], np.nan)
    jx, jy = np.zeros(q.shape), np.zeros(q.shape)
    gx = np.nan_to_num((V[1:, :] - V[:-1, :]) / (rs * (dx[:-1] + dx[1:])[:, None] / 2))
    gy = np.nan_to_num((V[:, 1:] - V[:, :-1]) / (rs * (dy[:-1] + dy[1:])[None, :] / 2))
    jx[:-1, :] += gx / 2; jx[1:, :] += gx / 2
    jy[:, :-1] += gy / 2; jy[:, 1:] += gy / 2
    Jm = np.where(q >= 0, np.hypot(jx, jy), 0.0)
    J.append(np.where(q >= 0, Jm, np.nan))
    lb, m = ndimage.label(Jm > lim, structure=np.ones((3, 3)))
    rows = []
    for s, o in zip(ndimage.find_objects(lb), range(1, m + 1)):
        k = lb[s] == o
        ar = (k * dx[s[0]][:, None] * dy[s[1]][None, :]).sum()
        if ar >= 0.15:
            rows.append((float(np.percentile(Jm[s][k], 90)), X[s[0].start], Y[s[1].start], X[s[0].stop], Y[s[1].stop], ar))
    for t in sorted(rows, reverse=True)[:14]:
        print(f"    {nm} (limit {lim}): %.2f  (%.1f,%.1f)-(%.1f,%.1f)  %.1f" % t)
    print(f"    {nm}: {len(rows)} regions over {lim}")
if PNG:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    win = eval(os.environ.get("WIN", "(-60, 0, -5, 232)"))
    i0, i1 = np.searchsorted(xc, (win[0], win[2]))
    k0, k1 = np.searchsorted(yc, (win[1], win[3]))
    fig, ax = plt.subplots(1, 5, figsize=(26, 2 + 5.2 * (win[3] - win[1]) / (win[2] - win[0])))
    for a, Jm, (ld, rs, lim), nm in zip(ax, J, LAY, NM):
        im = a.pcolormesh(X[i0:i1 + 1], Y[k0:k1 + 1], (Jm[i0:i1, k0:k1] / lim).T, vmin=0, vmax=1.5, cmap="turbo", shading="flat")
        a.set_aspect("equal"); a.set_title(f"{NET} {nm}: J / limit"); a.grid(alpha=0.3)
    fig.colorbar(im, ax=ax, shrink=0.3)
    fig.savefig(PNG, dpi=45, bbox_inches="tight")
