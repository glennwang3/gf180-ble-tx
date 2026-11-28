"""Metal-stack switch (2026-11-28).  The Chipathon 2026 GF180 shuttle is 5LM: Metal1..Metal5 (Metal5 = 11 kA top metal),
MIM option B between Metal4 (bottom plate) and Metal5 (FuseTop + Via4 top contact).  LM5=1 (default) builds every
analog cell / the top level for that stack and writes the results to layout/lm5/; LM5=0 is the old 6LM flow
(MetalTop + Via5, MIM-B on Metal5 / MetalTop) with its outputs in layout/."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LM5 = os.environ.get("LM5", "1") != "0"
OUT = os.path.join(HERE, "lm5") if LM5 else HERE
# 5LM: stock gf180mcuD tech + the user's VCO-flow Schottky import fixes (lm5/make_tech.py), same as the 6LM tech has
TECH = (os.path.join(HERE, "lm5", "tech", "gf180mcuD_sk.tech") if LM5 else
        "/foss/designs/pll_integration_repo/build/tech/gf180mcuE.tech")
MIMDEV = "cap_mim_2f0_m4m5_noshield" if LM5 else "cap_mim_2f0_m5m6_noshield"
VARIANT = "D" if LM5 else "E"
# the two MIM-B layers (bottom plate metal, top metal) and the via between them / below the bottom plate
MB, MTOP, VTOP, VBOT = ("m4", "m5", "v4", "v3") if LM5 else ("m5", "mt", "v5", "v4")
os.makedirs(OUT, exist_ok=True)
