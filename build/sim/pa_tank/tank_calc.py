#!/usr/bin/env python3
"""Off-chip tank for the class-C PA on ANT (E03, main ad94b28), 2026-12-06.

PA: XMPA, nfet_03v3 16 x 3.125 um = 50 um, L 0.28 um, drain = PA_DRAIN = ANT pin (E03 LVS: Xchain ... ANT ...),
source VSS, gate D1 (last inverter of the chain, low most of the cycle = class C).

Network from the PA drain outwards (the values every sign-off run uses, sim/bars/bars.py):
  C_on    on-chip capacitance at PA_DRAIN: 110 fF wiring (out_res4/pex_rf) + PA drain junction / overlap (estimated below)
  C_pad   ANT pad + ESD                      1.5 pF   (CPAD)
  L_bw    bond wire                          1.2 nH + 0.2 ohm (LBW / RBW)
  board node:
    L_T   tank inductor to VPA = 1.5 V       1.70 nH + 0.3 ohm (LT / RLT); VPA must be an RF ground at the inductor end
    C_T   board / part parasitic             0.10 pF  (CT)
    load  20 pF DC block into 100 ohm        (CDC / RLOAD)
The sign-off load is 100 ohm, an antenna is 50 ohm.  The board-node impedance Z_b is the only thing the PA sees of the
board, so a 50 ohm network that gives the same Z_b at 2.402 GHz gives the PA the same load as every sign-off run
(same power, PA current, peak drain voltage), whatever C_on / C_pad / L_bw really are.

  python3 tank_calc.py            prints everything, writes tank_calc.json
"""
import json, os
import numpy as np

F0 = 2.402e9                          # channel 37 (the transmitter's only channel)
BAND = (2.402e9, 2.441e9, 2.480e9)
VPA = 1.5
R_ANT = 50.0
HERE = os.path.dirname(os.path.abspath(__file__))
w = lambda f: 2 * np.pi * f
par = lambda *z: 1 / sum(1 / x for x in z)

# ---------------------------------------------------------------- on-chip capacitance at the drain
# nfet_03v3 BSIM4 junction parameters (sm141064.ngspice, nfet_03v3.0): cjs, mjs, pbs / cjsws, mjsws, pbsws / cjswgs, mjswgs, pbswgs
CJ, MJ, PB = 0.96797e-3, 0.32071, 0.70172
CJSW, MJSW, PBSW = 1.5663e-10, 0.1, 0.8062
CJSWG, MJSWG, PBSWG = 5.9903e-10, 0.32059, 0.74743
NF, WF = 16, 3.125e-6                 # fingers, finger width
AD, PD = 0.8125e-12, 3.645e-6         # per finger, from the extraction (X6 ... ad=0.8125p pd=3.645u)
COX = 3.9 * 8.854e-12 / 8e-9          # toxe 8 nm
CGDO = 1e-10                          # F/m
L_EFF = 0.28e-6 - 0.15e-6


def cj_drain(v):                      # junction capacitance at reverse bias v
    area = NF * AD * CJ / (1 + v / PB) ** MJ
    side = NF * (PD - WF) * CJSW / (1 + v / PBSW) ** MJSW
    gate = NF * WF * CJSWG / (1 + v / PBSWG) ** MJSWG
    return area + side + gate


ph = np.linspace(0, 2 * np.pi, 721)[:-1]
vd = VPA + 1.35 * np.sin(ph)          # drain swing of the sign-off runs (Vd_max 2.84 .. 3.29 V)
C_JUN = cj_drain(vd).mean()
C_GD = NF * WF * CGDO + 0.5 * COX * NF * WF * L_EFF * 0.5     # overlap + half the channel charge, on for ~half the cycle
C_WIRE = 110.0e-15
C_ON = C_WIRE + C_JUN + C_GD
C_PAD, L_BW, R_BW = 1.5e-12, 1.2e-9, 0.2

OLD = dict(L_T=1.70e-9, R_LT=0.3, C_T=0.10e-12, C_DC=20e-12, R_LOAD=100.0)


def z_board_old(f, p=OLD):
    return par(p["R_LT"] + 1j * w(f) * p["L_T"], 1 / (1j * w(f) * p["C_T"]), p["R_LOAD"] + 1 / (1j * w(f) * p["C_DC"]))


def z_board_A(f, L_T, C_S, R_LT=0.3, C_T=0.10e-12):          # A: shunt L_T to VPA, series C_S to the antenna
    return par(R_LT + 1j * w(f) * L_T, 1 / (1j * w(f) * C_T), R_ANT + 1 / (1j * w(f) * C_S))


def z_board_B(f, L_T, L_S, R_LT=0.3, C_T=0.10e-12, C_DC=100e-12, R_LS=0.3):   # B: shunt L_T, series L_S (+ DC block)
    return par(R_LT + 1j * w(f) * L_T, 1 / (1j * w(f) * C_T), R_ANT + R_LS + 1j * w(f) * L_S + 1 / (1j * w(f) * C_DC))


