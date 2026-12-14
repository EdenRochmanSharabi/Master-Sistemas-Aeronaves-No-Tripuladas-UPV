function print_vertical_summary(ac, P, C, R, m_cru, v_at, v_app, r_zukko, d_total)
% Prints the key figures of the vertical profile: aircraft, crossover
% altitudes, MRC/LRC, TOC/TOD, fuel and time, approach speeds.
% Input:  ac = BADA aircraft; P = profile parameters (see build_profile);
%         C = cruise speeds (see cruise_speeds); R = profile results (see
%         build_profile); m_cru = cruise mass (kg); v_at, v_app = Vat, Vapp (kt);
%         r_zukko, d_total = route distance of ZUKKO and of the threshold (NM)
% Output: none; prints to the console
C0 = constants();
O = ops_limits();
FINAL_APP_CAT_D = [O.final_app_cat_d_min_kt O.final_app_cat_d_max_kt];
hcross_mo = CrossOverAltitude(ac.envelope.Vmo, ac.envelope.Mmo, P.h_cruise);
fprintf('B738  TOW %.0f kg (SimBrief)  V2 %d kt  hmax %.0f ft  Vmo/Mmo %g/%g\n', ...
    P.m_tow, P.v2, ac.envelope.hmax, ac.envelope.Vmo, ac.envelope.Mmo);
fprintf('Crossover: ascenso %.0f/M%.2f -> %.0f ft | descenso %.0f/M%.2f -> %.0f ft | Vmo/Mmo -> %.0f ft\n', ...
    P.cas_clb, P.M_clb, P.hcross_clb, P.cas_des, P.M_des, P.hcross_des, hcross_mo);
fprintf('MRC a %.0f ft y %.0f kg: M%.3f (%.0f kt IAS, %.0f kt TAS) | LRC: M%.3f (%.0f kt IAS)\n', ...
    P.h_cruise, m_cru, C.M_mrc, C.cas_mrc, C.tas_mrc, C.M_lrc, C.cas_lrc);
fprintf('TOC a %.1f NM | TOD a %.1f NM (%.1f NM antes de ZUKKO, %.1f NM del umbral) | ruta %.1f NM\n', ...
    R.r_toc, R.r_tod, r_zukko - R.r_tod, d_total - R.r_tod, d_total);
fprintf(['Combustible: ascenso %.0f + crucero %.0f + descenso %.0f = %.0f kg | ' ...
         'tiempo %.2f h | masa aterrizaje %.0f kg\n'], ...
    R.fuel_climb, R.fuel_cruise, R.fuel_descent, R.fuel_total, R.t_total/C0.S_PER_H, R.m_ldg);
in_final_D = v_app >= FINAL_APP_CAT_D(1) && v_app <= FINAL_APP_CAT_D(2);
fprintf('Vstall(LD) %.1f kt  m_ref %.0f kg  Vat %d kt (masa real)  Vapp %d kt (final cat. D %d-%d: %d)\n', ...
    ac.aero.landing.Vstall, ac.mass.m_ref, v_at, v_app, FINAL_APP_CAT_D, in_final_D);
end
