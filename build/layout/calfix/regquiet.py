#!/usr/bin/env python3
"""Quieter VCO supply regulator (2027-01-01): five transistors of the error amplifier resized in place and three capacitors added.

The regulator's own device noise was 91 nV/rtHz at 1 MHz and 124 nV/rtHz at 100 kHz on VDD_VCO.  The VCO turns that into a random frequency error of 80 - 150 kHz rms per bit, which breaks
nearly every packet.  Most of it came from the NMOS mirror and the PMOS input pair, the rest from the resistors at REF and FB.
  MMIR, MPULL     (NMOS mirror)   2 x 6 / 1.5 -> 1 x 5 / 5 um      less transconductance, more area
  MPLUS, MMINUS   (input pair)    2 x 6 / 1.5 -> 10 x 8 / 1 um     more transconductance, more area
  MPGATE          (current source of the second stage)   1 x 8 / 1 -> 3 x 8 / 1 um: more than the input stage can deliver, so that a quick jump of vdd cannot drive the amplifier out of
                  its range.  Before, 100 mV in 10 ns made VDD_VCO swing by 1 - 2 V at FF and TT
  REG_CAPS        new cell in the empty corner left of DECAP_100P, MIM over MOS capacitors like DECAP_100P:
                  CREF  REF - VSS    6 MIM plates + 65 MOS units     filters the noise of REF above 0.1 MHz
                  CFF   VOUT - FB    10 MIM plates                   noise gain 1 instead of 2 above 0.1 MHz
                  COUT  VOUT - VSS   110 MOS units below CFF         keeps the loop stable
  wires           REF and FB leave the regulator on Metal2, VOUT on a 3.6 um Metal4 strap; Metal2 through the gap above DECAP_100P.  The capacitors' ground goes to the regulator's own vss link
Nothing else in the regulator changes.  The simulations are in build/sim/regnoise, the result in docs/regulator_noise.md.
Coordinates: regulator cell frame (r270 in the chip) for the devices, PLL frame for the rest, um.      apply(ly, top)   or   python3 regquiet.py IN.gds OUT.gds [NETLIST_DIR]"""
import json, os, sys
import klayout.db as db
sys.path.insert(0, "/foss/designs/pll_compact/layout")
from geom import Canvas, um  # noqa: E402
import pdkcells as P  # noqa: E402
from acell import Fet, boxes, snap  # noqa: E402
import build_lf as B  # noqa: E402

