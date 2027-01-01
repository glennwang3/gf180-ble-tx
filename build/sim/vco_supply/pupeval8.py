"""Power-up runs of the submitted layout (pupQ_<c>, pup8.sh): from when the output follows the VCO, supply and frequency at the end, VCO cycles per prescaler period in the last 0.5 us.   python3 pupeval8.py [CORNER ...]     -> pupeval8.json"""
import json, os, re, subprocess, sys
import numpy as np
B = "/foss/designs/pll_compact/sim/bars/"; F = "/foss/designs/pll_compact/calfix8/"; out = {}
for c in sys.argv[1:] or ("ff-40", "tt27", "tt50", "ss50"):
    run = "pupQ_" + c; f = B + run + "/wave.raw"; h = open(f, "rb").read(20000); i = h.index(b"Binary:\n") + 8; s = h[:i].decode("latin1").splitlines(); nv = int([x for x in s if x.startswith("No. Variables:")][0].split(":")[1]); k = s.index("Variables:"); nm = [x.split()[1].lower() for x in s[k + 1:k + 1 + nv]]
    n = (os.path.getsize(f) - i) // (8 * nv); W = np.memmap(f, "<f8", "r", i, (n, nv)); t = np.array(W[:, 0]); te = float(t[-1]); m = t > te - 0.56e-6; g = lambda a: np.array(W[:, nm.index(a)])[m]; tt = t[m]
    # cycles of the VCO (phase of CORE_CLK's fundamental) between the prescaler's rising edges
    dt = 20e-12; tg = np.arange(te - 0.55e-6, te, dt); ck = np.interp(tg, tt, g("v(core_clk)") - g("v(gpre)")); X = np.fft.fft(ck - ck.mean()); fq = np.fft.fftfreq(len(ck), dt); fm = fq[1:len(fq) // 2][np.argmax(abs(X[1:len(fq) // 2]))]; X[(fq < 0.6 * fm) | (fq > 1.45 * fm)] = 0; ph = np.unwrap(np.angle(np.fft.ifft(X))) / 2 / np.pi
    ps = np.interp(tg, tt, g("v(prescaled)") - g("v(gpre)")); q = np.nonzero((ps[:-1] < 1.65) & (ps[1:] >= 1.65))[0]; x = tg[q] + (1.65 - ps[q]) / (ps[q + 1] - ps[q]) * dt; x = x[(x > te - 0.52e-6) & (x < te - 0.03e-6)]; cyc = np.diff(np.interp(x, tg, ph))
    tx = open(B + run + ".chk").read() if os.path.exists(B + run + ".chk") else ""; rows = re.findall(r"^\s*(\d+)-\s*(\d+)\s+\S+\s+([\d.]+)\s+(\S+)\s+([\d.]+) GHz\s+([\d.]+) mV\s+(.*?)\s*$", tx, re.M); no = [int(r[1]) for r in rows if r[6] != "FOLLOWS"]; fol = (max(no) if no else 0) / 1e3
    o = dict(corner=c, end_ns=te * 1e9, follows_from_us=fol, windows=len(rows), last=rows[-1][6] if rows else None, VDD_VCO=float(rows[-1][2]) if rows else None, f_end_GHz=float(rows[-1][4]) if rows else None, periods=len(cyc), cycles_min=float(cyc.min()), cycles_max=float(cyc.max()))
    dip = [float(r[2]) for r in rows if int(r[0]) > 300]; o["lowest_VDD_VCO"] = min(dip) if dip else None; o["windows_VCO_off"] = sum(r[6].startswith("VCO off") or r[3] == "nan" for r in rows if int(r[0]) > 300)
    if os.path.exists(B + run + "/result.json"): r = json.load(open(B + run + "/result.json"))["rows"][-1]; o.update(P_out_dBm=r["P_out_dBm"], presc=r["presc"], I_PA_mA=r["I_PA_mA"], I_3V3_mA=r["I_3V3_mA"])
    o["ok"] = bool(te > 2.99e-6 and o["last"] == "FOLLOWS" and len(cyc) >= 8 and np.abs(cyc - 33).max() < 0.2); out[c] = o; print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in o.items()}), flush=True)
json.dump(out, open(F + "pupeval8.json", "w"), indent=1)