def z_drain(f, zb, c_on=C_ON, c_pad=C_PAD, l_bw=L_BW):
    return par(1 / (1j * w(f) * (c_on + c_pad)), R_BW + 1j * w(f) * l_bw + zb)


def load_share(f, zb_fn, zl_fn):
    """fraction of the board-node voltage that reaches the load resistor (complex), for the harmonic comparison"""
    return zl_fn(f)


# ---------------------------------------------------------------- solve the 50 ohm versions for the sign-off Z_b
yb = 1 / z_board_old(F0)
G, B = yb.real, yb.imag


def solve_A(yb_t=None):
    """shunt L_T, series C_S for a target board admittance (default: the sign-off board's)"""
    Gt, Bt = (G, B) if yb_t is None else (yb_t.real, yb_t.imag)
    L_T = OLD["L_T"]
    for _ in range(50):
        g_l = (1 / (0.3 + 1j * w(F0) * L_T)).real          # the inductor's own conductance (0.3 ohm)
        X = np.sqrt(R_ANT / (Gt - g_l) - R_ANT ** 2)       # load branch 50 - jX: G_load = 50 / (2500 + X^2)
        b_load = X / (R_ANT ** 2 + X ** 2)
        b_need = Bt - w(F0) * 0.10e-12 - b_load            # what the inductor branch must give
        L_T = (1 / (1j * b_need + g_l)).imag / w(F0)
    return L_T, 1 / (w(F0) * X)


def yb_for_drain(r_t, c_on=None, c_pad=None, l_bw=None):
    """board admittance that makes the drain see a real r_t at F0 (tank resonant with all the drain capacitance)"""
    c_on, c_pad, l_bw = C_ON if c_on is None else c_on, C_PAD if c_pad is None else c_pad, L_BW if l_bw is None else l_bw
    zb = 1 / (1 / r_t - 1j * w(F0) * (c_on + c_pad)) - (R_BW + 1j * w(F0) * l_bw)
    return 1 / zb


def solve_B():
    L_T = OLD["L_T"]
    for _ in range(50):
        g_l = (1 / (0.3 + 1j * w(F0) * L_T)).real
        R = R_ANT + 0.3
        X = np.sqrt(R / (G - g_l) - R ** 2)                  # net series reactance of L_S + C_DC (inductive)
        b_load = -X / (R ** 2 + X ** 2)
        b_need = B - w(F0) * 0.10e-12 - b_load
        L_T = (1 / (1j * b_need + g_l)).imag / w(F0)
    L_S = (X + 1 / (w(F0) * 100e-12)) / w(F0)
    return L_T, L_S


LA, CA = solve_A()
LB, LSB = solve_B()
R_T = abs(z_drain(F0, z_board_old(F0)))                    # tuned: real drain load with the sign-off |Z| (same drain swing)
LT_, CT_ = solve_A(yb_for_drain(R_T))

STD_L = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9]            # nH, 0402 wire-wound / thin film
STD_C = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0]  # pF, 0402 C0G
near = lambda x, s: min(s, key=lambda v: abs(v - x))


def report(tag, zb_fn):
    out = {}
    for f in BAND + (2 * F0, 3 * F0):
        zd = z_drain(f, zb_fn(f))
        out[f"{f / 1e9:.3f}"] = (round(zd.real, 1), round(zd.imag, 1))
    return out


rows = {
    "sign-off board (100 ohm)": report("old", z_board_old),
    f"A exact: L_T {LA * 1e9:.3f} nH, C_S {CA * 1e12:.3f} pF": report("A", lambda f: z_board_A(f, LA, CA)),
    f"B exact: L_T {LB * 1e9:.3f} nH, L_S {LSB * 1e9:.3f} nH + 100 pF": report("B", lambda f: z_board_B(f, LB, LSB)),
}
rows[f"T tuned exact: L_T {LT_ * 1e9:.3f} nH, C_S {CT_ * 1e12:.3f} pF"] = report("T", lambda f: z_board_A(f, LT_, CT_))
LT_s, CT_s = near(LT_ * 1e9, STD_L), near(CT_ * 1e12, STD_C)
rows[f"T tuned standard: {LT_s} nH, {CT_s} pF"] = report("Ts", lambda f: z_board_A(f, LT_s * 1e-9, CT_s * 1e-12))
LA_s, CA_s = near(LA * 1e9, STD_L), near(CA * 1e12, STD_C)
LB_s, LSB_s = near(LB * 1e9, STD_L), near(LSB * 1e9, STD_L)
rows[f"A standard: {LA_s} nH, {CA_s} pF"] = report("As", lambda f: z_board_A(f, LA_s * 1e-9, CA_s * 1e-12))
rows[f"B standard: {LB_s} nH, {LSB_s} nH + 100 pF"] = report("Bs", lambda f: z_board_B(f, LB_s * 1e-9, LSB_s * 1e-9))


