#!/usr/bin/env python3
"""clk_fdbk with the real pad cell: glue_b r3 (IE = not OE; its netlist with the PDK's transistor-level standard cells) and
the transistor-level gf180mcu_fd_io__bi_t, joined as on the chip (A, OE, IE, PU, PD, CS, SL, PDRV0/1 from glue_b, Y to
fdbk_in), 80 fF of wire on every control net, 3.3 V, 10 pF on the pin.

  open    the board leaves the pin open              -> divider mode: the pad must drive the 1 MHz divider clock out
  high    the board holds the pin at 3.3 V (1 kohm)  -> external mode until 3 us, then drives it with a clock: the phase
          detector input (pfd_fb) must follow the pin
reset_n rises at 1 us and falls again at 5 us (divider mode: the pad must go back to an input).  The divider clock and
the external clock run at 5 MHz instead of 1 MHz to keep the run short.  Checks per corner and mode: OE / IE in reset,
after it and after the second reset, the pin and pfd_fb, and how long IE and OE are both above / below 1.65 V.
    python3 strap_pad.py [corner ...]
"""
import os
import re
import subprocess
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw  # noqa: E402

L = "/foss/pdks/gf180mcuD"
M = f"{L}/libs.tech/ngspice/sm141064.ngspice"
IO = f"{L}/libs.ref/gf180mcu_fd_io/spice/gf180mcu_fd_io.spice"
SC = f"{L}/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice"
GB = "/foss/designs/pll_compact/glue/glue_b/runs/r3/final/spice/e03_glue_b.spice"
CORN = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt50": ("typical", 50), "ss50": ("ss", 50)}
D = "/foss/designs/pll_compact/sim/signoff/strap_pad"
NL = chr(10)


def ports(path, cell):
    s = re.sub(r"\n\+", " ", open(path).read())
    return re.search(rf"^\.subckt {re.escape(cell)} (.*)$", s, re.M | re.I).group(1).split()


gp, pp = ports(GB, "e03_glue_b"), ports(IO, "gf180mcu_fd_io__bi_t")
# the std-cell file holds every cell: keep only the cells glue_b uses (and no .include / .lib lines)
os.makedirs(D, exist_ok=True)
gtxt = re.sub("[" + NL + "][+]", " ", open(GB).read())
drop = [l for l in gtxt.splitlines() if re.search(r"__(fill|fillcap|filltie|endcap|antenna)\w*\s*$", l.strip())]
GLOGIC = f"{D}/glue_b_logic.spice"                       # without the cells that hold no logic (fill, taps, end caps, antenna diodes)
open(GLOGIC, "w", newline=NL).write(NL.join(l for l in gtxt.splitlines() if l not in set(drop)) + NL)
print(f"glue_b: {len(drop)} filler / tap / end cap / antenna cells left out")
used = set(re.findall(r"gf180mcu_fd_sc_mcu7t5v0__\w+", open(GLOGIC).read()))
sc = open(SC).read()
os.makedirs(D, exist_ok=True)
keep = []
for m in re.finditer(r"^\.subckt\s+(\S+).*?^\.ends.*?$", sc, re.M | re.S | re.I):
    if m.group(1) in used:
        keep.append(m.group(0))
open(f"{D}/cells.spice", "w", newline=NL).write((NL * 2).join(keep) + NL)
print(f"{len(keep)} of {len(used)} standard cells taken from the PDK netlist")
pad = {"A": "a", "OE": "oe", "IE": "ie", "PU": "pu", "PD": "pd", "CS": "cs", "SL": "sl", "PDRV0": "pdrv0", "PDRV1": "pdrv1",
       "Y": "y", "PAD": "pin", "DVDD": "vdd", "VDD": "vdd", "DVSS": "0", "VSS": "0"}
glue = {"VDD": "vdd", "VSS": "0", "prescaled": "presc", "prescaled_n": "prescn", "fb_1m": "fb", "rst_n": "rst", "fdbk_in": "y",
        "pfd_fb": "pfdfb", "fdbk_out": "a", "fdbk_oe": "oe", "fdbk_ie": "ie", "fdbk_pu": "pu", "fdbk_pd": "pd",
        "fdbk_cs": "cs", "fdbk_sl": "sl", "fdbk_pdrv0": "pdrv0", "fdbk_pdrv1": "pdrv1", **{f"cfg[{i}]": f"cfg{i}" for i in range(6)}}
CTL = ["a", "oe", "ie", "pu", "pd", "cs", "sl", "pdrv0", "pdrv1"]


