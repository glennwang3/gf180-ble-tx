module e03_glue_a (clk,
    clk_pd,
    clk_pu,
    dac_dt,
    ref_1m,
    rst_n,
    rst_pd,
    rst_pu,
    tx_pd,
    tx_pu,
    dac_d,
    fine_code);
 input clk;
 output clk_pd;
 output clk_pu;
 output dac_dt;
 output ref_1m;
 input rst_n;
 output rst_pd;
 output rst_pu;
 output tx_pd;
 output tx_pu;
 output [7:0] dac_d;
 input [7:0] fine_code;

 wire _00_;
 wire _01_;
 wire _02_;
 wire _03_;
 wire c7b;
 wire \cnt[0] ;
 wire \cnt[1] ;
 wire \cnt[2] ;
 wire one;

 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA__08__CLK (.I(clk));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA__08__RN (.I(rst_n));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA__09__CLK (.I(clk));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA__09__RN (.I(rst_n));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA__10__CLK (.I(clk));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA__10__RN (.I(rst_n));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_dac_drv0_I (.I(fine_code[0]));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_dac_drv1_I (.I(fine_code[1]));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_dac_drv2_I (.I(fine_code[2]));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_dac_drv3_I (.I(fine_code[3]));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_dac_drv4_I (.I(fine_code[4]));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_dac_drv5_I (.I(fine_code[5]));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_dac_drv6_I (.I(fine_code[6]));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_dac_pre7_I (.I(fine_code[7]));
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_0_29 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_0_33 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_0_38 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_42 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_56 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_0_70 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_74 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_0_8 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_8 FILLER_1_48 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_1_72 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_2_21 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_25 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_2_28 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_32 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_37 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_8 FILLER_2_40 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_8 FILLER_2_61 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_2_69 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_2_73 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_75 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_4_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_4_24 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_4_26 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_4_6 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_4_75 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_5_10 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_16 FILLER_5_16 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_8 FILLER_5_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_5_32 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_5_36 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_5_40 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_5_42 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_5_47 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_5_53 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_5_61 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_5_66 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_5_70 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_5_74 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_0_Left_6 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_0_Right_0 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_1_Left_7 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_1_Right_1 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_2_Left_8 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_2_Right_2 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_3_Left_9 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_3_Right_3 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_4_Left_10 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_4_Right_4 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_5_Left_11 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_5_Right_5 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_0_12 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_0_13 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_1_14 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_2_15 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_3_16 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_4_17 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_5_18 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_5_19 ();
 gf180mcu_fd_sc_mcu7t5v0__clkinv_1 _04_ (.I(\cnt[0] ),
    .ZN(_00_));
 gf180mcu_fd_sc_mcu7t5v0__nand2_1 _05_ (.A1(\cnt[1] ),
    .A2(\cnt[0] ),
    .ZN(_03_));
 gf180mcu_fd_sc_mcu7t5v0__xor2_1 _06_ (.A1(\cnt[1] ),
    .A2(\cnt[0] ),
    .Z(_01_));
 gf180mcu_fd_sc_mcu7t5v0__xnor2_1 _07_ (.A1(\cnt[2] ),
    .A2(_03_),
    .ZN(_02_));
 gf180mcu_fd_sc_mcu7t5v0__dffrnq_1 _08_ (.D(_00_),
    .RN(rst_n),
    .CLK(clk),
    .Q(\cnt[0] ));
 gf180mcu_fd_sc_mcu7t5v0__dffrnq_1 _09_ (.D(_01_),
    .RN(rst_n),
    .CLK(clk),
    .Q(\cnt[1] ));
 gf180mcu_fd_sc_mcu7t5v0__dffrnq_1 _10_ (.D(_02_),
    .RN(rst_n),
    .CLK(clk),
    .Q(\cnt[2] ));
 gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv0 (.I(fine_code[0]),
    .ZN(dac_d[0]));
 gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv1 (.I(fine_code[1]),
    .ZN(dac_d[1]));
 gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv2 (.I(fine_code[2]),
    .ZN(dac_d[2]));
 gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv3 (.I(fine_code[3]),
    .ZN(dac_d[3]));
 gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv4 (.I(fine_code[4]),
    .ZN(dac_d[4]));
 gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv5 (.I(fine_code[5]),
    .ZN(dac_d[5]));
 gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv6 (.I(fine_code[6]),
    .ZN(dac_d[6]));
 gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drv7 (.I(c7b),
    .ZN(dac_d[7]));
 gf180mcu_fd_sc_mcu7t5v0__inv_4 dac_drvt (.I(one),
    .ZN(dac_dt));
 gf180mcu_fd_sc_mcu7t5v0__inv_1 dac_pre7 (.I(fine_code[7]),
    .ZN(c7b));
 gf180mcu_fd_sc_mcu7t5v0__tieh dac_tieh (.Z(one));
 gf180mcu_fd_sc_mcu7t5v0__buf_4 ref_buf (.I(\cnt[2] ),
    .Z(ref_1m));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_clk_pd (.ZN(clk_pd));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_clk_pu (.ZN(clk_pu));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_rst_pd (.ZN(rst_pd));
 gf180mcu_fd_sc_mcu7t5v0__tieh t_rst_pu (.Z(rst_pu));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_tx_pd (.ZN(tx_pd));
 gf180mcu_fd_sc_mcu7t5v0__tieh t_tx_pu (.Z(tx_pu));
endmodule
