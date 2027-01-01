"""Try changes of the regulator: noise, loop, supply rejection, DC.   import regfix; regfix.ev(name, mods, caps) ...
mods: {device prefix: (w, l, m)}   rs: {resistor prefix: (number of strips, length)}   caps: {"CC": pF, "CREF": pF, "CFF": pF, "COUT": pF added}"""
import json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/calfix7"); import regn3 as R
BASE = open(R.REG).read(); RING = {"ff-40": (22.0, 60.0), "tt27": (18.0, 68.0), "tt50": (18.0, 66.0), "ss50": (17.0, 62.0)}        # ring: white, flicker at 100 kHz (Hz/rtHz); tt27 simulated, others scaled for now
for c in RING:
    f = f"{R.S}/psrr/vconoise_{c}.json"
    if os.path.exists(f): j = json.load(open(f)); RING[c] = (j["white"] ** .5, j["flicker_100k"] ** .5)
def mk(mods={}, rs={}, caps={}, drop=(), add=""):
    L = BASE.splitlines(); out = []; seen = set()
    for l in L:
        m = re.match(r"^X(\w+?)_(\d+) (.*) ([np])fet_03v3 w=([\d.]+)u l=([\d.]+)u$", l)
        if m and m.group(1) in mods:
            if m.group(1) in seen: continue
            seen.add(m.group(1)); w, ln, n = mods[m.group(1)]; out += [f"X{m.group(1)}_{i} {m.group(3)} {m.group(4)}fet_03v3 w={w}u l={ln}u as={w * .44:.4f}p ad={w * .44:.4f}p ps={w + 1.2:.3f}u pd={w + 1.2:.3f}u" for i in range(n)]; continue
        m = re.match(r"^X(R\w+?)_(\d+) (\S+) (\S+) (\S+) ppolyf_u_1k (.*)$", l)
        if m and m.group(1) in rs:
            if m.group(1) in seen: continue
            seen.add(m.group(1)); n, ln = rs[m.group(1)]; A = m.group(3); k = [x for x in L if x.startswith(f"X{m.group(1)}_")]; Z = k[-1].split()[2]; nd = [A] + [f"{m.group(1)}q{i}" for i in range(1, n)] + [Z]; out += [f"X{m.group(1)}_{i} {nd[i]} {nd[i + 1]} VSS ppolyf_u_1k r_width=1u r_length={ln}u" for i in range(n)]; continue
        if "CC" in caps and l.startswith("XCCOMP_"):
            if "CC" not in seen: seen.add("CC"); out.append(f"CCC GATE COMP {caps['CC']}p")
            continue
        if any(l.startswith("X" + d) for d in drop): continue
        if l.startswith(".ends"):
            if caps.get("CREF"): out.append(f"CREFX REF VSS {caps['CREF']}p")
            if caps.get("CFF"): out.append(f"CFFX VOUT FB {caps['CFF']}p")
            if caps.get("COUT"): out.append(f"COUTX VOUT VSS {caps['COUT']}p")
            if caps.get("CGV"): out.append(f"CGVX GATE VIN {caps['CGV']}p")
            if add: out.append(add)
        out.append(l)
    return "\n".join(out) + "\n"
