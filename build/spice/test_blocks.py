#!/usr/bin/env python3
"""Function tests of the schematic netlists in macros/, one block at a time (ngspice, typical models, 27 C, 3.3 V, no wiring parasitics).
They also show how to use a block on its own.      python3 test_blocks.py OUTPUT_DIR [TEST ...]       needs PDK_ROOT and ngspice

The numbers show that the circuit works.  They are not the speed of the chip, which depends on the wiring."""
import os
import subprocess
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "macros")
P = os.path.join(os.environ["PDK_ROOT"], "gf180mcuD")
CELLS = f'.include "{P}/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice"'
MODELS = "\n".join([f'.include "{P}/libs.tech/ngspice/design.ngspice"'] + [f'.lib "{P}/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
                   ("typical", "diode_typical", "res_typical", "mimcap_typical", "moscap_typical", "cap_mim")])
OUT = os.path.abspath(sys.argv[1])
bad = []


def run(name, body, step, stop, save, opt="method=gear reltol=1e-3"):
    """transient run; returns {vector: values}"""
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    open(d + "/.spiceinit", "w").write("set ngbehavior=hsa\nset filetype=binary\nset num_threads=1\n")
    open(d + "/t.sp", "w").write(f"{name}\n{MODELS}\n.temp 27\n.options klu {opt}\nVvdd vdd 0 3.3\n{body}\n.save {save}\n.tran {step} {stop} 0 {step}\n.end\n")
    subprocess.run("ngspice -b -r w.raw t.sp > log.txt 2>&1", shell=True, cwd=d)
    if not os.path.exists(d + "/w.raw"):
        sys.exit(f"{name}: no result, see {d}/log.txt")
    raw = open(d + "/w.raw", "rb").read(); i = raw.find(b"Binary:\n"); h = raw[:i].decode("latin1").splitlines()
    nv, np_ = (int([x for x in h if x.startswith(k)][0].split(":")[1]) for k in ("No. Variables:", "No. Points:"))
    k = h.index("Variables:"); names = [h[k + 1 + j].split()[1].lower() for j in range(nv)]
    a = np.frombuffer(raw[i + 8:i + 8 + 8 * nv * np_], "<f8").reshape(np_, nv)
    return {n: a[:, j] for j, n in enumerate(names)}


def rises(t, v, after=0.0, th=1.65):
    i = np.nonzero((v[:-1] < th) & (v[1:] >= th) & (t[1:] > after))[0]
    return t[i] + (th - v[i]) / (v[i + 1] - v[i]) * (t[i + 1] - t[i])


def report(text, ok):
    print(("PASS  " if ok else "FAIL  ") + text)
    if not ok:
        bad.append(text)


def inc(cell):
    return f'.include "{M}/E03_{cell}.spice"'


def prescaler():
    for mc, n in ((0, 32), (3.3, 33)):
        w = run(f"prescaler_{n}", f"{inc('32_33_Complete_Prescaler')}\nVck ck 0 SIN(1.65 1.65 1.2g)\nVmc mc 0 {mc}\nX1 ck mc out vdd 0 E03_32_33_Complete_Prescaler\nCl out 0 10f",
                "5p", "200n", "v(ck) v(out)")
        o, c = rises(w["time"], w["v(out)"], 30e-9), rises(w["time"], w["v(ck)"])
        k = [int(np.count_nonzero((c > a + 1e-12) & (c <= b + 1e-12))) for a, b in zip(o, o[1:])]
        report(f"prescaler, 1.2 GHz, MC = {mc} V: divides by {k}", len(k) > 3 and set(k) == {n})


def charge_pump():
    for name, up, dn, want in (("charge", 0, 0, 20), ("discharge", 3.3, 3.3, -20), ("off", 3.3, 0, 0)):
        w = run(f"pump_{name}", f"{inc('Charge_Pump_FE')}\nIb vdd ibias 20u\nVu upb 0 {up}\nVd dn 0 {dn}\nVo out 0 1.65\nX1 vdd 0 upb dn ibias out E03_Charge_Pump_FE", "1n", "20n", "i(vo)")
        i = w["i(vo)"][-1] * 1e6
        report(f"charge pump, {name}: {i:+.3f} uA at 1.65 V, for a bias current of 20 uA", abs(i - want) < 0.5)


def vco():
    ic = {"o1p": 1.65, "o1n": 1.07, "o2p": 2.0, "o2n": 0.79, "o3p": 0.17, "o3n": 2.0, "o4p": 2.0, "o4n": 0.09}
    w = run("vco", f"{inc('Differential_VCO_LC')}\nVr vring 0 2.0\nVt vtune 0 1.2\nVb tail 0 1.0\nX1 vtune vring 0 vdd vdd tail rf clk E03_Differential_VCO_LC\n.ic "
            + " ".join(f"v(x1.{k})={v}" for k, v in ic.items()), "1p", "12n", "v(rf) v(clk)", "method=gear reltol=1e-4")
    t, f = w["time"], []
    for n in ("v(rf)", "v(clk)"):
        e = rises(t, w[n], 6e-9, w[n][t > 6e-9].mean()); f.append((len(e) - 1) / (e[-1] - e[0]) / 1e9)
    report(f"VCO, ring supply 2.0 V: RF_DRV1 {f[0]:.3f} GHz, CORE_CLK {f[1]:.3f} GHz (without wiring), ratio {f[0] / f[1]:.3f}", abs(f[0] / f[1] - 2) < 0.02)


