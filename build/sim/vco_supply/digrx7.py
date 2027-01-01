"""digrx.py with the transfer of each wiring (AC of the loop partition with wiring-only ground and the pads on all six terminals; DAC current at the DAC, logic current at the logic).
   python3 digrx7.py ac   (AC runs)      python3 digrx7.py      (receiver)"""
import json, os, re, subprocess, sys
import numpy as np
P = "/foss/designs/pll_compact"; S = P + "/sim"; O = S + "/psrr"; os.chdir(O); C = ("ff-40", "tt27", "tt50", "ss50")
def ac(v, c):
    s = open(f"n7b_{v}_{c}.sp").read(); s = re.sub(r"^Vct VCTRL regg PWL\(.* ([0-9.]+)\)$", r"Vct VCTRL regg DC \1", s, flags=re.M); out = []
    for src in ("Idac", "Ilog"):
        t = re.sub(r"^(Idac|Ilog) (\S+ \S+) PWL\([^)]*\)", lambda m: f"{m.group(1)} {m.group(2)} DC 0" + (" AC 1" if m.group(1) == src else ""), s, flags=re.M); vc = json.load(open(f"{P}/calfix6/paper/cold/cold_{c}.json"))["VDD_VCO"]
        t = re.sub(r"\.control.*?\.endc", f".nodeset v(vdd_vco)={vc:.3f}\n.control\nset noaskquit\nop\nprint v(vdd_vco)\nac dec 15 1k 1g\nwrdata ax_{v}_{c}_{src}.txt v(vdd_vco) v(vcog)\nquit\n.endc", t, flags=re.S); f = f"ax_{v}_{c}_{src}.sp"; open(f, "w").write(t); r = subprocess.run(["ngspice", "-b", f], capture_output=True, text=True); op = float(re.search(r"v\(vdd_vco\) = (\S+)", r.stdout).group(1)); out.append(f"{src} op {op:.4f} V (lock {vc:.4f})")
    print(v, c, out, flush=True)
if sys.argv[1:2] == ["ac"]:
    for v in sys.argv[2].split(","):
        for c in sys.argv[3].split(","): ac(v, c)
    sys.exit()
src = open(P + "/calfix6/digrx.py").read(); A_ = []; pre, loop = src.split("for c in (\"ff-40\"")[0], None; sys.argv = ["digrx.py"]; exec(compile(pre, "digrx", "exec"))
z = np.load("split.npz"); td, c_ = None, None
h = open("dacsplit.raw", "rb").read(4000)
# DAC current for the whole packet: static part from the code (fit to the DAC run), so that it can go through its own transfer; the rest is the logic's
g2 = z["t"]; cd = np.interp(g2 + t0 + 4e-6, g, code); B = np.array([((np.round(cd).astype(int) % 256) >> b) & 1 for b in range(8)]).T.astype(float); M = np.c_[np.ones(len(g2)), B]; co = np.linalg.lstsq(M, z["idac"], rcond=None)[0]; Bp = np.array([((code % 256) >> b) & 1 for b in range(8)]).T.astype(float); idac = np.c_[np.ones(len(code)), Bp] @ co; ilog = ii - (idac - idac.mean()); F1, F2 = np.fft.rfft(idac - idac.mean()), np.fft.rfft(ilog - ilog.mean())
for c in C:
    v_ = np.loadtxt(f"{S}/lock/vcovddH_{c}.txt"); v0 = json.load(open(f"{P}/calfix6/paper/cold/cold_{c}.json"))["VDD_VCO"]; u = 1e9 if v_[0, 1] < 1e3 else 1; K = (np.interp(v0 + 0.03, v_[:, 0], v_[:, 1]) - np.interp(v0 - 0.03, v_[:, 0], v_[:, 1])) / 0.06 * u; K *= 2 if np.interp(v0, v_[:, 0], v_[:, 1]) * u < 2e9 else 1; want = KC[c] * code
    ref = demod(want, 0.65e6); best = max(((np.abs(bits(ref, st - x0 + o)[0]).min(), o) for o in np.arange(-0.5e-6, 1.6e-6, 0.125e-6))); off = st - x0 + best[1]; b0, _ = bits(ref, off); tx = b0 > 0
    for v in ("old", "new"):
        df = 0
        for F_, s_ in ((F1, "Idac"), (F2, "Ilog")):
            a = np.loadtxt(f"ax_{v}_{c}_{s_}.txt" if v == "new" else f"dn_{c}_board.txt"); a[:, 1:] *= 1.0 if v == "new" else 3.22 / 3.90      # old: dignoise.py's run (pads fed on one terminal: 3.90 ohm shared instead of 3.22)
            H = (a[:, 1] + 1j * a[:, 2]) - (a[:, 4] + 1j * a[:, 5]); df = df + np.fft.irfft(F_ * (np.interp(q, a[:, 0], H.real, right=0) + 1j * np.interp(q, a[:, 0], H.imag, right=0)) * (1j * q / (1j * q + 12e3)) * K, N)
        fd = demod(want + df, 0.65e6); b, pk = bits(fd, off); e = (fd - ref)[int(off / dt):int((off + nb * 1e-6) / dt)]; m = df[int(off / dt):int((off + nb * 1e-6) / dt)]; sl = m[:len(m) // 62 * 62].reshape(-1, 62).mean(1)
        print(f"{c:6s} {v}: wrong bits {int(((b > 0) != tx).sum())} of {nb}; smallest margin {np.where(tx, b, -b).min() / 1e3:+.0f} kHz (without disturbance {np.abs(b0).min() / 1e3:.0f}); error after the channel filter {e.std() / 1e3:.0f} kHz rms; slots {sl.std() / 1e3:.0f} kHz rms", flush=True)
