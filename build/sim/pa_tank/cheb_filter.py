"""cheb_filter.py (2026-12-06): Chebyshev low-pass filter after the off-chip tank (between the series capacitor C_S and the
50 ohm antenna), and the tank (L_T, C_S) retuned so that the PA drain still sees a real load at 2.402 GHz with the filter
as its load.  Analytic (ABCD matrices), no ngspice.  Drain-side parts (pad, bond wire, on-chip C) from tank_calc.py.

Board parts are modelled with assumed 0402 parasitics (replace with the vendor S-parameters for the chosen parts):
  inductor: Q 35 at 2.4 GHz (series R = w L / Q, constant), 0.10 pF across it;
  capacitor to ground: 0.15 ohm + 0.5 nH in series (part + pads + via to the ground plane).
  python3 cheb_filter.py            -> option table, chosen design, filt_*.cir (SPICE lines for bars_tank.py TANK_FILT)
"""
import contextlib, io, json, os, sys
import numpy as np
from scipy.optimize import fsolve
with contextlib.redirect_stdout(io.StringIO()):
    import tank_calc as t

R0, F0 = 50.0, 2.402e9
H2F, H3F = 2 * F0, 3 * F0
BAND_EDGE = 2.4835e9
Q_L, CP_L, ESR_C, ESL_C = 35.0, 0.10e-12, 0.15, 0.5e-9
STD_L = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6]   # nH, 0402
STD_C = [round(0.1 * k, 1) for k in range(2, 31)] + [3.3, 3.6, 3.9, 4.3, 4.7]                          # pF, 0402 C0G
HERE = os.path.dirname(os.path.abspath(__file__))
w = lambda f: 2 * np.pi * f


def cheb_g(n, ripple_db):                       # low-pass prototype g1..gn (equal terminations for odd n)
    beta = np.log(1 / np.tanh(ripple_db / 17.37))
    gam = np.sinh(beta / (2 * n))
    a = [np.sin((2 * k - 1) * np.pi / (2 * n)) for k in range(1, n + 1)]
    b = [gam ** 2 + np.sin(k * np.pi / n) ** 2 for k in range(1, n + 1)]
    g = [2 * a[0] / gam]
    for k in range(2, n + 1):
        g.append(4 * a[k - 2] * a[k - 1] / (b[k - 2] * g[-1]))
    return g


def design(n, ripple_db, fc):                   # pi form: shunt C, series L, shunt C, ...  -> [(kind, value)]
    return [("C", g / (w(fc) * R0)) if k % 2 == 0 else ("L", g * R0 / w(fc)) for k, g in enumerate(cheb_g(n, ripple_db))]


def snap(parts, comp=True):
    """Nearest standard value.  comp: first compensate the part's own parasitic at 2.402 GHz, so that the part has the
    design reactance there (a capacitor with ESL looks larger: C_eff = C / (1 - w^2 ESL C); an inductor with C across it too)."""
    out = []
    for kind, v in parts:
        lst, sc = (STD_C, 1e-12) if kind == "C" else (STD_L, 1e-9)
        if comp:
            v = v / (1 + w(F0) ** 2 * v * (ESL_C if kind == "C" else CP_L))
        out.append((kind, min(lst, key=lambda s: abs(s * sc - v)) * sc))
    return out


ser = lambda z: np.array([[1, z], [0, 1]], dtype=complex)
shu = lambda y: np.array([[1, 0], [y, 1]], dtype=complex)


def z_L(f, L, real=True):
    if not real:
        return 1j * w(f) * L
    zs = w(2.4e9) * L / Q_L + 1j * w(f) * L
    return 1 / (1 / zs + 1j * w(f) * CP_L)


def z_C(f, C, real=True):
    return (ESR_C + 1j * w(f) * ESL_C if real else 0) + 1 / (1j * w(f) * C)


def abcd_filter(f, parts, real=True):
    m = np.eye(2, dtype=complex)
    for kind, v in parts:
        m = m @ (shu(1 / z_C(f, v, real)) if kind == "C" else ser(z_L(f, v, real)))
    return m


def s21_db(f, parts, real=True):
    (A, B), (C, D) = abcd_filter(f, parts, real)
    return 20 * np.log10(abs(2 / (A + B / R0 + C * R0 + D)))


def zin(f, parts, real=True):
    (A, B), (C, D) = abcd_filter(f, parts, real)
    return (A * R0 + B) / (C * R0 + D)