def phase_detector():
    for name, dt in (("feedback late", 2e-9), ("feedback early", -2e-9)):
        w = run("pfd_" + name.split()[1], f"{inc('TS_PFD')}\nVr r 0 PULSE(0 3.3 10n 50p 50p 9.95n 20n)\nVv v 0 PULSE(0 3.3 {10e-9 + dt:.3e} 50p 50p 9.95n 20n)\n"
                "X1 r v up upb dn vdd 0 E03_TS_PFD\nCu upb 0 5f\nCd dn 0 5f", "10p", "160n", "v(upb) v(dn)")
        t = w["time"]; m = t > 60e-9; dtm = np.diff(t[m])
        up, dn = (float(np.sum(x[m][1:] * dtm)) / 5e-9 for x in ((w["v(upb)"] < 1.65), (w["v(dn)"] > 1.65)))
        report(f"phase detector, {name} by 2 ns: UPB low {up:.2f} ns, DN high {dn:.2f} ns per period", abs(up - dn - dt * 1e9) < 0.2)


def divider():
    ch = 17
    w = run("divider", f"{CELLS}\n{inc('ble_feedback_divider')}\nVr rst 0 PWL(0 0 20n 0 20.1n 3.3)\nVck ck 0 PULSE(0 3.3 1n 0.2n 0.2n 4.8n 10n)\n" +
            "\n".join(f"Vc{i} c{i} 0 {3.3 * (ch >> i & 1)}" for i in range(6)) +
            "\nX1 vdd 0 c0 c3 c4 c5 fb ck mc c1 c2 rst E03_ble_feedback_divider\nCf fb 0 10f\nCm mc 0 10f", "0.1n", "1300n", "v(ck) v(fb) v(mc)")
    t = w["time"]; e, c = rises(t, w["v(fb)"], 100e-9), rises(t, w["v(ck)"]); mc = np.interp(c + 5e-9, t, w["v(mc)"]) > 1.65
    n = [int(32 * np.count_nonzero((c > a) & (c <= b)) + np.count_nonzero((c > a) & (c <= b) & mc)) for a, b in zip(e, e[1:])]
    report(f"feedback divider with the prescaler, channel setting {ch}: N = {n}", len(n) > 0 and set(n) == {1184 + ch})


def glue():
    code = 100
    w = run("glue_a", f"{CELLS}\n{inc('e03_glue_a')}\nVr rst 0 PWL(0 0 20n 0 20.1n 3.3)\nVck ck 0 PULSE(0 3.3 1n 0.2n 0.2n 4.8n 10n)\n" + "\n".join(f"Vf{i} f{i} 0 {3.3 * (code >> i & 1)}" for i in range(8)) +
            "\nX1 vdd 0 ck f0 f1 f2 f3 f4 f5 f6 f7 ref rst ckpd ckpu d0 d1 d2 d3 d4 d5 d6 d7 dt rpd rpu tpd tpu E03_e03_glue_a", "0.1n", "400n",
            "v(ck) v(ref) " + " ".join(f"v(d{i})" for i in range(8)))
    e, c = rises(w["time"], w["v(ref)"], 40e-9), rises(w["time"], w["v(ck)"])
    n = [int(np.count_nonzero((c > a) & (c <= b))) for a, b in zip(e, e[1:])]; d = sum(int(w[f"v(d{i})"][-1] > 1.65) << i for i in range(8))
    report(f"glue_a: reference = clock / {n}; code {code} gives the ladder {d} (127 - code)", set(n) == {8} and d == 127 - code)
    for pin in (0, 3.3):
        w = run(f"glue_b_{pin:g}V", f"{CELLS}\n{inc('e03_glue_b')}\nVr rst 0 PWL(0 0 20n 0 20.1n 3.3)\nVp pin 0 {pin}\nVfb fb 0 PULSE(0 3.3 5n 0.2n 0.2n 9.8n 20n)\nVps ps 0 0\n"
                "X1 vdd 0 c0 c1 c2 c3 c4 c5 fb cs ie pin oe o pd p0 p1 pu sl ps psn pf rst E03_e03_glue_b", "0.1n", "100n", "v(pf) v(oe) v(ie) " + " ".join(f"v(c{i})" for i in range(6)))
        oe, ie = (int(w[f"v({x})"][-1] > 1.65) for x in ("oe", "ie")); ch = sum(int(w[f"v(c{i})"][-1] > 1.65) << i for i in range(6))
        div = len(rises(w["time"], w["v(pf)"], 30e-9)) >= 3
        report(f"glue_b, clk_fdbk at {pin} V when reset ends: feedback from the {'divider' if div else 'pin'}, OE {oe}, IE {ie}, channel setting {ch}", ch == 17 and div == (pin == 0) and oe == div and ie == (not div))


TESTS = {f.__name__: f for f in (prescaler, charge_pump, vco, phase_detector, divider, glue)}
for n in sys.argv[2:] or TESTS:
    TESTS[n]()
print("RESULT", "FAILED: " + "; ".join(bad) if bad else "all passed")
sys.exit(bool(bad))
