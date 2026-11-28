#!/usr/bin/env python3
"""
Compact floorplan C2 (2026-11-26): same cells, same devices, new placement.

  tx (ble_tx_uart)  |  PLL_LF_L10, mirrored (VCTRL riser on its EAST edge)  |  VCO_REG_L rotated 270 deg
                    |  band above the filter: TS_PFD + charge pump          |  RF group above the regulator:
                    |                                                       |    VCO (origin), prescaler on top,
                    |                                                       |    RF chain on the VCO's west side,
                    |                                                       |    flipped to run UP from RF_DRV1,
                    |                                                       |    divider above the prescaler,
                    |                                                       |    bias above the chain

Critical links kept short: CORE_CLK (VCO buffer -> prescaler), RF_DRV1 (doubler -> chain), VDD_VCO (regulator VOUT,
top-right of the rotated regulator -> VCO east side), VCTRL (regulator track <-> filter riser jumper), MC.

mv(block, x, y) maps a point given in the OLD top frame (PLL_TSPFD_C1 coordinates, build_top PLACE) of that block to
the C2 frame, so every pin coordinate of the old flow can be reused.
"""
import os
import klayout.db as db

PINS8 = os.environ.get("PINS8", "1") != "0"
import lm  # noqa: E402
# 5LM (lm.LM5, default; 2026-11-28): the regulator cell is 23.3 um taller (own MIM band, lm5/VCO_REG_L.gds, local bbox
# -1.32,1.60 .. 136.2,125.58), so in the rotated placement it is 23.3 um wider; its right edge stays aligned with the
# divider (VDD_VCO stays short) and the filter / tx move west.  The tx - filter channel widens 5 -> 14 um: it carries the
# tx fine_code[7:0] / rst_n routes (tx bottom / east-edge pins) up to the glue / DAC cells (M4 / M5 only in 5LM).
REG_TOP = 125.58 if lm.LM5 else 101.28            # regulator cell top (local y)
REG_BOT = 1.60 if lm.LM5 else 0.60

U = 1000


def T(rot, mir, dx, dy):
    return db.DCplxTrans(1.0, rot * 90.0, mir, dx, dy)


# ---- old placement (PLL_TSPFD_C1 = PFD_VARIANT=ts LF_VARIANT=c10) ------------------------------------------------
OLD = {
    "vco": T(0, False, 0.0, 0.0),
    "prescaler": T(0, True, -27.28, 41.76),
    "divider": T(2, True, 73.84, 6.06),
    "pump": T(0, False, 99.3, 30.27),
    "reg": T(0, False, 13.32, -101.27),
    "lf": T(0, False, 176.7, -100.67),
    "chain": T(3, True, -28.6, 6.43),
    "bias": T(0, False, 108.0, 3.2),
    "tx": T(0, False, -340.0, -95.0),
    "tspfd": T(0, False, 76.0, 98.5),
}

# ---- C2 geometry -------------------------------------------------------------------------------------------------
# local bboxes (cell frame): REG (-1.32,0.6 .. 136.2,101.28), LF10 (-24.3,0 .. 189.26,198.135)
DIV_LEFT, DIV_BOT = -26.0, 45.40     # divider: 2 um right of the chain, 2 um above the prescaler
R_RIGHT = DIV_LEFT + 63.04           # regulator right edge = divider right edge (rotated divider is 63.04 wide)
REG_W, REG_H = REG_TOP - REG_BOT, 137.52    # rotated regulator
Y0 = -11.66 - REG_H                  # regulator top 2 um below the VCO bottom (-9.66)
REG_LEFT = R_RIGHT - REG_W
LF_GAP = 2.88                        # as before (filter riser <-> regulator)
LF_E = REG_LEFT - LF_GAP             # filter east edge
LF_W = LF_E - 213.56                 # filter west edge
TX_GAP = 14.0 if lm.LM5 else 5.0
TX_R = LF_W - TX_GAP

NEW = {
    "vco": OLD["vco"],
    "prescaler": OLD["prescaler"],
    # chain flipped about the RF_DRV1 pin row (y 5.5): the RF input stays level with the doubler output, the chain
    # (and the PA at its far end) now runs upward instead of down into the regulator
    "chain": T(0, True, 0.0, 11.0) * OLD["chain"],
    "reg": T(3, False, R_RIGHT - REG_TOP, Y0 + 136.2),
    "lf": T(2, True, LF_E - 24.3, Y0),
    "tx": T(0, False, TX_R - 270.0, Y0),
}

# placed later in this file (depend on pin positions): divider, tspfd, pump, bias
_DIV = None