def chain(f, L_T, C_S, parts, real=True):       # drain node -> antenna; returns (Z_drain, V_ant / I_drain)
    m = shu(1j * w(f) * (t.C_ON + t.C_PAD)) @ ser(t.R_BW + 1j * w(f) * t.L_BW) \
        @ shu(1 / (0.3 + 1j * w(f) * L_T) + 1j * w(f) * 0.10e-12) @ ser(1 / (1j * w(f) * C_S))
    if parts:
        m = m @ abcd_filter(f, parts, real)
    (A, B), (C, D) = m
    return (A + B / R0) / (C + D / R0), 1 / (C + D / R0)


def retune(r_t, parts, x0=(1.2e-9, 1.9e-12)):
    def F(x):
        z = chain(F0, x[0] * 1e-9, x[1] * 1e-12, parts)[0]
        return [z.real - r_t, z.imag]
    x, info, ok, msg = fsolve(F, [x0[0] * 1e9, x0[1] * 1e12], full_output=True)
    return (x[0] * 1e-9, x[1] * 1e-12) if ok == 1 else (np.nan, np.nan)


def fmt(parts):
    return " ".join(f"{k}{v * (1e12 if k == 'C' else 1e9):.2f}" for k, v in parts)


def harm_rel(L_T, C_S, parts, ref):             # dBc change of H2 / H3 at the antenna vs the reference network (harmonic current source)
    def hk(LT, CS, p):
        z1, z2, z3 = (abs(chain(k * F0, LT, CS, p)[1]) for k in (1, 2, 3))
        return np.array([20 * np.log10(z2 / z1), 20 * np.log10(z3 / z1)])
    return hk(L_T, C_S, parts) - hk(*ref, None)