# harmonic rejection: load voltage per drain voltage, harmonic relative to the fundamental, compared with the sign-off board
def v_load_per_v_drain(f, zb, zload_branch, r_load):
    zbw = R_BW + 1j * w(f) * L_BW
    vb = zb / (zb + zbw)                      # board node per drain voltage
    return vb * r_load / zload_branch         # load resistor voltage per drain voltage


def harm(name, zb_fn, zl_fn, r_load):
    t = [abs(v_load_per_v_drain(k * F0, zb_fn(k * F0), zl_fn(k * F0), r_load)) for k in (1, 2, 3)]
    return [round(20 * np.log10(t[k] / t[0]), 1) for k in (1, 2)]


h_old = harm("old", z_board_old, lambda f: OLD["R_LOAD"] + 1 / (1j * w(f) * OLD["C_DC"]), OLD["R_LOAD"])
h_A = harm("A", lambda f: z_board_A(f, LA_s * 1e-9, CA_s * 1e-12), lambda f: R_ANT + 1 / (1j * w(f) * CA_s * 1e-12), R_ANT)
h_T = harm("T", lambda f: z_board_A(f, LT_s * 1e-9, CT_s * 1e-12), lambda f: R_ANT + 1 / (1j * w(f) * CT_s * 1e-12), R_ANT)
h_B = harm("B", lambda f: z_board_B(f, LB_s * 1e-9, LSB_s * 1e-9),
           lambda f: R_ANT + 0.3 + 1j * w(f) * LSB_s * 1e-9 + 1 / (1j * w(f) * 100e-12), R_ANT)


# drain resonance (Im Y_drain = 0) and its sensitivity to the parts that are not on the board
def f_res(zb_fn, **kw):
    fs = np.linspace(1.8e9, 3.2e9, 14001)
    im = np.array([(1 / z_drain(f, zb_fn(f), **kw)).imag for f in fs])
    i = np.where(np.diff(np.sign(im)) != 0)[0]
    return [round(fs[k] / 1e9, 3) for k in i]


zbA = lambda f: z_board_A(f, LT_s * 1e-9, CT_s * 1e-12)
sens = {
    "nominal": f_res(zbA),
    "C_pad 1.2 pF": f_res(zbA, c_pad=1.2e-12), "C_pad 1.8 pF": f_res(zbA, c_pad=1.8e-12),
    "L_bw 0.9 nH": f_res(zbA, l_bw=0.9e-9), "L_bw 1.5 nH": f_res(zbA, l_bw=1.5e-9),
}

print(f"on-chip C at PA_DRAIN: wiring {C_WIRE * 1e15:.0f} fF + junction {C_JUN * 1e15:.0f} fF (mean over the swing) "
      f"+ gate-drain {C_GD * 1e15:.0f} fF = {C_ON * 1e15:.0f} fF;  pad {C_PAD * 1e12:.1f} pF")
zb0 = z_board_old(F0)
print(f"sign-off board node at {F0 / 1e9:.3f} GHz: Z_b = {zb0.real:.2f} {zb0.imag:+.2f}j ohm  "
      f"(Y_b = {G * 1e3:.3f} {B * 1e3:+.3f}j mS)")
print(f"A  shunt L_T {LA * 1e9:.3f} nH to VPA, series C_S {CA * 1e12:.3f} pF to the antenna  -> standard {LA_s} nH / {CA_s} pF")
print(f"T  tuned (drain real {R_T:.0f} ohm): shunt L_T {LT_ * 1e9:.3f} nH, series C_S {CT_ * 1e12:.3f} pF -> standard {LT_s} nH / {CT_s} pF")
print(f"B  shunt L_T {LB * 1e9:.3f} nH to VPA, series L_S {LSB * 1e9:.3f} nH + 100 pF DC block    -> standard {LB_s} nH / {LSB_s} nH")
print("\nimpedance the PA drain sees, ohm (R, X) at GHz:")
for k, v in rows.items():
    print(f"  {k:44s} " + "  ".join(f"{f}: {r:7.1f}{x:+7.1f}j" for f, (r, x) in v.items()))
print(f"\nH2 / H3 at the load, change against the sign-off board (dB, negative = less harmonic; drain harmonics assumed equal):")
print(f"  A (series C): H2 {h_A[0] - h_old[0]:+.1f} dB, H3 {h_A[1] - h_old[1]:+.1f} dB")
print(f"  T (series C): H2 {h_T[0] - h_old[0]:+.1f} dB, H3 {h_T[1] - h_old[1]:+.1f} dB")
print(f"  B (series L): H2 {h_B[0] - h_old[0]:+.1f} dB, H3 {h_B[1] - h_old[1]:+.1f} dB")
print(f"\ndrain resonance (GHz) with the tuned standard parts ({LT_s} nH / {CT_s} pF): " +
      ", ".join(f"{k} {v[0]:.3f}" for k, v in sens.items()))