def place_rest():
    # divider above the prescaler, rotated (R90 + mirror) so its modulus_33 edge (old west edge) faces down to the
    # prescaler with the modulus_33 pin at its left end (next to the channel west of the prescaler)
    rot = T(2, True, 0, 0) * T(1, False, 0, 0) * OLD["divider"]
    b = _bbox_local("divider", rot)
    NEW["divider"] = T(0, False, DIV_LEFT - b.left, DIV_BOT - b.bottom) * rot
    # TS_PFD + charge pump in the band above the loop filter, next to the filter's east edge
    band_y = Y0 + 198.135 + (5.0 if lm.LM5 else 2.0)    # 5LM: TS_PFD routes on M4 / M5 itself, its ports are reached
                                                        # from below: >= 2 grid tracks above the filter's top plates
    NEW["pump"] = T(0, False, 0, 0) * OLD["pump"]
    bp = _bbox_local("pump", OLD["pump"])
    NEW["pump"] = T(0, False, (LF_E - 1.5) - bp.right, band_y + 1.0 - bp.bottom) * OLD["pump"]
    # TS_PFD mirrored in x: its boundary ports (bottom edge, left part) end up at its east end, next to the pump
    rt = T(2, True, 0, 0) * OLD["tspfd"]
    bt = _bbox_local("tspfd", rt)
    NEW["tspfd"] = T(0, False, (LF_E - 1.5 - 9.42 - 3.0) - bt.right, band_y + 1.0 - bt.bottom) * rt
    # bias above the RF chain
    bb = _bbox_local("bias", OLD["bias"])
    # PINS8 (8-pin final integration): 7 um further west, so ANT and vss run straight up from the PA to the top edge
    # between the bias block (east edge -35.3) and the divider (west edge -26.0)
    gap = 9.3 if PINS8 else 2.3
    NEW["bias"] = T(0, False, (DIV_LEFT - gap) - bb.right, 76.3 - bb.bottom) * OLD["bias"]


# old-frame bboxes of the blocks (from PLL_TSPFD_C1)
OLD_BOX = {
    "vco": db.DBox(-25.56, -9.66, 8.58, 19.55), "prescaler": db.DBox(-13.38, 21.62, 19.82, 43.36),
    "divider": db.DBox(22.00, 6.06, 73.84, 69.10), "pump": db.DBox(94.74, 24.61, 104.16, 35.37),
    "reg": db.DBox(12.00, REG_BOT - 101.27, 149.52, REG_TOP - 101.27), "lf": db.DBox(152.40, -100.67, 365.96, 97.47),
    "chain": db.DBox(-60.60, -63.25, -28.00, 11.62), "bias": db.DBox(107.78, 4.00, 148.00, 64.75),
    "tx": db.DBox(-340.0, -95.0, -70.0, 205.0), "tspfd": db.DBox(75.96, 72.00, 156.33, 104.70),
}


def _bbox_local(block, trans):
    """bbox of the block under 'trans' given in the OLD-frame-composed form (trans * OLD^-1 applied to the old box)"""
    return (trans * OLD[block].inverted()) * OLD_BOX[block]


place_rest()


def mv(block, x, y):
    """old top-frame point of 'block' -> C2 frame (rounded to 5 nm)"""
    p = NEW[block] * OLD[block].inverted() * db.DPoint(x, y)
    return round(p.x / 0.005) * 0.005, round(p.y / 0.005) * 0.005


def box(block):
    return NEW[block] * OLD[block].inverted() * OLD_BOX[block]


def place_tuple(block):
    """(rot, mirror, dx, dy) of the C2 cell transform (cell frame -> C2), for build_top.PLACE"""
    # cell frame -> old top = OLD[block] ; cell -> new = NEW[block] * OLD^-1 * OLD = NEW[block]
    t = NEW[block]
    return int(round(t.angle / 90.0)) % 4, t.is_mirror(), round(t.disp.x, 3), round(t.disp.y, 3)


if __name__ == "__main__":
    allb = None
    for k in NEW:
        b = box(k)
        print(f"{k:10s} {b.left:9.2f},{b.bottom:9.2f} .. {b.right:9.2f},{b.top:9.2f}  {place_tuple(k)}")
        allb = b if allb is None else allb + b
    ks = list(NEW)
    for i, a in enumerate(ks):
        for c in ks[i + 1:]:
            if (box(a) & box(c)).area() > 0 if not (box(a) & box(c)).empty() else False:
                print("OVERLAP", a, c, box(a) & box(c))
    print(f"TOTAL {allb.left:.2f},{allb.bottom:.2f} .. {allb.right:.2f},{allb.top:.2f} = {allb.width():.1f} x {allb.height():.1f}"
          f" = {allb.area()/1e3:.1f}k um2 (old 706.0 x 305.7 = 215.8k)")
