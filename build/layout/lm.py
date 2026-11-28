"""Metal-stack switch (2026-11-28).  The Chipathon 2026 GF180 shuttle is 5LM: Metal1..Metal5 (Metal5 = 11 kA top metal),
MIM option B between Metal4 (bottom plate) and Metal5 (FuseTop + Via4 top contact).  Process: gf180mcuD
(open_pdks), KLayout DRC variant D, magic tech = stock gf180mcuD.tech + the Schottky import fixes (lm5/make_tech.py).
Every analog cell / the top level is built for that stack, results in layout/lm5/.  The earlier 6-metal flow (LM5=0)
is removed."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
if os.environ.get("LM5", "1") == "0":
    raise SystemExit("LM5=0 (6-metal stack) is removed: E03 is gf180mcuD, 5 metals")
LM5 = True
OUT = os.path.join(HERE, "lm5")
# stock gf180mcuD 5LM magic tech + the user's VCO-flow Schottky import fixes (lm5/make_tech.py)
TECH = os.path.join(HERE, "lm5", "tech", "gf180mcuD_sk.tech")
MIMDEV = "cap_mim_2f0_m4m5_noshield"
VARIANT = "D"
# the two MIM-B layers (bottom plate metal, top metal) and the via between them / below the bottom plate
MB, MTOP, VTOP, VBOT = "m4", "m5", "v4", "v3"
os.makedirs(OUT, exist_ok=True)
