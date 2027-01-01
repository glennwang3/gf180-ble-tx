"""Supply current of the DAC part alone (drivers in glue_a, TRKDAC, DACR4, VTN4) with the codes of the packet (same piece as digtran.py, 5 us), so that the digital part's current of the
pad-to-pad run can be split into logic and DAC; then the frequency error if only one of them keeps the shared wiring.     python3 dacsplit.py"""
import json, os, re, subprocess, sys
import numpy as np
exec(open("/foss/designs/pll_compact/calfix6/digeval.py").read().split("PK = (t0")[0].replace("sys.argv[1] if len(sys.argv) > 1 else", "'board' if 1 else").replace("float(sys.argv[2]) if len(sys.argv) > 2 else", ""))
os.chdir(O); T0, TL, LD = t0 + 4e-6, 10e-6, 1e-6; B = S + "/bars/txH_tt27"; s = open(B + "/dac.sp").read()
j = np.searchsorted(W[:, 0], [T0 - LD, T0 + TL]); t = np.array(W[j[0]:j[1], 0]) - T0 + LD
for b in range(8):
    v = np.array(W[j[0]:j[1], FC[b]]) > 1.65; k = np.nonzero(v[1:] != v[:-1])[0]; p = [f"0 {3.3 * v[0]:g}"]
    for i_ in k: p += [f"{t[i_]:.6e} {3.3 * v[i_]:g}", f"{t[i_] + 0.3e-9:.6e} {3.3 * v[i_ + 1]:g}"]
    s = re.sub(rf"^VFC{b} fc{b} 0 PWL\(.*\)$", f"VFC{b} fc{b} 0 PWL({' '.join(p)})", s, flags=re.M)
s = re.sub(r"save v\(dac_m\) v\(vtune\)\ntran .*\nwrite dac.raw .*", f"save v(dac_m) v(vtune) i(vmain)\ntran 0.5n {(TL + LD) * 1e9:.0f}n 0 0.5n\nwrite dacsplit.raw v(dac_m) v(vtune) i(vmain)", s); open("dacsplit.sp", "w").write(s); open(".spiceinit", "w").write("set ngbehavior=hsa\nset num_threads=1\n")
if not os.path.exists("dacsplit.raw"): r = subprocess.run(["ngspice", "-b", "dacsplit.sp"], capture_output=True, text=True); open("dacsplit.log", "w").write(r.stdout + r.stderr)
h = open("dacsplit.raw", "rb").read(4000); i = h.index(b"Binary:\n") + 8; x = h[:i].decode("latin1").splitlines(); nv2 = int([y for y in x if y.startswith("No. Variables:")][0].split(":")[1]); k = x.index("Variables:"); nm = [y.split()[1].lower() for y in x[k + 1:k + 1 + nv2]]; D = np.fromfile("dacsplit.raw", "<f8", offset=i).reshape(-1, nv2)
g, itot = cur(T0, T0 + TL); td, c_ = D[:, 0], -D[:, nm.index("i(vmain)")]; q = np.concatenate([[0], np.cumsum(0.5 * (c_[1:] + c_[:-1]) * np.diff(td))]); gd = np.append(g - T0 + LD, g[-1] - T0 + LD + 0.5e-9); idac = np.diff(np.interp(gd, td, q)) / 0.5e-9; iu = itot - idac
sl = lambda y: y[:len(y) // 250 * 250].reshape(-1, 250).mean(1) * 1e6; print(f"mean current: total {itot.mean() * 1e6:.0f}, DAC {idac.mean() * 1e6:.0f}, logic {iu.mean() * 1e6:.0f} uA; sd over 125 ns slots: {sl(itot).std():.1f}, {sl(idac).std():.1f}, {sl(iu).std():.1f} uA; DAC_M {D[:, nm.index('v(dac_m)')].min():.4f} .. {D[:, nm.index('v(dac_m)')].max():.4f} V")
for c in ("ff-40", "tt27", "tt50", "ss50"):
    a = np.loadtxt(f"dn_{c}_board.txt"); H = (a[:, 1] + 1j * a[:, 2]) - (a[:, 4] + 1j * a[:, 5]); fa = a[:, 0]; v = np.loadtxt(f"{S}/lock/vcovddH_{c}.txt"); v0 = json.load(open(f"/foss/designs/pll_compact/calfix6/paper/cold/cold_{c}.json"))["VDD_VCO"]; u = 1e9 if v[0, 1] < 1e3 else 1; K = 2 * (np.interp(v0 + 0.03, v[:, 0], v[:, 1]) - np.interp(v0 - 0.03, v[:, 0], v[:, 1])) / 0.06 * u
    if np.interp(v0, v[:, 0], v[:, 1]) * u > 2e9: K /= 2
    for nm_, y in (("both", itot), ("only the DAC", idac), ("only the logic", iu)):
        N = len(y); F = np.fft.rfft(y - y.mean()); q_ = np.fft.rfftfreq(N, 0.5e-9); df = np.fft.irfft(F * (np.interp(q_, fa, H.real, right=0) + 1j * np.interp(q_, fa, H.imag, right=0)) * (1j * q_ / (1j * q_ + 12e3)) * K, N); z = df[1000:-1000]; z = z[:len(z) // 250 * 250].reshape(-1, 250).mean(1); bb = z[:len(z) // 8 * 8].reshape(-1, 8).mean(1); print(f"{c} {nm_:15s} on the shared wiring: 125 ns slots rms {z.std() / 1e3:4.0f} kHz, max {np.abs(z).max() / 1e3:5.0f}; whole bits rms {bb.std() / 1e3:3.0f} kHz")
np.savez("split.npz", t=g - T0, itot=itot, idac=idac)
