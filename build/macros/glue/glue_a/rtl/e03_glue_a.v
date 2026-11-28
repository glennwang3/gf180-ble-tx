`default_nettype none
// E03 glue A (top edge, above the loop filter's west end):
//  * 1 MHz PFD reference: clk (8 MHz pad) / 8, synchronous 3-bit counter, async reset from reset_n, buffered output
//  * VTUNE DAC drivers: the R-2R ladder (E03_DACR, analog) is driven by inv_4 outputs; ladder value = 127 - fine_code
//    (b7 through inv_1 + inv_4 = non-inverted, b6..b0 through one inv_4 = inverted); dac_dt = dummy inv_4 held low,
//    drives the ladder termination leg so every 2R leg has the same driver resistance
//  * pad-control ties: clk (schmitt) PU 0 / PD 0, Tx (cmos) PU 1 / PD 0, reset_n (cmos) PU 1 / PD 0
module e03_glue_a (
    input  wire       clk,
    input  wire       rst_n,
    input  wire [7:0] fine_code,
    output wire       ref_1m,
    output wire [7:0] dac_d,
    output wire       dac_dt,
    output wire       clk_pu,
    output wire       clk_pd,
    output wire       tx_pu,
    output wire       tx_pd,
    output wire       rst_pu,
    output wire       rst_pd
);
    reg [2:0] cnt;
    always @(posedge clk or negedge rst_n)
        if (!rst_n) cnt <= 3'd0;
        else        cnt <= cnt + 3'd1;
    gf180mcu_fd_sc_mcu7t5v0__buf_4 ref_buf (.I(cnt[2]), .Z(ref_1m));

    wire c7b;
    gf180mcu_fd_sc_mcu7t5v0__inv_1 dac_pre7 (.I(fine_code[7]), .ZN(c7b));
    gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv7 (.I(c7b), .ZN(dac_d[7]));
    gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv6 (.I(fine_code[6]), .ZN(dac_d[6]));
    gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv5 (.I(fine_code[5]), .ZN(dac_d[5]));
    gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv4 (.I(fine_code[4]), .ZN(dac_d[4]));
    gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv3 (.I(fine_code[3]), .ZN(dac_d[3]));
    gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv2 (.I(fine_code[2]), .ZN(dac_d[2]));
    gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv1 (.I(fine_code[1]), .ZN(dac_d[1]));
    gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv0 (.I(fine_code[0]), .ZN(dac_d[0]));
    wire one;
    gf180mcu_fd_sc_mcu7t5v0__tieh dac_tieh (.Z(one));
    gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drvt (.I(one), .ZN(dac_dt));

    gf180mcu_fd_sc_mcu7t5v0__tiel t_clk_pu (.ZN(clk_pu));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_clk_pd (.ZN(clk_pd));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_tx_pu  (.Z(tx_pu));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_tx_pd  (.ZN(tx_pd));
    gf180mcu_fd_sc_mcu7t5v0__tieh t_rst_pu (.Z(rst_pu));
    gf180mcu_fd_sc_mcu7t5v0__tiel t_rst_pd (.ZN(rst_pd));
endmodule
`default_nettype wire
