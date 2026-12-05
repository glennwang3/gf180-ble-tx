#!/usr/bin/env python3
"""Pad-to-pad simulation, part 1 (user 2026-12-04: "make sure this circuit is simulated from pad to pad and ensure it
can actually output data"), transistor level, extracted (layout/trk/extract_p2p.py: every device + parasitic C):
    pins Tx / clk / reset_n / vdd / vss -> ble_tx_uart (UART receiver, PDU buffer, modulator) -> FINE_CODE -> glue_a's
    drivers -> TRKDAC -> DACR3 -> DAC_M -> VTN3 -> VTUNE          (DAC-fix layout, layout/trk/out_res3)
Only the pins are driven: vdd 3.3 V (ramped in 1 us), clk 8 MHz (the input pad's Y), reset_n low until 2 us, and on Tx
the controller's UART bytes (8N1, 1 Mbaud = clk / 8), exactly as the digital test (test_ble_tx_uart.py) sends them:
    write PDU   0x00, header0, length, AdvA (ADV_NONCONN_IND, AdvA C0:FF:EE:18:00:01, no AdvData: 9 bytes)
    pause       24 bit times (a command starts after >= 20 idle bit times)
    start       0x81                                   (channel 37 after reset)
VDD_VCO (TRKSEN's sense input) is held at the corner's channel-37 value, as in the data runs.
Then the whole packet comes out on FINE_CODE / DAC_M / VTUNE.  Checks (p2p_check.py): every FINE_CODE sample = the golden
model's code (sim/tx/model/ble_adv.py, bit-exact with the RTL), and DAC_M demodulated with the corner's RF gain gives
the packet's air bits, whose de-whitened PDU passes CRC24.  Part 2 (p2p_rf.py) puts DAC_M on the RF partition and
demodulates the ANT pin.
    python3 p2p_dig.py TAG CORNER [TSTOP_us]     env NUMT (ngspice threads, 4), TMAX (largest step, 2n)
"""
import json
import os
import re
import subprocess
import sys
sys.path.insert(0, "/foss/designs/pll_compact/sim")
sys.path.insert(0, "/foss/designs/pll_compact/sim/tx/model")
sys.path.insert(0, "/foss/designs/pll_compact/sim/lock")
from ble_adv import adv_nonconn_pdu  # noqa: E402
from moscap_series import NAME as CAPN, SUBCKT as CAPS  # noqa: E402

S = "/foss/designs/pll_compact/sim"
NET = os.environ.get("P2P_NET", "/foss/designs/pll_compact/layout/trk/out_res4/pex_p2p/P2P_PART_cpex.spice")
CKPT = float(os.environ.get("CKPT_US", "10")) * 1e-6     # p2p_part.raw every CKPT (stop / resume), so part 2 can start
                                                        # on the packet's first bits and a crash loses at most CKPT
NL = chr(10)
VDD, TBIT, T0, TRST = 3.3, 1e-6, 2.537e-6, 2.0e-6      # first UART edge off the clock grid, as the cocotb test
GAP = 24                                                # pause in bit times (test_ble_tx_uart.pause)
PDU = adv_nonconn_pdu(bytes.fromhex("C0FFEE180001"), b"")
BURSTS = [[0x00] + list(PDU), [0x81]]


def uart_schedule():
    """[(t_start, byte)] of every byte and the time the start byte's frame ends"""
    sched, t = [], T0
    for k, burst in enumerate(BURSTS):
        for b in burst:
            sched.append((t, b))
            t += 10 * TBIT
        if k < len(BURSTS) - 1:
            t += GAP * TBIT
    return sched, t


def uart_pwl(sched, tr=2e-9):
    pts, lvl = [(0.0, 0.0), (1e-6, VDD)], VDD         # idle high, rising with vdd
    for t0, b in sched:
        frame = [0] + [(b >> i) & 1 for i in range(8)] + [1]
        for i, bit in enumerate(frame):
            v = VDD * bit
            if v != lvl:
                ts = t0 + i * TBIT
                pts += [(ts, lvl), (ts + tr, v)]
                lvl = v
    return " ".join(f"{t:.6e} {v:g}" for t, v in pts)


