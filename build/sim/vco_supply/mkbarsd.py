"""barsv.py -> barsd.py: the same RF run, plus the supply current of the digital part (DIGI=file: PWL pairs) drawn from the chip's supply wiring: DIGN=branch (between the VDD and VSS
sub-nodes at the bias block = same shared wiring to regulator, VCO and prescaler as the digital part) or DIGN=pad (directly at the pads, i.e. separate wires)."""
p = "/foss/designs/pll_compact/sim/bars/"; s = open(p + "barsv.py").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
r('"vpre": sub("VDD", "prescaler")}', '"vpre": sub("VDD", "prescaler"), "vbias": sub("VDD", "bias")}')
r("{force}\n{kick}", "{force}\n{digi}\n{kick}")
r('deck = f"""RF_PART {tag}', '''digi = "* no digital current"
if os.environ.get("DIGI"):
    _q = open(os.environ["DIGI"]).read().split()
    _n = ("vddp", "vssp") if os.environ.get("DIGN") == "pad" else (name["vbias"], name["gbias"])
    digi = f"Idig {_n[0]} {_n[1]} PWL(" + "".join((NL + "+ " if i % 20 == 0 else " ") + x for i, x in enumerate(_q)) + ")"
deck = f"""RF_PART {tag}''')
open(p + "barsd.py", "w").write(s); print("barsd.py written")
