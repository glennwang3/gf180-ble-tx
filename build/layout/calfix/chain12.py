#!/usr/bin/env python3
"""First two stages of the RF chain as strong as the third: NFET 1 and 1.6 -> 2.5 um, PFET 2 and 3.2 -> 5 um.

Why: the Schottky diodes of the frequency doubler sit in a deep n-well on the doubler's output.  Its junction to the substrate (about 16 fF) was in no
simulation, because neither the PDK's diode model nor the extraction contains it.  It takes 3 to 4 dB off the 2.4 GHz signal, and at SS/50 the chain no
longer limited.  The first stage was so small that it mostly drove its own wiring.
The stages use the same transistor cells as stage 3, at the same places.  Only the Metal1 links to the longer gates and sources change.
    python3 chain12.py IN.gds OUT.gds"""
import sys
import klayout.db as db
CELL = "RF_CHAIN_PA"
SWAP = {"NFET_W1_L0p28_NF1_top": ("NFET_W2p5_L0p28_NF1_top", (600, 1000)), "PFET_W2_L0p28_NF1_bottom": ("PFET_W5_L0p28_NF1_bottom", (600, 7400)),
        "NFET_W1p6_L0p28_NF1_top": ("NFET_W2p5_L0p28_NF1_top", (10130, 1000)), "PFET_W3p2_L0p28_NF1_bottom": ("PFET_W5_L0p28_NF1_bottom", (10130, 7400))}
M1 = [((740, 2290, 1120, 2670), (740, 3790, 1120, 4170)), ((740, 2290, 1120, 7100), (740, 3790, 1120, 7100)),                  # stage 1: gate pad, gate link
      ((10270, 2890, 10650, 3270), (10270, 3790, 10650, 4170)), ((10270, 2890, 10650, 7100), (10270, 3790, 10650, 7100)),      # stage 2: the same
      ((9730, 250, 10110, 1150), (9730, 250, 10110, 1360))]                                                                    # stage 2: source to the ground rail
SIZES = {"XS1N_0": ("1u", "2.5u"), "XS1P_0": ("2u", "5u"), "XS2N_0": ("1.6u", "2.5u"), "XS2P_0": ("3.2u", "5u")}


def chain12(ly, verbose=True):
    c = ly.cell(CELL); assert c is not None and abs(ly.dbu - 0.001) < 1e-9
    for old, (new, at) in SWAP.items():
        o, n = ly.cell(old), ly.cell(new); assert o is not None and n is not None, (old, new)
        hit = [i for i in c.each_inst() if i.cell_index == o.cell_index()]
        assert len(hit) == 1 and hit[0].trans == db.Trans(0, False, *at), (old, [str(i.trans) for i in hit])
        assert {ly.cell(p).name for p in o.each_parent_cell()} == {CELL}, old
        t = hit[0].trans; hit[0].delete(); c.insert(db.CellInstArray(n.cell_index(), t)); ly.delete_cell(o.cell_index())
    sh = c.shapes(ly.layer(34, 0))
    for old, new in M1:
        hit = [s for s in sh.each() if s.is_box() and s.box == db.Box(*old)]; assert len(hit) == 1, (old, len(hit)); sh.erase(hit[0]); sh.insert(db.Box(*new))
    if verbose: print("  RF chain, stages 1 and 2: NFET 2.5 um, PFET 5 um")


def spice(text):
    """the same change in the schematic of RF_CHAIN_PA"""
    n = 0; out = []
    for x in text.split("\n"):
        k = x.split()
        if k and k[0] in SIZES: a, b = SIZES[k[0]]; assert x.count(f" w={a} ") == 1, x; x = x.replace(f" w={a} ", f" w={b} "); n += 1
        out.append(x)
    assert n == 4, n; return "\n".join(out)


if __name__ == "__main__":
    ly = db.Layout(); ly.read(sys.argv[1]); chain12(ly); ly.write(sys.argv[2]); print("wrote", sys.argv[2])