print(f"\ntuned: R_T {R_T:.1f} ohm (|Z| the sign-off runs saw), on-chip + pad {(C_ON + C_PAD) * 1e12:.3f} pF")
print("retune (exact L_T / C_S for a real R_T at 2.402 GHz) if the pad or bond wire differ:")
retune = {}
for cp in (1.2e-12, 1.5e-12, 1.8e-12):
    for lb in (0.9e-9, 1.2e-9, 1.5e-9):
        l_, c_ = solve_A(yb_for_drain(R_T, c_pad=cp, l_bw=lb))
        retune[f"{cp * 1e12:.1f}pF_{lb * 1e9:.1f}nH"] = [l_ * 1e9, c_ * 1e12]
        print(f"  C_pad {cp * 1e12:.1f} pF, L_bw {lb * 1e9:.1f} nH:  L_T {l_ * 1e9:.2f} nH, C_S {c_ * 1e12:.2f} pF")


# D: plain tank, shunt L_T to VPA + 100 pF DC block straight into 50 ohm; L_T for a real drain load at F0
def z_board_D(f, L_T, R_LT=0.3, C_T=0.10e-12, C_DC=100e-12):
    return par(R_LT + 1j * w(f) * L_T, 1 / (1j * w(f) * C_T), R_ANT + 1 / (1j * w(f) * C_DC))


def solve_D(**kw):
    ls = np.linspace(0.3e-9, 4e-9, 37001)
    im = np.array([(1 / z_drain(F0, z_board_D(F0, l), **kw)).imag for l in ls])
    k = np.where(np.diff(np.sign(im)) != 0)[0]
    l = ls[k[0]] if len(k) else np.nan
    return l, (z_drain(F0, z_board_D(F0, l), **kw).real if len(k) else np.nan)


LD, RD = solve_D()
LD_s = near(LD * 1e9, STD_L)
print(f"\nD  plain tank: shunt L_T {LD * 1e9:.3f} nH to VPA + 100 pF DC block into 50 ohm -> drain sees {RD:.0f} ohm real")
zd_s = {f"{f / 1e9:.3f}": z_drain(f, z_board_D(f, LD_s * 1e-9)) for f in BAND + (2 * F0, 3 * F0)}
print(f"   with {LD_s} nH: " + "  ".join(f"{k}: {v.real:6.1f}{v.imag:+6.1f}j" for k, v in zd_s.items()))
h_D = harm("D", lambda f: z_board_D(f, LD_s * 1e-9), lambda f: R_ANT + 1 / (1j * w(f) * 100e-12), R_ANT)
print(f"   H2 {h_D[0] - h_old[0]:+.1f} dB, H3 {h_D[1] - h_old[1]:+.1f} dB against the sign-off board")
retune_D = {}
for cp in (1.2e-12, 1.5e-12, 1.8e-12):
    for lb in (0.9e-9, 1.2e-9, 1.5e-9):
        l_, r_ = solve_D(c_pad=cp, l_bw=lb)
        retune_D[f"{cp * 1e12:.1f}pF_{lb * 1e9:.1f}nH"] = [l_ * 1e9, r_]
        print(f"   C_pad {cp * 1e12:.1f} pF, L_bw {lb * 1e9:.1f} nH:  L_T {l_ * 1e9:.2f} nH -> drain {r_:.0f} ohm")
json.dump({"D_exact": [LD * 1e9, RD], "D_std": LD_s, "D_zd_std": {k: [v.real, v.imag] for k, v in zd_s.items()},
           "harm_D_rel_old_dB": [h_D[0] - h_old[0], h_D[1] - h_old[1]], "retune_D": retune_D},
          open(f"{HERE}/tank_calc_D.json", "w"), indent=1)
json.dump({"C_on_fF": C_ON * 1e15, "Z_b_signoff": [zb0.real, zb0.imag], "A_exact": [LA * 1e9, CA * 1e12],
           "B_exact": [LB * 1e9, LSB * 1e9], "A_std": [LA_s, CA_s], "B_std": [LB_s, LSB_s], "drain_Z": rows,
           "harm_rel_old_dB": {"A": [h_A[0] - h_old[0], h_A[1] - h_old[1]], "B": [h_B[0] - h_old[0], h_B[1] - h_old[1]]},
           "f_res_GHz": sens, "T_exact": [LT_ * 1e9, CT_ * 1e12], "T_std": [LT_s, CT_s], "R_T": R_T, "retune": retune}, open(f"{HERE}/tank_calc.json", "w"), indent=1)