if __name__ == "__main__":
    tag, corner = sys.argv[1], sys.argv[2]
    sched, t_end = uart_schedule()
    T = float(sys.argv[3]) * 1e-6 if len(sys.argv) > 3 else t_end + (10 + PDU[1]) * 8e-6 + 6e-6
    lib, temp = {"tt27": ("typical", 27), "ff-40": ("ff", -40), "tt50": ("typical", 50), "ss50": ("ss", 50)}[corner]
    vco = json.load(open(f"{S}/signoff/tune_{corner}.json"))["VDD_VCO"]
    d = f"{S}/signoff/p2p/{tag}"
    os.makedirs(d, exist_ok=True)
    flat = re.sub(r"\n\+", " ", open(NET).read())
    lines = [ln for ln in flat.split(NL) if not re.match(r"^[DX]\S* .* diode_(nd2ps|pd2nw)_06v0", ln)]
    nd = len(flat.split(NL)) - len(lines)
    net = NL.join(lines).replace(" cap_nmos_03v3 ", f" {CAPN} ")
    open(f"{d}/p2p_s.spice", "w", newline=NL).write(
        f"* {NET}: LibreLane antenna diodes removed ({nd}), cap_nmos_03v3 -> {CAPN}\n" + CAPS + NL + net)
    ports = re.search(r"^\.subckt P2P_PART (.*)$", net, re.M).group(1).split()
    conn = {"VSS": "0", "VDD": "vdd", "VDD_VCO": "vco", "UART_RX": "tx", "CLK_8M": "clk", "RST_N": "rstn",
            "DAC_M": "dac_m", "VTUNE": "vtune", **{f"FINE_CODE[{i}]": f"fc{i}" for i in range(8)}}
    assert set(ports) == set(conn), (ports, conn)
    libs = NL.join(f'.lib "/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {x}' for x in
                   (lib, "diode_" + lib, "res_" + lib, "mimcap_" + lib, "moscap_" + lib, "cap_mim"))
    sv = "v(dac_m) v(vtune) " + " ".join(f"v(fc{i})" for i in range(8)) + " v(tx) v(clk) v(rstn) i(vmain)"
    nck = int((T - 1e-9) / CKPT)                       # stops at CKPT, 2 CKPT, .. < T: exactly one resume per stop
    ck = (f"let tn = {CKPT:.6e}\nstop when time > $&tn\n" if nck else "")
    ckloop = (f"""repeat {nck}
  write p2p_part.tmp {sv}
  shell mv -f p2p_part.tmp p2p_part.raw
  shell echo checkpoint $&tn >> ckpt.log
  delete all
  let tn = tn + {CKPT:.6e}
  stop when time > $&tn
  resume
end
""" if nck else "")
    deck = f"""P2P part 1 {tag}: {corner}, pins Tx / clk / reset_n -> DAC_M / VTUNE, {T * 1e6:.2f} us
.include "/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice"
{libs}
.include "{d}/p2p_s.spice"
.temp {temp}
.options klu method=gear reltol=5e-4 abstol=1e-11 vntol=2e-6 itl4=100 rshunt=1e12
Vmain vdd 0 PWL(0 0 1u {VDD})
Vvco vco 0 PWL(0 0 1u {vco:.6f})
Vclk clk 0 PULSE(0 {VDD} 31n 1n 1n 61.5n 125n)
Vrst rstn 0 PWL(0 0 {TRST:.6e} 0 {TRST + 2e-9:.6e} {VDD})
Vtx tx 0 PWL({uart_pwl(sched)})
Xdut {' '.join(conn[p] for p in ports)} P2P_PART
.control
set noaskquit
set num_threads={os.environ.get("NUMT", "4")}
set filetype=binary
save {sv}
{ck}tran 1n {T * 1e9:.1f}n 0 {os.environ.get("TMAX", "2n")} uic
{ckloop}write p2p.raw {sv}
quit
.endc
.end
"""
    open(f"{d}/p2p.sp", "w", newline=NL).write(deck)
    open(f"{d}/.spiceinit", "w", newline=NL).write("set ngbehavior=hsa" + NL)
    json.dump({"corner": corner, "VDD_VCO": vco, "T0": T0, "TBIT": TBIT, "GAP": GAP, "pdu": PDU.hex(),
               "bursts": [[int(b) for b in x] for x in BURSTS], "sched": sched, "t_start_byte_end": t_end, "T": T},
              open(f"{d}/meta.json", "w"), indent=1)
    print(f"{tag}: {corner}, start byte ends at {t_end * 1e6:.3f} us, run to {T * 1e6:.2f} us, {nd} antenna diodes removed",
          flush=True)
    if not os.path.exists(f"{d}/p2p.raw"):
        subprocess.run("ngspice -b p2p.sp > log.txt 2>&1", shell=True, cwd=d)
    print(f"{tag}: done ({'raw written' if os.path.exists(f'{d}/p2p.raw') else 'NO RAW, see log.txt'})")
