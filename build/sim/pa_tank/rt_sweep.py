# Lower drain-load variants of the tuned tank (tank_calc.py, A topology): exact L_T / C_S for a real R_T,
# and the drain impedance of standard 0402 part pairs. Analytic, no ngspice.
import contextlib, io, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import tank_calc as t
print("R_T  exact L_T nH / C_S pF")
for r in (224, 215, 210, 205, 200, 195, 190, 180):
    l, c = t.solve_A(t.yb_for_drain(r))
    print(f"{r:4d}  {l*1e9:.3f} / {c*1e12:.3f}")
print("standard pairs: drain Z at 2.402 / 2.441 / 2.480 GHz, |Z| at 2.402, resonance GHz")
for L in (1.2, 1.3, 1.5):
    for C in (1.2, 1.3, 1.5, 1.6, 1.8, 2.0):
        zs = [t.z_drain(f, t.z_board_A(f, L*1e-9, C*1e-12)) for f in t.BAND]
        fr = np.linspace(2.0e9, 2.9e9, 9001)
        ph = np.angle([t.z_drain(f, t.z_board_A(f, L*1e-9, C*1e-12)) for f in fr])
        i = np.where(np.diff(np.sign(ph)) < 0)[0]
        fres = fr[i[0]] / 1e9 if len(i) else float("nan")
        print(f"L {L} nH C {C} pF: " + "  ".join(f"{z.real:6.1f}{z.imag:+7.1f}j" for z in zs) + f"   |Z| {abs(zs[0]):5.1f}  res {fres:.3f}")
