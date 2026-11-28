`default_nettype none
// E03 glue B (top edge, above the feedback divider):
//  * divider clock = inverted prescaler output: the divider's modulus_33 then changes half a PRESCALED period away
//    from the prescaler's MC sampling edge (MC race found in sim/tx_tt/divtest.py; INVCLK fix)
//  * channel: cfg_divider = 17 -> N = 1201 -> 2402 MHz (BLE advertising channel 37, the ble_uart default channel)
//  * clk_fdbk pad: buf_8 of the 1 MHz feedback clock; bidirectional pad ties OE 1, IE 0, PU 0, PD 0, CS 0, SL 1 (slow),
//    PDRV 00 (4 mA)
module e03_glue_b (
    input  wire       prescaled,
    input  wire       fb_1m,
    output wire       prescaled_n,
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
    gf180mcu_fd_sc_mcu7t5v0__clkinv_2 ps_inv (.I(prescaled), .ZN(prescaled_n));
    gf180mcu_fd_sc_mcu7t5v0__buf_8 fb_buf (.I(fb_1m), .Z(fdbk_out));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_cfg0 (.Z(cfg[0]));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg1 (.ZN(cfg[1]));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg2 (.ZN(cfg[2]));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg3 (.ZN(cfg[3]));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_cfg4 (.Z(cfg[4]));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg5 (.ZN(cfg[5]));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_oe    (.Z(fdbk_oe));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_ie    (.ZN(fdbk_ie));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_pu    (.ZN(fdbk_pu));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_pd    (.ZN(fdbk_pd));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_cs    (.ZN(fdbk_cs));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_sl    (.Z(fdbk_sl));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_pdrv0 (.ZN(fdbk_pdrv0));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_pdrv1 (.ZN(fdbk_pdrv1));
endmodule
`default_nettype wire