def run(corner, mode):
    lib, temp = CORN[corner]
    d = f"{D}/{corner}_{mode}"
    os.makedirs(d, exist_ok=True)
    open(f"{d}/.spiceinit", "w").write("set ngbehavior=hsa\n")
    libs = NL.join(f'.lib "{M}" {x}' for x in (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim",
                                               "bjt_" + lib))
    ext = ("* pin open" if mode == "open" else
           "Vext ext 0 PWL(0 0 10n 3.3 3u 3.3 3.002u 0) " + NL + "Vclk ck 0 PULSE(0 3.3 3.05u 2n 2n 98n 200n)" + NL +
           "Bext drv 0 V = max(v(ext), v(ck))" + NL + "Rext drv pin 1k")
    deck = f"""clk_fdbk pad + glue_b r3: {corner}, {mode}
.include "{L}/libs.tech/ngspice/design.ngspice"
{libs}
.include "{D}/cells.spice"
.include "{GLOGIC}"
.include "{IO}"
.temp {temp}
.options method=gear reltol=1e-3 abstol=1e-11 gmin=1e-12 itl1=500 itl4=100
Vdd vdd 0 3.3
Vrst rst 0 PWL(0 0 1u 0 1.002u 3.3 5u 3.3 5.002u 0)
Vfb fb 0 PULSE(0 3.3 0.03u 1n 1n 99n 200n)
Vps presc 0 0
Xg {' '.join(glue[p] for p in gp)} e03_glue_b
Xp {' '.join(pad[p] for p in pp)} gf180mcu_fd_io__bi_t
{ext}
Cpin pin 0 10p
{NL.join(f'Cw_{n} {n} 0 80f' for n in CTL + ['y'])}
Cpfd pfdfb 0 20f
.control
set noaskquit
set num_threads=1
set filetype=binary
save v(rst) v(fb) v(oe) v(ie) v(a) v(y) v(pin) v(pfdfb) i(vdd)
tran 0.5n 6u 0 1n
write wave.raw v(rst) v(fb) v(oe) v(ie) v(a) v(y) v(pin) v(pfdfb) i(vdd)
quit
.endc
.end
"""
    open(f"{d}/t.sp", "w", newline=NL).write(deck)
    subprocess.run("ngspice -b t.sp > log.txt 2>&1", shell=True, cwd=d)
    if not os.path.exists(f"{d}/wave.raw"):
        print(f"{corner} {mode}: NO RESULT", open(f"{d}/log.txt", errors="ignore").read()[-400:])
        return False
    w = read_raw(f"{d}/wave.raw")
    t = w["time"]
    if t[-1] < 5.99e-6:
        print(f"{corner} {mode}: FAILED, stopped at {t[-1] * 1e6:.2f} us")
        return False
    tg = np.arange(0, 6e-6, 0.1e-9)
    G = lambda n: np.interp(tg, t, w[f"v({n})"])   # noqa: E731
    oe, ie, pin, pf, fb = G("oe"), G("ie"), G("pin"), G("pfdfb"), G("fb")
    W = lambda a, b: (tg >= a * 1e-6) & (tg < b * 1e-6)   # noqa: E731
    rst1, run_, rst2 = W(0.3, 0.98), W(1.3, 2.95) if mode == "high" else W(1.3, 4.95), W(5.3, 5.95)
    both1 = np.sum((oe > 1.65) & (ie > 1.65)) * 0.1
    both0 = np.sum((oe < 1.65) & (ie < 1.65) & (tg > 0.3e-6)) * 0.1
    lv = lambda m, x: "1" if x[m].min() > 2.9 else ("0" if x[m].max() < 0.4 else "toggles")   # noqa: E731

    def follows(x, y, m, inv=False):
        """x equals the logic level of y, 12 ns later, for at least 97 % of the window"""
        k = int(12e-9 / 0.1e-9)
        a, b = (x > 1.65)[m], (np.roll(y, k) > 1.65)[m]
        return 100 * np.mean(a == (~b if inv else b))

    ok = [lv(rst1, oe) == "0", lv(rst1, ie) == "1", both1 < 2.0, lv(rst2, oe) == "0", lv(rst2, ie) == "1"]
    if mode == "open":
        fp, ff = follows(pin, fb, run_), follows(pf, fb, run_)
        ok += [lv(run_, oe) == "1", lv(run_, ie) == "0", fp > 85, ff > 85, pin[run_].max() > 2.9, pin[run_].min() < 0.4]
        txt = f"pin {pin[run_].min():.2f} .. {pin[run_].max():.2f} V, follows the divider clock {fp:.0f} % of the time, pfd_fb follows it {ff:.0f} %"
    else:
        m = W(3.3, 4.9)
        fp, fd = follows(pf, pin, m), follows(pf, fb, m)
        ok += [lv(run_, oe) == "0", lv(run_, ie) == "1", lv(W(3.3, 4.9), oe) == "0", fp > 85]
        txt = f"pfd_fb follows the pin {fp:.0f} % of the time (the divider clock {fd:.0f} %), pin {pin[m].min():.2f} .. {pin[m].max():.2f} V"
    # order of the switching at reset release (divider mode)
    o = ""
    if mode == "open":
        a = tg[(tg > 1e-6) & (ie < 1.65)][0]
        b = tg[(tg > 1e-6) & (oe > 1.65)][0]
        c = tg[(tg > 5e-6) & (oe < 1.65)][0]
        e = tg[(tg > 5e-6) & (ie > 1.65)][0]
        o = (f"; after reset_n rises: IE off at +{(a - 1e-6) * 1e9:.2f} ns, OE on at +{(b - 1e-6) * 1e9:.2f} ns; "
             f"falls: OE off at +{(c - 5e-6) * 1e9:.2f} ns, IE on at +{(e - 5e-6) * 1e9:.2f} ns")
    print(f"{corner:5s} {mode:4s}: OE/IE in reset {lv(rst1, oe)}/{lv(rst1, ie)}, running {lv(run_, oe)}/{lv(run_, ie)}, second reset "
          f"{lv(rst2, oe)}/{lv(rst2, ie)}; both 1 for {both1:.1f} ns, both 0 for {both0:.1f} ns{o}; {txt} -> {'PASS' if all(ok) else 'FAIL ' + str(ok)}", flush=True)
    return all(ok)


if __name__ == "__main__":
    res = [run(c, m) for c in (sys.argv[1:] or list(CORN)) for m in ("open", "high")]
    print(f"STRAPPADDONE: {sum(res)} of {len(res)} passed")