def loop(txt, c, tag):
    t = R.plain(txt, c); t = re.sub(r"^(XMMINUS_\d+ \S+) FB ", r"\1 FBG ", t, flags=re.M).replace(".ends E03_VCO_REG_L", "VBRK FBG FB DC 0 AC 1\n.ends E03_VCO_REG_L"); f = f"{R.O}/{tag}_{c}_lp"; open(f + ".inc", "w").write(t)
    open(f + ".sp", "w").write(f"""loop {c}
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{R.libs(c)}
.include "{f}.inc"
.temp {R.LIB[c][1]}
.options klu reltol=1e-4 abstol=1e-13 vntol=1e-7 itl1=500
Vin VIN 0 DC 3.3
Vct VCTRL 0 DC {R.LK[c]['VCTRL']:.4f}
XR VIN VCTRL VOUT 0 E03_VCO_REG_L
RL VOUT 0 {R.RV[c]}
CL VOUT 0 2p
.nodeset v(vout)={R.LK[c]['VDD_VCO']:.3f}
.control
set noaskquit
op
ac dec 40 1k 3g
let t = -v(xr.fb)/v(xr.fbg)
wrdata {f}.txt t
alter @v.xr.vbrk[acmag] = 0
alter Vin ac = 1
ac dec 40 100 1g
wrdata {f}_ps.txt v(vout)
alter Vin ac = 0
alter Vct ac = 1
ac dec 40 100 1g
wrdata {f}_vc.txt v(vout)
quit
.endc
.end
"""); r = subprocess.run(["ngspice", "-b", f + ".sp"], capture_output=True, text=True, cwd=R.O); open(f + ".log", "w").write(r.stdout + r.stderr); a = np.loadtxt(f + ".txt"); g, T = a[:, 0], a[:, 1] + 1j * a[:, 2]; k = np.nonzero(np.abs(T) < 1)[0]
    if len(k) == 0 or k[0] == 0: pm = fc = float("nan")
    else: k = k[0]; fc = g[k]; pm = 180 + np.degrees(np.unwrap(np.angle(T)))[k] - (360 if np.degrees(np.unwrap(np.angle(T)))[0] > 90 else 0)
    H = np.loadtxt(f + "_ps.txt"); h = np.hypot(H[:, 1], H[:, 2]); q = np.loadtxt(f + "_vc.txt"); v = np.hypot(q[:, 1], q[:, 2]); b = np.nonzero(v < v[0] / 2 ** .5)[0]; ph = np.degrees(np.angle(q[:, 1] + 1j * q[:, 2])); return dict(A0=abs(T[0]), fc=fc, pm=pm, psrr={x: float(np.interp(x, H[:, 0], h)) for x in (1e4, 1e5, 1e6, 3e6, 1e7, 3e7)}, pspk=(float(h.max()), float(H[np.argmax(h), 0])), bw=float(q[b[0], 0]) if len(b) else float("nan"), pk=float(v.max() / v[0]), ph12k=float(np.interp(12e3, q[:, 0], ph)), dcg=float(v[0]))
def ev(name, mods={}, rs={}, caps={}, drop=(), add="", corners=("ff-40", "tt27", "ss50"), full=False, contrib=None):
    t = mk(mods, rs, caps, drop, add); print(f"== {name}")
    for c in corners:
        f, n, i = R.noise(R.REG, "E03_VCO_REG_L", c, txt=t, tag=name, contrib=contrib); K = R.K_(c); at = lambda x: np.interp(x, f, n) * 1e9; L = loop(t, c, name); w, fl = RING[c]; Kn = K * n; tot = np.sqrt(Kn ** 2 + w ** 2 + fl ** 2 * (1e5 / f) ** .95); rm = lambda y, h: R.rms(f, y, 1.0, h) / 1e3
        print(f"   {c:6s} VDD_VCO {i['vout']:.4f} V, {i['iin_mA']:.2f} mA; nV/rtHz 30k {at(3e4):.0f}, 100k {at(1e5):.0f}, 300k {at(3e5):.0f}, 1M {at(1e6):.0f}, 10M {at(1e7):.0f}; bits rms regulator {rm(Kn, 12e3):.0f}, with ring {rm(tot, 12e3):.0f} ({rm(tot, 30e3):.0f}) kHz; loop {L['A0']:.0f}x, fc {L['fc'] / 1e6:.1f} MHz, PM {L['pm']:.0f} deg; VCTRL bw {L['bw'] / 1e6:.2f} MHz, peak {L['pk']:.2f}, phase at 12 kHz {L['ph12k']:.0f}; vdd -> VDD_VCO 1M {L['psrr'][1e6]:.2f}, 10M {L['psrr'][1e7]:.2f}, max {L['pspk'][0]:.2f} at {L['pspk'][1] / 1e6:.0f} MHz", flush=True)
if __name__ == "__main__":
    ev("as_built")
    ev("caps_only", caps=dict(CREF=100, CFF=50))
    ev("devices", mods={"MMIR": (5, 5, 1), "MPULL": (5, 5, 1), "MPLUS": (20, 1, 4), "MMINUS": (20, 1, 4)})
    ev("dev_caps", mods={"MMIR": (5, 5, 1), "MPULL": (5, 5, 1), "MPLUS": (20, 1, 4), "MMINUS": (20, 1, 4)}, caps=dict(CREF=100, CFF=50))
    ev("dev_caps_cc60", mods={"MMIR": (5, 5, 1), "MPULL": (5, 5, 1), "MPLUS": (20, 1, 4), "MMINUS": (20, 1, 4)}, caps=dict(CREF=100, CFF=50, CC=60))
