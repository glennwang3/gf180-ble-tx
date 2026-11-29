#!/usr/bin/env python3
"""Summary of a lock.py run with FDBK=1 (loop partition pex_loop5s: glue_b r2 PFD feedback strap + clk_fdbk pad model).
    python3 strap_eval.py RUNDIR
Mode check: clk_fdbk_OE during / after reset, which clock the PFD's V input (PFD_FB) follows (rising-edge offsets to
the divider FB and to the pad Y), UPB / DN pulse widths per reference cycle, VCTRL / f_RF per 10 us window.
"""
import sys
import numpy as np

run = sys.argv[1]
TRAP = getattr(np, "trapezoid", None) or np.trapz


def cols(f):
    a = np.loadtxt(f"{run}/{f}")
    return a[:, 0], [a[:, k] for k in range(1, a.shape[1], 2)]


t, (vctrl, vddvco, frf, ftgt, ib, c2) = cols("out.txt")
tr, (ref, fb) = cols("ref.txt")
tp, (fdin, fdoe, fdout, pfdfb, fdpin, upb, dn, rstp) = cols("pad.txt")


def edges(tt, x, th=1.65, rising=True):
    s = (x[:-1] < th) & (x[1:] >= th) if rising else (x[:-1] >= th) & (x[1:] < th)
    i = np.nonzero(s)[0]
    return tt[i] + (th - x[i]) / (x[i + 1] - x[i]) * (tt[i + 1] - tt[i])


def offs(a, b, t0):
    """for every edge of a after t0: (a - nearest edge of b) in ns"""
    a = a[a > t0]
    if len(a) == 0 or len(b) == 0:
        return np.array([])
    j = np.searchsorted(b, a)
    c = np.stack([b[np.clip(j - 1, 0, len(b) - 1)], b[np.clip(j, 0, len(b) - 1)]])
    k = np.argmin(np.abs(c - a), axis=0)
    return (a - c[k, np.arange(len(a))]) * 1e9


trst = edges(tp, rstp)[0] if len(edges(tp, rstp)) else float("nan")
e_ref, e_fb, e_pf, e_in = edges(tr, ref), edges(tr, fb), edges(tp, pfdfb), edges(tp, fdin)
pre = tp < trst - 0.05e-6
post = tp > trst + 0.5e-6
T0 = trst + 2e-6
o_fb, o_in, o_ref = offs(e_pf, e_fb, T0), offs(e_pf, e_in, T0), offs(e_pf, e_ref, T0)
mode = "divider (on-chip)" if (len(o_fb) and np.median(np.abs(o_fb)) < 5) else \
       ("clk_fdbk pin (external)" if (len(o_in) and np.median(np.abs(o_in)) < 5) else "unclear")
print(f"{run}: reset_n rises at {trst * 1e6:.3f} us;  clk_fdbk_OE in reset {fdoe[pre].min():.2f}..{fdoe[pre].max():.2f} V, "
      f"after {fdoe[post].min():.2f}..{fdoe[post].max():.2f} V;  board pin after reset {fdpin[post].min():.2f}..{fdpin[post].max():.2f} V")
print(f"  PFD_FB rising edges after {T0 * 1e6:.1f} us: {len(o_fb)};  offset to divider FB {np.median(o_fb) if len(o_fb) else float('nan'):+.2f} ns "
      f"(max |.| {np.abs(o_fb).max() if len(o_fb) else float('nan'):.2f}), to pad Y {np.median(o_in) if len(o_in) else float('nan'):+.2f} ns, "
      f"to REF {np.median(o_ref) if len(o_ref) else float('nan'):+.1f} ns  ->  PFD feedback = {mode}")
# UPB (active low) / DN (active high) pulse widths per reference cycle, after T0
m = tp > T0
dt = np.diff(tp[m]).mean() if m.sum() > 1 else 0
w_up = TRAP((upb[m] < 1.65).astype(float), tp[m]) / max(len(e_ref[e_ref > T0]), 1) * 1e9
w_dn = TRAP((dn[m] > 1.65).astype(float), tp[m]) / max(len(e_ref[e_ref > T0]), 1) * 1e9
print(f"  mean pulse per reference cycle after {T0 * 1e6:.1f} us: UP {w_up:.1f} ns, DN {w_dn:.1f} ns")
print("  t_us  VCTRL  VDD_VCO  f_RF_GHz  err_MHz")
for a in np.arange(0, t[-1] - 1e-9, 5e-6 if t[-1] <= 40e-6 else 10e-6):
    k = (t >= a) & (t < a + (5e-6 if t[-1] <= 40e-6 else 10e-6))
    print(f"  {a * 1e6:4.0f}  {vctrl[k].mean():.3f}  {vddvco[k].mean():.4f}  {frf[k].mean() / 1e9:.6f}  "
          f"{(frf[k].mean() - ftgt[k].mean()) / 1e6:+9.3f}")
