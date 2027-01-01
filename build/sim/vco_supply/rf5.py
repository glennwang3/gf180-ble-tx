"""The regulator as it will be drawn: MOS + MIM capacitors of the new block."""
import sys
sys.path.insert(0, "/foss/designs/pll_compact/calfix7"); import regfix as F, regn3 as R
D = {"MMIR": (5, 5, 1), "MPULL": (5, 5, 1), "MPLUS": (8, 1, 10), "MMINUS": (8, 1, 10)}; WP, HP, WC, LC, NR = 28.16, 51.4, 18.2, 6.0, 5
def caps(kb=4, ka=5, upc=26 / 6):
    L = [f"XCRM{i} REF VSS cap_mim_2f0_m4m5_noshield c_width={WP}u c_length={HP}u" for i in range(2 * kb)] + [f"XCFM{i} FB VOUT cap_mim_2f0_m4m5_noshield c_width={WP}u c_length={HP}u" for i in range(2 * ka)]
    L += [f"XCRN{i} REF VSS cap_nmos_03v3 c_width={WC}u c_length={LC}u" for i in range(int(kb * upc) * NR)] + [f"XCON{i} VOUT VSS cap_nmos_03v3 c_width={WC}u c_length={LC}u" for i in range(int(ka * upc) * NR)]; return "\n".join(L)
if __name__ == "__main__":
    F.ev("final", mods=D, add=caps(), corners=("ff-40", "tt27", "tt50", "ss50"))
    F.ev("final_3x5", mods=D, add=caps(3, 5), corners=("ff-40", "tt27", "ss50"))
    R.LIB.update({"ff50": ("ff", 50), "ss-40": ("ss", -40), "tt-40": ("typical", -40)})
    for a, b in (("ff50", "ff-40"), ("ss-40", "ss50"), ("tt-40", "tt27")): R.RV[a] = R.RV[b]; R.LK[a] = R.LK[b]; F.RING[a] = F.RING[b]
    K0 = R.K_; R.K_ = lambda c: K0({"ff50": "ff-40", "ss-40": "ss50", "tt-40": "tt27"}.get(c, c))
    F.ev("final_xc", mods=D, add=caps(), corners=("ff50", "ss-40", "tt-40"))