REG, CAPS = "VCO_REG_L", "REG_CAPS"
X0, Y0 = -342.1, -281.5                          # REG_CAPS origin in the PLL frame: same lower edge as DECAP_100P, 2 um left of it
LC, WC, NR, GAPC, INS, GY = 6.0, 18.5, 5, 3.0, 1.6, 5.0
NU_B, K_B, NU_A, K_A = 13, 3, 22, 5              # B: CREF (left), A: CFF over COUT (right)
LD = {"comp": (22, 0), "poly": (30, 0), "m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0), "v4": (41, 0), "m5": (81, 0), "ft": (75, 0)}


def box(x0, y0, x1, y1): return db.Box(um(min(x0, x1)), um(min(y0, y1)), um(max(x0, x1)), um(max(y0, y1)))


def clear(ly, cell, lay, b):
    """cut a window out of the cell's own shapes"""
    sh = cell.shapes(ly.layer(*LD[lay])); hit = db.Region(); w = db.Region(b); n = 0
    for s in [s for s in sh.each_touching(b) if not s.is_text()]:
        if not (db.Region(s.polygon) & w).is_empty(): hit.insert(s.polygon); sh.erase(s); n += 1
    if n: sh.insert((hit.merged() - w).merged())
    return n


def fet(cv, kind, w, l, nf, xc, y0, name):
    """transistor with its diffusion centred on xc, lower edge at y0"""
    c = (P.nfet if kind == "n" else P.pfet)(cv.ly, w, l=l, nf=nf); q = boxes(cv.ly, c, 22)[0]; return Fet(cv, kind, w, l, nf, snap(xc - (q[0] + q[2]) / 2), snap(y0 - q[1]), name, {}, 0.0, 0.0)


def devices(ly):
    """the five transistors, in the regulator's own frame; their wires end on the router's old Metal3 columns"""
    c = ly.cell(REG); cv = Canvas(ly, c); old = {"MPLUS": (52.66, 15.56, 58.36, 22.68), "MMINUS": (72.06, 15.56, 77.76, 22.68), "MMIR": (107.41, 3.10, 112.49, 10.07), "MPULL": (124.94, 3.10, 130.02, 10.07), "MPGATE": (17.38, 15.56, 20.56, 24.68)}
    for n, b in old.items():
        k = [i for i in c.each_inst() if i.bbox() == box(*b)]; assert len(k) == 1, (n, len(k)); print(f"{n}: {k[0].cell.name} removed"); k[0].delete()
    for b in ((50.9, 15.4, 58.8, 23.0), (70.3, 15.4, 78.2, 23.0), (105.3, 3.0, 112.9, 10.4), (122.8, 3.0, 130.4, 10.4), (15.8, 15.4, 22.2, 24.95)):
        for l in ("m1", "m2", "v1", "v2"): clear(ly, c, l, box(*b))
    # input pair: gate on REF / FB, source TAIL, drain MIR / DRIVE
    for n, xc, xg, xs, xd in (("MPLUS", 55.51, 55.50, 54.50, 56.55), ("MMINUS", 74.91, 74.90, 73.90, 75.95)):
        f = fet(cv, "p", 8.0, 1.0, 10, xc, 16.0, n); yg = snap((f.gbar[1] + f.gbar[3]) / 2); assert abs(f.ys - 16.56) < 0.03 and abs(yg - 24.5) < 0.01, (f.ys, yg); cv.via(xg, yg, "m1", "m3"); cv.via(xs, 16.56, "m2", "m3"); cv.via(xd, f.yd, "m2", "m3")
        if n == "MPLUS": cv.vline("m3", xd, 21.44, f.yd, w=0.40)                # the drain's column comes from below
        else: clear(ly, c, "m3", box(xd - 0.25, 21.0, xd + 0.25, f.yd - 0.20))
        print(f"{n}: 10 x 8 / 1 um, diffusion x {f.comp[0]:.2f} .. {f.comp[2]:.2f}")
    f = fet(cv, "p", 8.0, 1.0, 3, 19.27, 16.0, "MPGATE"); yg = snap((f.gbar[1] + f.gbar[3]) / 2); assert abs(f.ys - 16.54) < 0.01 and abs(f.yd - 23.46) < 0.01 and abs(yg - 24.5) < 0.01, (f.ys, f.yd, yg)
    cv.via(19.0, yg, "m1", "m3"); cv.via(17.6, f.ys, "m2", "m3"); cv.via(20.85, f.yd, "m2", "m3"); print(f"MPGATE: 3 x 8 / 1 um, diffusion x {f.comp[0]:.2f} .. {f.comp[2]:.2f}")
    # mirror: MMIR is the diode
    f = fet(cv, "n", 5.0, 5.0, 1, 110.41, 3.4, "MMIR"); yg = snap((f.gbar[1] + f.gbar[3]) / 2); s, d = f.s[0], f.d[0]; xs, xd = snap((s[0] + s[2]) / 2), snap((d[0] + d[2]) / 2); assert abs(f.ys - 3.96) < 0.03 and 8.70 < yg < 9.0, (f.ys, yg)
    cv.hline("m2", xs, 109.0, f.ys, w=0.40); cv.via(109.0, 3.96, "m2", "m3"); cv.rect("m1", xd - 0.19, f.yd, xd + 0.19, f.gbar[3]); cv.via(110.95, yg, "m1", "m3"); print(f"MMIR: 5 / 5 um, diffusion x {f.comp[0]:.2f} .. {f.comp[2]:.2f}")
    f = fet(cv, "n", 5.0, 5.0, 1, 126.74, 3.4, "MPULL"); yg = snap((f.gbar[1] + f.gbar[3]) / 2); s, d = f.s[0], f.d[0]; xs, xd = snap((s[0] + s[2]) / 2), snap((d[0] + d[2]) / 2)
    cv.hline("m2", xs, 126.2, f.ys, w=0.40); cv.via(126.2, 3.96, "m2", "m3"); cv.via(127.0, yg, "m1", "m3"); cv.vline("m3", 127.0, yg, 9.89, w=0.40); cv.hline("m2", 127.8, xd, f.yd, w=0.40); cv.via(127.8, f.yd, "m2", "m3"); cv.vline("m3", 127.8, f.yd, 8.84, w=0.40); print(f"MPULL: 5 / 5 um, diffusion x {f.comp[0]:.2f} .. {f.comp[2]:.2f}")
    # REF and FB from the last Metal3 column of their tracks to Metal2 and out of the cell; VOUT strap
    for x, y, x1 in ((87.7, 27.8, 138.0), (115.7, 31.8, 139.4)):              # the last Metal3 column of each net
        cv.via(x, y, "m2", "m3"); cv.rect("m2", x - 0.25, y - 0.25, x1 + 0.25, y + 0.25)
    cv.rect("m4", 40.0, 122.72, 45.0, 124.92); cv.rect("m4", 42.5, 116.40, 45.0, 124.92); cv.rect("m4", 42.5, 116.40, 140.0, 120.00)
    return dict(ref=(-88.54 + 27.8, -12.98 - 138.0), fb=(-88.54 + 31.8, -12.98 - 139.4), vout=(-88.54 + 116.4, -88.54 + 120.0, -12.98 - 140.0))


def caps(ly):
    top = ly.create_cell(CAPS); cv = Canvas(ly, top); c, u, gp = B.unit_geom(ly, LC, WC); pitch = snap(u[2] - u[0] - 1.0); rowp = snap(gp[3] - u[1] + 1.45); wid = lambda n: snap((n - 1) * pitch + (u[2] - u[0])); WB, WA = wid(NU_B), wid(NU_A); y0 = snap(-u[1] + 0.95); xA = snap(WB + 3.2); rails = (-1.6, snap(WB + 1.6), snap(xA + WA + 1.6)); info = {}
    for nm, x0, NU, K, W in (("B", 0.0, NU_B, K_B, WB), ("A", xA, NU_A, K_A, WA)):
        rows = [B.mos_row(cv, c, u, gp, x0, snap(y0 + r * rowp), NU) for r in range(NR)]; Hb = snap(rows[-1][0] + 0.8); wf = snap((W - 2 * INS - (K - 1) * GAPC) / K - 0.0049, 0.01); hf = snap((Hb - 2 * INS - GY) / 2 - 0.0049, 0.01); assert wf <= 28.7, wf
        fx = [snap(x0 + INS + i * (wf + GAPC)) for i in range(K)]; fy = [INS, snap(INS + hf + GY)]; m = P.mim(ly, wf, hf)
        for x in fx:
            for y in fy: cv.place(m, x, y)
        for i in [i for i in top.each_inst() if i.cell.name == m.name]: i.flatten()
        sy = (snap(fy[0] + hf + 0.9), snap(fy[1] - 0.9)); strips = [(snap(x - 0.6), snap(x + wf + 0.6)) for x in fx]; assert max(q - a for a, q in strips) <= 30.0, strips          # MSLOT.1: metal without slots is at most 30 um wide
        cv.rect("m3", strips[0][0], sy[0], strips[-1][1], sy[1])
        for a, b in strips: cv.rect("m3", a, 0.3, b, Hb + 0.3)
        for yg, ybar, _, gx in rows:
            cv.hline("m2", gx[0], gx[-1], yg, w=0.40)
            for a, b in strips:
                n = int((b - a - 1.2) / 3.0)
                for k in range(n + 1):
                    x = snap(a + 0.6 + k * (b - a - 1.2) / n)
                    if gx[0] <= x <= gx[-1]: cv.via(x, yg, "m2", "m3")
        # top plates (Metal5) joined across the columns and across the row gap
        xl, xr = (rails[0] - 0.5, rails[1] + 0.5) if nm == "B" else (fx[0], fx[-1] + wf)
        for y in fy:
            for q in (0.12, 0.37, 0.63, 0.88): yy = snap(y + q * hf); cv.rect("m5", xl, yy - 3.0, xr, yy + 3.0)
        for x in fx: cv.rect("m5", x + 2.0, fy[0] + hf - 1.0, x + wf - 2.0, fy[1] + 1.0)
        # bottom plates: Via4 on the plate edge -> Metal5 patch -> Metal4 island -> Via3 -> Metal3 (as eco_cal.py's rowgap, MIMTM.10)
        yL, yU = snap(fy[0] + hf), fy[1]; m5 = top.shapes(ly.layer(*LD["m5"])); patch = db.Region(); m4, v4, v3 = ([], [], [])
        for x in fx:
            xc = snap(x + wf / 2)
            for s, yy, up in ((-1, yL, 1), (1, yU, -1)):
                xs = [snap(xc + s * (1.02 + 0.66 * k)) for k in range(14)]; a, b = min(xs), max(xs); Y = lambda v: snap(yy + up * v)
                m4 += [(a - 0.53, Y(0.50), b + 0.53, Y(1.30)), (a - 0.25, Y(2.52), b + 0.25, Y(3.18))]; v4 += [(q, Y(v)) for q in xs for v in (0.77, 2.85)]; v3 += [(q, Y(2.85)) for q in xs]; patch.insert(box(a - 0.20, Y(0.60), b + 0.20, Y(3.05)))
            patch.insert(box(xc - 9.8, yL + 2.0, xc + 9.8, yU - 2.0))
        patch.merge(); reg = db.Region(top.begin_shapes_rec(ly.layer(*LD["m5"]))).merged(); m5.clear(); m5.insert((reg - patch.sized(600)).merged()); m5.insert(patch)
        for q in m4: cv.rect("m4", *q)
        for q in v4: cv.pad("v4", *q, 0.26)
        for q in v3: cv.pad("v3", *q, 0.26)
        info[nm] = dict(rows=rows, fx=fx, fy=fy, wf=wf, hf=hf, strips=strips, K=K, NU=NU)
    # ground: U bars -> Metal1 rails -> Metal4 -> Metal5; a 0.8 um Metal5 line along the upper edge between the chip's vdd wire and FB's plates
    for _, ybar, _, _ in info["A"]["rows"]: cv.hline("m1", rails[0], rails[2], ybar, w=0.60)
    G0, G1 = 113.2, 114.0
    for i, x in enumerate(rails):
        cv.rect("m1", x - 0.3, 0.0, x + 0.3, Hb)
        for _, ybar, _, _ in info["A"]["rows"]:
            for dy in (0.0, 0.8, 1.6): cv.via(x, snap(ybar + dy), "m1", "m4")
        cv.rect("m4", x - 0.5, 0.3, x + 0.5, Hb - 0.3); cv.rect("m5", x - 0.5, 0.3, x + 0.5, G1 if i else Hb - 0.3)
        for k in range(int((Hb - 1.2) / 0.8)): cv.pad("v4", x, snap(0.9 + k * 0.8), 0.26)
    cv.rect("m5", rails[1] - 0.5, G0, rails[2] + 0.5, G1)
    # FB: Metal5 tab above the plates, stack down to Metal2 in two gaps between the Metal3 strips
    A = info["A"]; yt = snap(Hb + 0.42); tabs = []
    for i in (2, 3):
        x = snap((A["strips"][i][1] + A["strips"][i + 1][0]) / 2); cv.rect("m5", x - 3.0, A["fy"][1] + A["hf"] - 0.6, x + 3.0, yt + 0.25); cv.via(x, yt, "m2", "m5"); tabs.append(x)
    cv.hline("m2", tabs[0], tabs[1], yt, w=0.50)
    # landings of REF and VOUT on the Metal3 strips, just above the plates
    lr = snap(info["B"]["fx"][2] + info["B"]["wf"] / 2); lv = snap(A["fx"][4] + A["wf"] / 2); cv.rect("m3", lr - 1.0, Hb - 0.5, lr + 1.0, Hb + 2.4); [cv.pad("v2", lr + dx, Hb + dy, 0.26) for dx in (-0.6, 0.0, 0.6) for dy in (0.9, 1.5)]; cv.rect("m2", lr - 0.9, Hb + 0.6, lr + 0.9, Hb + 2.2)
    cv.rect("m3", lv - 2.0, Hb - 0.5, lv + 2.0, Hb + 4.2); [cv.pad("v2", lv + dx, Hb + dy, 0.26) for dx in (-0.99, -0.33, 0.33, 0.99) for dy in (0.90, 1.56, 2.22, 2.88, 3.54)]; cv.rect("m2", lv - 1.5, Hb + 0.6, lv + 1.5, Hb + 4.0)
    for l, t, x, y in (("m5t", "VSS", rails[2], 60.0), ("m3t", "REF", info["B"]["strips"][0][0] + 2, 2.0), ("m3t", "VOUT", A["strips"][0][0] + 2, 2.0), ("m5t", "FB", A["fx"][0] + 5, 20.0)): cv.label(l, t, x, y)
    mim = lambda w, h: 1.99e-3 * w * h + 0.2383e-3 * 2 * (w + h); b, a = info["B"], info["A"]; q = top.dbbox(); print(f"{CAPS}: {q.left:.2f} {q.bottom:.2f} .. {q.right:.2f} {q.top:.2f} um, Hb {Hb}; CREF {2 * K_B * mim(b['wf'], b['hf']):.1f} pF MIM ({b['wf']} x {b['hf']}) + {NU_B * NR * LC * WC * 3.983e-3:.1f} pF MOS; CFF {2 * K_A * mim(a['wf'], a['hf']):.1f} pF ({a['wf']} x {a['hf']}); COUT {NU_A * NR * LC * WC * 3.983e-3:.1f} pF")
    return dict(Hb=Hb, lr=lr, lv=lv, tab=tabs[1], yt=yt, rail=rails[2], B=(b["wf"], b["hf"]), A=(a["wf"], a["hf"]))


def netlist(i):
    L = [f".subckt {CAPS} REF FB VOUT VSS"] + [f"XCRM{k} VSS REF cap_mim_2f0_m4m5_noshield c_width={i['B'][0]:g}u c_length={i['B'][1]:g}u" for k in range(2 * K_B)] + [f"XCFM{k} FB VOUT cap_mim_2f0_m4m5_noshield c_width={i['A'][0]:g}u c_length={i['A'][1]:g}u" for k in range(2 * K_A)]
    return "\n".join(L + [f"XCRN{k} REF VSS cap_nmos_03v3 c_width={WC:g}u c_length={LC:g}u" for k in range(NU_B * NR)] + [f"XCON{k} VOUT VSS cap_nmos_03v3 c_width={WC:g}u c_length={LC:g}u" for k in range(NU_A * NR)] + [f".ends {CAPS}"]) + "\n"


def apply(ly, top):
    w = devices(ly); i = caps(ly); top.insert(db.CellInstArray(ly.cell(CAPS).cell_index(), db.Trans(um(X0), um(Y0)))); cv = Canvas(ly, top); Yt = Y0 + i["Hb"]; before = {l: db.Region(top.begin_shapes_rec(ly.layer(*LD[l]))).merged() for l in ("m2", "m3", "m4", "m5")}
    r = {"m2": [], "m3": [], "m4": []}
    # REF (uppermost), FB, VOUT: left through the gap between the regulator and DECAP_100P, then down to the capacitors
    xr, yr = w["ref"]; x1 = X0 + i["lr"]; r["m2"] += [(x1 - 0.25, yr - 0.25, xr + 0.25, yr + 0.25), (x1 - 0.25, Yt + 1.0, x1 + 0.25, yr + 0.25)]
    xf, yf = w["fb"]; x2 = X0 + i["tab"]; r["m2"] += [(x2 - 0.25, yf - 0.25, xf + 0.25, yf + 0.25), (x2 - 0.25, Y0 + i["yt"] - 0.25, x2 + 0.25, yf + 0.25)]
    va, vb, ve = w["vout"]; x3 = X0 + i["lv"]; yv = (-157.2, -154.2); r["m4"] += [(va, yv[0], vb, ve + 0.5)]; r["m2"] += [(x3 - 1.5, yv[0], vb, yv[1]), (x3 - 1.5, Yt + 1.0, x3 + 1.5, yv[1])]
    vs = [(va + 0.48 + 0.66 * k, yv[0] + 0.51 + 0.66 * n) for k in range(5) for n in range(4)]; r["m3"] += [(va + 0.1, yv[0] + 0.1, vb - 0.1, yv[1] - 0.1)]
    for x, y in vs: cv.pad("v2", x, y, 0.26); cv.pad("v3", x, y, 0.26)
    # ground: Metal4 from the right rail up and over to the regulator's vss link at (-75.9 .. -70, -158.4 .. -143)
    R = X0 + i["rail"]; r["m4"] += [(R - 3.5, Yt + 0.33, R + 0.5, -154.4), (R - 3.5, -158.4, -75.5, -154.4), (R - 0.5, Yt - 1.0, R + 0.5, Yt + 0.5)]
    G = Y0 + 113.6
    for k in range(5): cv.pad("v4", R - 2.9 + 0.66 * k, G, 0.26)                 # guard line (Metal5) on the same ground
    for l in r:
        for q in r[l]: cv.rect(l, *q)
    for c in [c for c in ly.top_cells() if c.name != top.name]: ly.prune_cell(c.cell_index(), -1)          # the old transistors, the opened MIM cells
    return w, i


if __name__ == "__main__":
    ly = db.Layout(); ly.read(sys.argv[1]); w, i = apply(ly, ly.cell("PLL_C5"))
    if len(sys.argv) > 3: open(os.path.join(sys.argv[3], CAPS + ".spice"), "w", newline="\n").write(netlist(i)); json.dump(i, open(os.path.join(sys.argv[3], CAPS + ".json"), "w"))
    from tidy import tidy  # noqa: E402
    tidy(ly); ly.write(sys.argv[2]); print("wrote", sys.argv[2])
