#!/usr/bin/env python3
"""Feedback resistors of the RF chain (RS1 .. RS6, cells RHR_W1_L*) half as long, so the chain favours the half frequency (the VCO's own) less.

The high-ohmic body of each strip ends earlier; the rest of the strip becomes ordinary P+ poly with silicide.  No wire, contact or cell moves.
    python3 chainres.py IN.gds OUT.gds [FACTOR = 0.5]"""
import sys
import klayout.db as db
CELLS = {"RHR_W1_L5p37": 5370, "RHR_W1_L5p65": 5650, "RHR_W1_L6p3": 6300, "RHR_W1_L3p71": 3710, "RHR_W1_L2p42": 2420, "RHR_W1_L4p68": 4680}


def newlen(l, f): return 10 * round(l * f / 10)


def chainres(ly, f=0.5, verbose=True):
    for n, l in CELLS.items():
        c = ly.cell(n); assert c is not None, n; k = newlen(l, f)
        users = {ly.cell(p).name for p in c.each_parent_cell()}; assert users == {"RF_CHAIN_PA"}, (n, users)
        for (la, dt), old, new in (((110, 5), (0, 0, l, 1000), (0, 0, k, 1000)), ((49, 0), (-100, -280, l + 100, 1280), (-100, -280, k + 100, 1280)),
                                   ((31, 0), (l, -180, l + 820, 1180), (k, -180, l + 820, 1180))):
            sh = c.shapes(ly.layer(la, dt)); hit = [s for s in sh.each() if s.is_box() and s.box == db.Box(*old)]
            assert len(hit) == 1, (n, la, old, len(hit)); sh.erase(hit[0]); sh.insert(db.Box(*new))
    if verbose: print("  chain feedback resistors: " + ", ".join(f"{l / 1000:g} -> {newlen(l, f) / 1000:g}" for l in CELLS.values()) + " um")


def spice(text, f=0.5):
    """the same change in the schematic of RF_CHAIN_PA"""
    import re
    m = {f"{l / 1000:g}": f"{newlen(l, f) / 1000:g}" for l in CELLS.values()}; n = 0; out = []
    for x in text.split("\n"):
        q = re.search(r"ppolyf_u_1k r_width=1u r_length=([0-9.]+)u", x)
        if q and x.startswith("XXRS"): x = x.replace(f"r_length={q.group(1)}u", f"r_length={m[q.group(1)]}u"); n += 1
        out.append(x)
    assert n == 22, n; return "\n".join(out)


if __name__ == "__main__":
    ly = db.Layout(); ly.read(sys.argv[1]); chainres(ly, float(sys.argv[3]) if len(sys.argv) > 3 else 0.5); ly.write(sys.argv[2]); print("wrote", sys.argv[2])