if __name__ == "__main__":
    print("options (standard 0402 values, with the assumed parasitics): attenuation dB at 2.402 / 2.4835 / 4.804 / 7.206 GHz, return loss dB at 2.402 GHz")
    rows = []
    for n in (5, 7):
        for rip in (0.01, 0.05, 0.1):
            for fc in (2.6e9, 2.7e9, 2.8e9, 3.0e9):
                p = snap(design(n, rip, fc))
                a = [-s21_db(f, p) for f in (F0, BAND_EDGE, H2F, H3F)]
                g = (zin(F0, p) - R0) / (zin(F0, p) + R0)
                rl = -20 * np.log10(abs(g))
                ai = [-s21_db(f, snap(design(n, rip, fc), False), False) for f in (H2F, H3F)]
                rows.append((n, rip, fc, p, a, rl, ai))
                vals = fmt(p)
                print(f"n {n} ripple {rip:4.2f} dB fc {fc / 1e9:.1f} GHz: IL {a[0]:.2f} / {a[1]:.2f}  H2 {a[2]:5.1f}  H3 {a[3]:5.1f}  RL {rl:4.1f}   (ideal H2 {ai[0]:.1f} H3 {ai[1]:.1f})   {vals}")

    # ---- chosen filter: 7th order, 0.01 dB ripple, ripple edge 2.8 GHz (pi form, shunt C at both ends)
    N, RIP, FC = int(os.environ.get("FN", 7)), float(os.environ.get("FRIP", 0.01)), float(os.environ.get("FFC", 2.8e9))
    ideal = design(N, RIP, FC)
    P = snap(ideal)
    print(f"\nchosen: n {N}, ripple {RIP} dB, ripple edge {FC / 1e9} GHz")
    print("  prototype g:", " ".join(f"{g:.4f}" for g in cheb_g(N, RIP)))
    print("  exact (no parasitics):", fmt(ideal))
    print("  standard 0402 parts (compensated for the assumed parasitics at 2.402 GHz):", fmt(P))
    fs = [1.0e9, 2.0e9, F0, 2.441e9, BAND_EDGE, 2.8e9, 3.2e9, 3.6e9, 4.0e9, H2F, 6.0e9, H3F, 9.6e9, 12.0e9]
    print("  f GHz   S21 with parasitics   S21 same parts, no parasitics   S21 exact Chebyshev")
    resp = []
    for f in fs:
        r = (s21_db(f, P), s21_db(f, P, False), s21_db(f, ideal, False))
        resp.append([f / 1e9, *r])
        print(f"  {f / 1e9:6.3f}  {r[0]:8.2f}  {r[1]:8.2f}  {r[2]:8.2f}")
    zf = zin(F0, P)
    print(f"  filter input at 2.402 GHz: {zf.real:.1f}{zf.imag:+.1f}j ohm (return loss {-20 * np.log10(abs((zf - R0) / (zf + R0))):.1f} dB)")
    print("  same parts, other parasitics (capacitor ESL / inductor C across / inductor Q): S21 dB at 2.402 / 4.804 / 7.206 GHz, return loss at 2.402")
    sens = []
    g_ = globals()
    for esl, cpl, q in ((0.3e-9, 0.05e-12, 35), (0.4e-9, 0.10e-12, 35), (0.5e-9, 0.10e-12, 35), (0.7e-9, 0.15e-12, 35),
                        (0.5e-9, 0.10e-12, 20), (0.5e-9, 0.10e-12, 60)):
        g_["ESL_C"], g_["CP_L"], g_["Q_L"] = esl, cpl, q
        z_ = zin(F0, P)
        row = [esl * 1e9, cpl * 1e12, q, *(s21_db(f, P) for f in (F0, H2F, H3F)), -20 * np.log10(abs((z_ - R0) / (z_ + R0)))]
        sens.append(row)
        print("    ESL {:.1f} nH, {:.2f} pF, Q {:.0f}: {:6.2f} {:7.1f} {:7.1f}   RL {:.1f}".format(*row))
    g_["ESL_C"], g_["CP_L"], g_["Q_L"] = 0.5e-9, 0.10e-12, 35.0

    # ---- tank retuned with the filter as its load: real drain load R_T at 2.402 GHz
    ref = (1.2e-9, 1.8e-12)                                       # tuned tank without filter (tkT)
    res = {}
    for r_t in (224.0, float(os.environ.get("RT2", 208.0))):
        lx, cx = retune(r_t, P)
        best = min(((l, c) for l in STD_L for c in STD_C),
                   key=lambda lc: abs(chain(F0, lc[0] * 1e-9, lc[1] * 1e-12, P)[0] - r_t))
        lt, cs = best[0] * 1e-9, best[1] * 1e-12
        zd = [chain(f, lt, cs, P)[0] for f in (F0, 2.441e9, BAND_EDGE)]
        dh = harm_rel(lt, cs, P, ref)
        dh_nf = harm_rel(lt, cs, None, ref)
        print(f"\nR_T {r_t:.0f} ohm: exact L_T {lx * 1e9:.3f} nH, C_S {cx * 1e12:.3f} pF -> standard L_T {best[0]} nH, C_S {best[1]} pF")
        print("  drain at 2.402 / 2.441 / 2.4835 GHz: " + "  ".join(f"{z.real:.1f}{z.imag:+.1f}j" for z in zd))
        print(f"  H2 / H3 at the antenna vs the tuned tank without filter (tkT): {dh[0]:+.1f} / {dh[1]:+.1f} dB"
              f"   (same tank without the filter: {dh_nf[0]:+.1f} / {dh_nf[1]:+.1f} dB)")
        res[f"{r_t:.0f}"] = dict(exact=[lx * 1e9, cx * 1e12], std=list(best), z_drain=[[z.real, z.imag] for z in zd], harm_rel_tkT_dB=list(dh))

    # ---- SPICE lines of the filter (node fin -> out), with the assumed parasitics, for bars_tank.py TANK_FILT
    lines, node = [f"* {N}th-order Chebyshev low-pass, {RIP} dB ripple, edge {FC / 1e9} GHz (cheb_filter.py); assumed 0402 parasitics"], "fin"
    for i, (kind, v) in enumerate(P, 1):
        if kind == "C":
            lines += [f"CF{i} {node} cf{i}a {v * 1e12:.2f}p", f"LF{i}e cf{i}a cf{i}b {ESL_C * 1e9:.2f}n", f"RF{i}e cf{i}b 0 {ESR_C}"]
        else:
            nxt = "out" if i == len(P) else f"nf{i}"
            lines += [f"LF{i} {node} lf{i}a {v * 1e9:.2f}n", f"RF{i} lf{i}a {nxt} {w(2.4e9) * v / Q_L:.3f}", f"CF{i}p {node} {nxt} {CP_L * 1e12:.2f}p"]
            node = nxt
    if node != "out":                                             # pi form ends with a shunt C at the last node: rename it to out
        lines = [l.replace(f" {node} ", " out ") if l.split()[1] == node or l.split()[2] == node else l for l in lines]
    tag = f"n{N}_{RIP:g}dB_{FC / 1e9:g}GHz"
    open(f"{HERE}/filt_{tag}.cir", "w").write("\n".join(lines) + "\n")
    print(f"\nwrote filt_{tag}.cir")
    json.dump(dict(n=N, ripple_dB=RIP, fc_GHz=FC / 1e9, g=cheb_g(N, RIP), exact=[[k, v] for k, v in ideal], std=[[k, v] for k, v in P],
                   response=resp, z_in=[zf.real, zf.imag], tank=res, sensitivity=sens,
                   parasitics=dict(Q_L=Q_L, CP_L=CP_L, ESR_C=ESR_C, ESL_C=ESL_C)),
              open(f"{HERE}/cheb_filter.json", "w"), indent=1)
