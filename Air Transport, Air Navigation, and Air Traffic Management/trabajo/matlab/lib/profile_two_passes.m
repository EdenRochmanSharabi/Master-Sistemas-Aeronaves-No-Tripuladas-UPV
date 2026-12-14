function [legs, tr, R, P, C, v_at, v_app, m_cru] = profile_two_passes(ac, P, des0, flapFix, fafFix, m_cru, m_ldg)
% Whole vertical profile (build_profile) with the MRC at the mean cruise mass
% and the approach speeds at the landing mass: two passes, each one refining
% both masses. The same method for every approach branch of the route.
% Approach speeds: the fix before flapFix is crossed at the clean minimum
% Vmin,CR + 10 kt (BADA 3.5); the leg to flapFix decelerates to the flap 15
% speed, min(Vmin,CR + 10, VFE flap 15), with flap 5 when that is lower.
% Input:  ac = BADA aircraft; P = parameters of build_profile without des and
%         M_cruise; des0 = descent schedule (build_profile), last row = threshold;
%         flapFix = fix where flap 15 is selected; fafFix = fix flown at Vapp;
%         m_cru, m_ldg = first guesses of the mean cruise and landing masses (kg)
% Output: legs, tr, R = build_profile of the second pass; P = with des and
%         M_cruise; C = cruise_speeds at m_cru; v_at, v_app (kt); m_cru (kg)
K = constants();
O = ops_limits();
VAPP_ADD_KT = 5;   % Vapp = Vat + 5 kt
N_PASSES = 2;
iF = find(strcmp(des0(:,1), flapFix));
assert(des0{iF,3} <= K.H_MAX_AP_FT, 'profile_two_passes: flap 15 at %g ft, above Hmax,AP', des0{iF,3});
for pass = 1:N_PASSES
    v_at = round(K.CVMIN*ac.aero.landing.Vstall*sqrt(m_ldg/ac.mass.m_ref));   % kt, BADA Vstall(LD), mass-corrected
    v_app = v_at + VAPP_ADD_KT;
    v_clean = round(K.CVMIN*ac.aero.cruise.Vstall*sqrt(m_ldg/ac.mass.m_ref)) + ...
        K.VMIN_CONFIG_MARGIN_KT;   % kt, Vmin,CR + 10
    v_flap = min(v_clean, O.vfe_flap15_kt);
    P.des = des0;
    P.des{iF-1,4} = v_clean;
    P.des{iF-1,7} = sprintf('%s; cruce a Vmin,CR + %g = %g kt (mínima limpia BADA)', ...
        des0{iF-1,7}, K.VMIN_CONFIG_MARGIN_KT, v_clean);
    P.des{iF,4} = v_flap;
    P.des{iF,5} = 'descent';
    cfg = 'limpio';
    if v_flap < v_clean
        P.des{iF,5} = 'flap5';
        cfg = sprintf('flap 5 desde Vmin,CR + %g', K.VMIN_CONFIG_MARGIN_KT);
    end
    P.des{iF,7} = sprintf(['%s; %s, decelerando %g → %g kt (flap 15 en %s a la menor de ' ...
        'Vmin,CR + %g y VFE = %g kt)'], des0{iF,7}, cfg, v_clean, v_flap, flapFix, ...
        K.VMIN_CONFIG_MARGIN_KT, O.vfe_flap15_kt);
    P.des{strcmp(P.des(:,1), fafFix),4} = v_app;
    P.des{end,4} = v_at;
    C = cruise_speeds(ac, P.h_cruise, m_cru);
    P.M_cruise = C.M_mrc;
    [legs, tr, R] = build_profile(ac, P);
    m_cru = (R.m_toc + R.m_tod)/2;
    m_ldg = R.m_ldg;
end
end
