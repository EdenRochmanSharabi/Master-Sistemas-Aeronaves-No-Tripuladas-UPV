function [legs, tr, R, P, C, v_at, v_app, m_cru] = profile_two_passes(ac, P, des0, flapFix, fafFix, m_cru, m_ldg)
% Whole vertical profile (build_profile) with the MRC at the mean cruise mass
% and the approach speeds at the landing mass: two passes, each one refining
% both masses. The same method for every approach branch of the route.
% Input:  ac = BADA aircraft; P = parameters of build_profile without des and
%         M_cruise; des0 = descent schedule (build_profile), last row = threshold;
%         flapFix = fix whose leg is split where flap 15 is selected
%         (split_for_flaps); fafFix = fix flown at Vapp; m_cru, m_ldg = first
%         guesses of the mean cruise and landing masses (kg)
% Output: legs, tr, R = build_profile of the second pass; P = with des and
%         M_cruise; C = cruise_speeds at m_cru; v_at, v_app (kt); m_cru (kg)
K = constants();
O = ops_limits();
VAPP_ADD_KT = 5;   % Vapp = Vat + 5 kt
N_PASSES = 2;
for pass = 1:N_PASSES
    v_at = round(K.CVMIN*ac.aero.landing.Vstall*sqrt(m_ldg/ac.mass.m_ref));   % kt, BADA Vstall(LD), mass-corrected
    v_app = v_at + VAPP_ADD_KT;
    v_ap = round(K.CVMIN*ac.aero.cruise.Vstall*sqrt(m_ldg/ac.mass.m_ref)) + ...
        K.VMIN_CONFIG_MARGIN_KT;   % kt, Vmin,CR + 10
    P.des = split_for_flaps(des0, flapFix, min(v_ap, O.vfe_flap15_kt), 'flap5', K.H_MAX_AP_FT, ...
        sprintf('flap 15 a la menor de Vmin,CR + %g = %g kt (BADA) y VFE = %g kt', ...
                K.VMIN_CONFIG_MARGIN_KT, v_ap, O.vfe_flap15_kt));
    P.des{strcmp(P.des(:,1), fafFix),4} = v_app;
    P.des{end,4} = v_at;
    C = cruise_speeds(ac, P.h_cruise, m_cru);
    P.M_cruise = C.M_mrc;
    [legs, tr, R] = build_profile(ac, P);
    m_cru = (R.m_toc + R.m_tod)/2;
    m_ldg = R.m_ldg;
end
end
