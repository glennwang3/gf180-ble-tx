`default_nettype none
// E03 glue B (top edge, above the feedback divider):
//  * divider clock = inverted prescaler output: the divider's modulus_33 then changes half a PRESCALED period away
//    from the prescaler's MC sampling edge (MC race found in sim/tx_tt/divtest.py; INVCLK fix)
//  * channel: cfg_divider = 17 -> N = 1201 -> 2402 MHz (BLE advertising channel 37, the ble_uart default channel)
//  * PFD feedback select, strapped at reset (user, 2026-11-29: the clk_fdbk pad can drive the PFD feedback directly):
//      while rst_n is low the clk_fdbk pad is an input (OE 0, IE 1, weak pull-down PD 1, Schmitt CS 1) and a latch
//      follows its level; when rst_n rises the latch holds it:
//        pin low / open -> ext = 0: pfd_fb = fb_1m (on-chip divider); the pad drives the 1 MHz divider clock out
//                          (OE 1, IE 0, buf_8 on A)
//        pin high       -> ext = 1: pfd_fb = fdbk_in (pad Y = the pin); the pad stays an input (OE 0, IE 1)
//    IE = not OE (2026-11-30).  pad ties: PU 0, PD 1 (only active while OE 0), CS 1 (Schmitt), SL 1 (slow), PDRV 00 (4 mA)
module e03_glue_b (
    input  wire       prescaled,
    input  wire       fb_1m,
    input  wire       rst_n,
    input  wire       fdbk_in,
    output wire       prescaled_n,
    output wire       pfd_fb,
    output wire [5:0] cfg,
    output wire       fdbk_out,
    output wire       fdbk_oe,
    output wire       fdbk_ie,
    output wire       fdbk_pu,
    output wire       fdbk_pd,
    output wire       fdbk_cs,
    output wire       fdbk_sl,
    output wire       fdbk_pdrv0,
    output wire       fdbk_pdrv1
);
    wire rst_b, ext;
    gf180mcu_fd_sc_mcu7t5v0__clkinv_2 ps_inv (.I(prescaled), .ZN(prescaled_n));
    gf180mcu_fd_sc_mcu7t5v0__buf_8 fb_buf (.I(fb_1m), .Z(fdbk_out));
    // strap: transparent while rst_n is low, holds the pin level from the rising edge of rst_n
    gf180mcu_fd_sc_mcu7t5v0__inv_1 st_inv (.I(rst_n), .ZN(rst_b));
    gf180mcu_fd_sc_mcu7t5v0__latq_1 st_lat (.D(fdbk_in), .E(rst_b), .Q(ext));
    // pad output enable: only out of reset and in the on-chip (divider) mode
    gf180mcu_fd_sc_mcu7t5v0__nor2_1 st_oe (.A1(rst_b), .A2(ext), .ZN(fdbk_oe));
    // PFD feedback: divider (ext 0) or the pin (ext 1)
    gf180mcu_fd_sc_mcu7t5v0__mux2_2 st_mux (.I0(fb_1m), .I1(fdbk_in), .S(ext), .Z(pfd_fb));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_cfg0 (.Z(cfg[0]));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg1 (.ZN(cfg[1]));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg2 (.ZN(cfg[2]));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg3 (.ZN(cfg[3]));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_cfg4 (.Z(cfg[4]));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg5 (.ZN(cfg[5]));
    // pad input enable = not OE: the pad's IE = OE = 1 is "Disallowed" (GF180MCU I/O documentation, bi_t).  Off only while
    // the pad drives the divider clock out; the strap latch is closed by then (rst_b falls before OE rises)
    gf180mcu_fd_sc_mcu7t5v0__inv_2 st_ie  (.I(fdbk_oe), .ZN(fdbk_ie));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_pu    (.ZN(fdbk_pu));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_pd    (.Z(fdbk_pd));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_cs    (.Z(fdbk_cs));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_sl    (.Z(fdbk_sl));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_pdrv0 (.ZN(fdbk_pdrv0));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_pdrv1 (.ZN(fdbk_pdrv1));
endmodule
`default_nettype wire
