"""Slot frequencies at the antenna (transistor level) next to the prediction of the supply model for the same slots of the packet.     python3 cmpant.py CORNER RUN:old|new ..."""
import json, sys
import numpy as np
args = sys.argv[1:]; c = args[0]; P = "/foss/designs/pll_compact"; src = open(P + "/calfix7/digrx7.py").read(); head, body = src.split("for c in C:")[0], None
sys.argv = ["digrx7.py"]; exec(compile(head, "digrx7", "exec"))
def model(c, v):
    v_ = np.loadtxt(f"{S}/lock/vcovddH_{c}.txt"); v0 = json.load(open(f"{P}/calfix6/paper/cold/cold_{c}.json"))["VDD_VCO"]; u = 1e9 if v_[0, 1] < 1e3 else 1; K = (np.interp(v0 + 0.03, v_[:, 0], v_[:, 1]) - np.interp(v0 - 0.03, v_[:, 0], v_[:, 1])) / 0.06 * u; K *= 2 if np.interp(v0, v_[:, 0], v_[:, 1]) * u < 2e9 else 1; df = 0
    for F_, s_ in ((F1, "Idac"), (F2, "Ilog")):
        a = np.loadtxt(f"ax_{v}_{c}_{s_}.txt" if v == "new" else f"dn_{c}_board.txt"); a[:, 1:] *= 1.0 if v == "new" else 3.22 / 3.90
        H = (a[:, 1] + 1j * a[:, 2]) - (a[:, 4] + 1j * a[:, 5]); df = df + np.fft.irfft(F_ * (np.interp(q, a[:, 0], H.real, right=0) + 1j * np.interp(q, a[:, 0], H.imag, right=0)) * K, N)      # no high-pass: VCTRL is fixed in the antenna runs
    return df
sys.path.insert(0, P + "/calfix7")
for r in args[1:]:
    run, v = r.split(":"); w = dict(np.load(f"/foss/designs/pll_compact/sim/bars/{run}/slots.npz")); cd = w["c"]; y = w["sl"]; df = model(c, v); i0 = int(round((t0 + 4e-6 - x0) / dt)); ns = len(y); sl = np.array([df[i0 + int(k * 62.5):i0 + int((k + 1) * 62.5)].mean() for k in range(ns)])
    K0 = float(w["k0"]); A = np.c_[np.ones(ns)]; e = y - K0 * cd; e = e - e[1:].mean(); p = sl - sl[1:].mean(); r_ = np.corrcoef(e[1:], p[1:])[0, 1]
    print(f"{run} ({v} wiring), {ns} slots, {K0 / 1e3:.2f} kHz per code taken from the run with ideal supplies\n   antenna (kHz): " + " ".join(f"{a / 1e3:+5.0f}" for a in e) + f"   rms {e[1:].std() / 1e3:.0f}\n   model   (kHz): " + " ".join(f"{a / 1e3:+5.0f}" for a in p) + f"   rms {p[1:].std() / 1e3:.0f}   correlation {r_:.2f}")
