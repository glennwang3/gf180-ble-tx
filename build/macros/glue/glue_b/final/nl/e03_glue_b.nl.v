module e03_glue_b (fb_1m,
    fdbk_cs,
    fdbk_ie,
    fdbk_oe,
    fdbk_out,
    fdbk_pd,
    fdbk_pdrv0,
    fdbk_pdrv1,
    fdbk_pu,
    fdbk_sl,
    prescaled,
    prescaled_n,
    cfg);
 input fb_1m;
 output fdbk_cs;
 output fdbk_ie;
 output fdbk_oe;
 output fdbk_out;
 output fdbk_pd;
 output fdbk_pdrv0;
 output fdbk_pdrv1;
 output fdbk_pu;
 output fdbk_sl;
 input prescaled;
 output prescaled_n;
 output [5:0] cfg;


 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_fb_buf_I (.I(fb_1m));
 gf180mcu_fd_sc_mcu7t5v0__antenna ANTENNA_ps_inv_I (.I(prescaled));
 gf180mcu_fd_sc_mcu7t5v0__fillcap_8 FILLER_0_11 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_0_19 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_0_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_23 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_0_25 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_0_30 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_40 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_0_46 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_0_54 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_62 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_0_70 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_64 FILLER_1_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_1_66 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_2_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_32 FILLER_2_39 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_2_6 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_71 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_1 FILLER_2_8 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_64 FILLER_3_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_3_66 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_4_14 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_8 FILLER_4_2 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_4_22 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_4_30 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_4_40 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_4_46 ();
 gf180mcu_fd_sc_mcu7t5v0__fillcap_4 FILLER_4_54 ();
 gf180mcu_fd_sc_mcu7t5v0__fill_2 FILLER_4_62 ();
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
 gf180mcu_fd_sc_mcu7t5v0__tieh t_cfg0 (.Z(cfg[0]));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg1 (.ZN(cfg[1]));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg2 (.ZN(cfg[2]));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg3 (.ZN(cfg[3]));
 gf180mcu_fd_sc_mcu7t5v0__tieh t_cfg4 (.Z(cfg[4]));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_cfg5 (.ZN(cfg[5]));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_cs (.ZN(fdbk_cs));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_ie (.ZN(fdbk_ie));
 gf180mcu_fd_sc_mcu7t5v0__tieh t_oe (.Z(fdbk_oe));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_pd (.ZN(fdbk_pd));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_pdrv0 (.ZN(fdbk_pdrv0));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_pdrv1 (.ZN(fdbk_pdrv1));
 gf180mcu_fd_sc_mcu7t5v0__tiel t_pu (.ZN(fdbk_pu));
 gf180mcu_fd_sc_mcu7t5v0__tieh t_sl (.Z(fdbk_sl));
endmodule
