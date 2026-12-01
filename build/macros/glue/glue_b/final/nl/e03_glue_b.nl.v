module e03_glue_b (fb_1m,
    fdbk_cs,
    fdbk_ie,
    fdbk_in,
    fdbk_oe,
    fdbk_out,
    fdbk_pd,
    fdbk_pdrv0,
    fdbk_pdrv1,
    fdbk_pu,
    fdbk_sl,
    pfd_fb,
    prescaled,
    prescaled_n,
    rst_n,
    cfg);
 input fb_1m;
 output fdbk_cs;
 output fdbk_ie;
 input fdbk_in;
 output fdbk_oe;
 output fdbk_out;
 output fdbk_pd;
 output fdbk_pdrv0;
 output fdbk_pdrv1;
 output fdbk_pu;
 output fdbk_sl;
 output pfd_fb;
 input prescaled;
 output prescaled_n;
 input rst_n;
 output [5:0] cfg;

 wire ext;
 wire net1;
 wire rst_b;

 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_fb_buf_I (.I(fb_1m));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_ps_inv_I (.I(prescaled));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_st_inv_I (.I(rst_n));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_st_lat_D (.I(fdbk_in));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_st_mux_I0 (.I(fb_1m));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_st_mux_I1 (.I(fdbk_in));
 gf180mcu_fd_sc_mcu7t5v0__fillcap_16 FILLER_0_15 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_0_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_31 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_0_33 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_32 FILLER_0_36 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_6 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_70 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_0_8 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_1_19 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_1_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_1_23 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_1_30 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_1_38 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_1_4 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_1_46 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_1_54 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_1_66 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_2_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_31 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_34 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_32 FILLER_2_37 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_4 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_2_69 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_71 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_3_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_3_40 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_3_46 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_3_52 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_3_58 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_3_63 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_3_67 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_3_69 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_4_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_16 FILLER_4_38 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_8 FILLER_4_54 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_4_62 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_4_66 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_4_70 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_0_Left_5 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_0_Right_0 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_1_Left_6 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_1_Right_1 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_2_Left_7 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_2_Right_2 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_3_Left_8 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_3_Right_3 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_4_Left_9 ();
 gf180mcu_fd_sc_mcu7t5v0__endcap PHY_EDGE_ROW_4_Right_4 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_0_10 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_0_11 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_1_12 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_2_13 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_3_14 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_4_15 ();
 gf180mcu_fd_sc_mcu7t5v0__filltie TAP_TAPCELL_ROW_4_16 ();
 gf180mcu_fd_sc_mcu7t5v0__buf_8 fb_buf (.I(fb_1m),
    .Z(fdbk_out));
 gf180mcu_fd_sc_mcu7t5v0__clkinv_2 ps_inv (.I(prescaled),
    .ZN(prescaled_n));
 gf180mcu_fd_sc_mcu7t5v0__inv_2 st_ie (.I(net1),
    .ZN(fdbk_ie));
 gf180mcu_fd_sc_mcu7t5v0__inv_1 st_inv (.I(rst_n),
    .ZN(rst_b));
 gf180mcu_fd_sc_mcu7t5v0__latq_1 st_lat (.D(fdbk_in),
    .E(rst_b),
    .Q(ext));
 gf180mcu_fd_sc_mcu7t5v0__mux2_2 st_mux (.I0(fb_1m),
    .I1(fdbk_in),
    .S(ext),
    .Z(pfd_fb));
 gf180mcu_fd_sc_mcu7t5v0__nor2_1 st_oe (.A1(rst_b),
    .A2(ext),
    .ZN(net1));
 gf180mcu_fd_sc_mcu7t5v0__tieh t_cfg0 (.Z(cfg[0]));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg1 (.ZN(cfg[1]));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg2 (.ZN(cfg[2]));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg3 (.ZN(cfg[3]));
 gf180mcu_fd_sc_mcu7t5v0__tieh t_cfg4 (.Z(cfg[4]));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg5 (.ZN(cfg[5]));
 gf180mcu_fd_sc_mcu7t5v0__tieh t_cs (.Z(fdbk_cs));
 gf180mcu_fd_sc_mcu7t5v0__tieh t_pd (.Z(fdbk_pd));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_pdrv0 (.ZN(fdbk_pdrv0));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_pdrv1 (.ZN(fdbk_pdrv1));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_pu (.ZN(fdbk_pu));
 gf180mcu_fd_sc_mcu7t5v0__tieh t_sl (.Z(fdbk_sl));
 gf180mcu_fd_sc_mcu7t5v0__clkbuf_4 wire1 (.I(net1),
    .Z(fdbk_oe));
endmodule
