#!/usr/bin/env python3
"""The PDK's voltage-dependent MOS capacitor (cap_nmos_03v3) for long transient runs, used by mosq.py and bars/bars3.py.
    PDK:   C(V) = corner * area * (0.002003 + 0.00198 * tanh(6.25 * V - 3.9375))      [F/m2]
Its own C= form stops with "timestep too small" at the loop runs' 0.5 ns steps.

Here: a fixed capacitor C0 = corner * area * 0.003983 (the inversion value) from 1 to x, in series with a voltage source
from x to 2 of  V - Q(V) / C0,  with V = v(1,2), dQ/dV = C(V) and Q(0) = 0:
    Q(V) / C0 = (0.002003 * V + 0.0003168 * (|u| + ln(1 + exp(-2 |u|)) - K0)) / 0.003983,   u = 6.25 V - 3.9375
    (|u| + ln(1 + exp(-2 |u|)) = ln(2 cosh u), without its overflow;  K0 = ln(2 cosh 3.9375))
The voltage across C0 is then Q(V) / C0, so its current is dQ/dt: one ordinary capacitor carries all of it.

Versions that must NOT be used (both with ngspice's  C1 1 2 Q='...'):
  1. ln(cosh u): overflows when a solver step tries extreme voltages (power-up trial, 1.2 ns, about -413 V).
  2. |u| + ln(1 + exp(-2 |u|)) without K0: no overflow, but two more problems that version 1 has as well:
     - Q(0) is not 0.  ngspice turns Q= into a current source into a 1 H inductor and a copied voltage, all starting at 0,
       so with uic the first step pushes Q(0) into the circuit: a node with the loop's C2 jumps from 0 to -0.557 V.
     - the lock trial (version 1) needed steps so small that it did 0.84 us in 3 h (a fixed-capacitor run: 25 us in 9 min).
       The cause was not shown.
test_mosq.py checks all of this."""
import math

K0 = math.log(2 * math.cosh(3.9375))
NAME = "cap_nmos_s"
U = "abs(6.25*v(1,2)-3.9375)"
SHAPE = f"(0.00198*v(1,2)-0.0003168*({U}+ln(1+exp(-2*{U}))-{K0:.12f}))/0.003983"
SUBCKT = (f".subckt {NAME} 1 2 c_length=1u c_width=1u\n"
          "C1 1 x {cap_nmos_03v3_corner*c_length*c_width*0.003983}\n"
          f"B1 x 2 V = {SHAPE}\n"
          f".ends {NAME}\n")

if __name__ == "__main__":
    print(SUBCKT)
