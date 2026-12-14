function [x, legs, tr] = fly_climb(ac, P, x, legs, tr, base)
% Climb C3 .. C5 from the acceleration height to the cruise altitude, driven by
% the SID limits (IAS max at fixes, IAS limit below FL100, max altitudes), the
% climb IAS, the crossover and the cruise altitude: C3 accelerations (flap 1 up
% to Vmin,CR + 10 kt, then clean), speed-limited climbs and level legs to a fix
% whose chart maximum altitude is reached; C4 constant IAS to the crossover; C5
% constant Mach. Reduced climb power (BADA 3.8) on every leg.
% Input:  ac = BADA aircraft; P = profile parameters (see build_profile);
%         x = state at the end of C2; legs, tr = legs and trace flown so far;
%         base = leg fields shared by every leg (see build_profile)
% Output: x = state at the cruise altitude; legs, tr with the climb legs appended
C = constants();
O = ops_limits();
M2FT = 1/C.FT2M;
TOL = struct('alt_ft', 1, 'cas_kt', 1, ...
             'passed_nm', 1e-3, ...   % fix passed (1.9 m)
             'limit', 1e-9);          % limit equality
k = 0;
while x.h*M2FT < P.h_cruise - TOL.alt_ft
    h = x.h*M2FT;
    cas = tas2cas(x.V, x.h)/C.KTS2MPS;
    T = climb_targets(P, x.r*C.M2NM, h, O, TOL);
    L = base;
    L.known = 'red';
    L.value = 0;
    L.phase = 'climb';
    if cas < T.cas - TOL.cas_kt
        k = k + 1;
        L.name = sprintf('C3.%d', k);
        [x, legs, tr] = fly_climb_acceleration(ac, P, x, legs, tr, L, T, cas, TOL);
    else
        [L, k] = climb_hold_leg(P, L, T, h, k, O, TOL);
        [x, legs, tr] = append_leg(ac, x, legs, tr, L);
    end
end
end

function T = climb_targets(P, r, h, O, TOL)
% Target IAS and altitude of the next climb leg at distance r (NM) and altitude
% h (ft): the fixes not yet passed (up), the fix whose IAS limit binds (iS) and
% whose max altitude binds (iH), the stop distance (stop.r) and the speed-limit
% label (lim).
up = P.sid([P.sid.d] > r + TOL.passed_nm);
cas_tgt = min([P.cas_clb, up.ias_max]);
if h < O.fl100_ft
    cas_tgt = min(cas_tgt, O.ias_below_fl100_kt);
end
h_tgt = min([P.h_cruise, up.alt_max]);
iS = find([up.ias_max] <= cas_tgt + TOL.limit, 1);
while ~isempty(iS) && iS < numel(up) && up(iS+1).ias_max == up(iS).ias_max
    iS = iS + 1;                                   % same limit on the next leg: bind at its end
end
iH = find([up.alt_max] <= h_tgt + TOL.limit, 1);
stop = struct();
rr = [];
if ~isempty(iS) && cas_tgt < P.cas_clb
    rr(end+1) = up(iS).d;
end
if ~isempty(iH) && h_tgt < P.h_cruise
    rr(end+1) = up(iH).d;
end
if ~isempty(rr)
    stop.r = min(rr);
end
if isempty(iS)
    T.lim = sprintf('%d ft', O.fl100_ft);
else
    T.lim = up(iS).name;
end
T.cas = cas_tgt;
T.h = h_tgt;
T.up = up;
T.iS = iS;
T.iH = iH;
T.stop = stop;
end

function [x, legs, tr] = fly_climb_acceleration(ac, P, x, legs, tr, L, T, cas, TOL)
% C3 acceleration to T.cas at climb thrust with the BADA energy share factor,
% with flap 1 below Vmin,CR + 10 kt (BADA 3.5).
C = constants();
stop = T.stop;
L.type = 'SPD';
L.esf = C.ESF_ACC_CLIMB;
if T.h < P.h_cruise
    stop.h = T.h;
end
esf = strrep(num2str(C.ESF_ACC_CLIMB), '.', ',');
v_clean = round(C.CVMIN*ac.aero.cruise.Vstall*sqrt(x.W/C.G/ac.mass.m_ref)) + ...
    C.VMIN_CONFIG_MARGIN_KT;
stop.cas = T.cas;
L.desc = sprintf('Aceleración %.0f → %.0f kt IAS a empuje de ascenso, limpio (ESF %s)', ...
                 cas, T.cas, esf);
L.stop = stop;
if cas < v_clean - TOL.cas_kt
    [x, legs, tr] = fly_flap_acceleration(ac, x, legs, tr, L, T.cas, cas, v_clean, esf);
else
    [x, legs, tr] = append_leg(ac, x, legs, tr, L);
end
end

function [x, legs, tr] = fly_flap_acceleration(ac, x, legs, tr, L, cas_tgt, cas, v_clean, esf)
% Acceleration that starts below Vmin,CR + 10 kt: split into a flap-1 part up to
% v_clean and a clean part (names 'a', 'b'), unless one part would be shorter
% than C.MIN_SUBLEG_NM; then one leg, clean if the flap part is the short one.
C = constants();
La = L;
La.phase = 'initialclimb';
La.desc = sprintf(['Aceleración %.0f → %.0f kt IAS con flap 1 (Vmin,CR + %d = %d kt, BADA: ' ...
    'limpio en el tramo siguiente) a empuje de ascenso (ESF %s)'], ...
    cas, cas_tgt, C.VMIN_CONFIG_MARGIN_KT, v_clean, esf);
if v_clean < cas_tgt
    Lf = La;
    Lf.name = [L.name 'a'];
    Lf.stop.cas = v_clean;
    Lf.desc = sprintf(['Aceleración %.0f → %d kt IAS con flap 1 (limpio desde Vmin,CR + %d = %d kt, ' ...
        'BADA) a empuje de ascenso (ESF %s)'], cas, v_clean, C.VMIN_CONFIG_MARGIN_KT, v_clean, esf);
    Lc = L;
    Lc.name = [L.name 'b'];
    Lc.desc = sprintf('Aceleración %d → %.0f kt IAS a empuje de ascenso, limpio (ESF %s)', ...
                      v_clean, cas_tgt, esf);
    [xs, legs_s, tr_s] = append_leg(ac, x, legs, tr, Lf);
    [xs, legs_s, tr_s] = append_leg(ac, xs, legs_s, tr_s, Lc);
    dl = [legs_s(end-1:end).dist_NM];
    if all(dl >= C.MIN_SUBLEG_NM)
        x = xs;
        legs = legs_s;
        tr = tr_s;
        return;
    end
    if dl(1) < C.MIN_SUBLEG_NM
        [x, legs, tr] = append_leg(ac, x, legs, tr, L);
        return;
    end
end
[x, legs, tr] = append_leg(ac, x, legs, tr, La);
end

function [L, k] = climb_hold_leg(P, L, T, h, k, O, TOL)
% Climb leg once at the target IAS: level to the fix whose max altitude is
% reached (C3), constant IAS under a speed limit (C3), constant climb IAS to the
% crossover (C4) or constant Mach to the cruise altitude (C5).
stop = T.stop;
if h >= T.h - TOL.alt_ft && T.h < P.h_cruise
    k = k + 1;
    L.name = sprintf('C3.%d', k);
    L.type = 'PTH';
    L.known = 'dVdr';
    L.value = 0;
    L.desc = sprintf('Tramo plano a %.0f ft hasta %s (altitud máxima de la carta)', T.h, T.up(T.iH).name);
    stop = struct('r', T.up(T.iH).d);
else
    L.type = 'SPD';
    if T.cas < P.cas_clb
        k = k + 1;
        L.name = sprintf('C3.%d', k);
        L.hold = 'cas';
        L.cas = T.cas;
        L.desc = sprintf('Ascenso a IAS constante %.0f kt (límite de velocidad hasta %s)', T.cas, T.lim);
        stop.h = T.h;
        if h < O.fl100_ft && T.cas == O.ias_below_fl100_kt && isempty(T.iS)
            stop.h = min(T.h, O.fl100_ft);
        end
    elseif h < P.hcross_clb - TOL.alt_ft
        L.name = 'C4';
        L.hold = 'cas';
        L.cas = P.cas_clb;
        stop.h = min(T.h, P.hcross_clb);
        L.desc = sprintf('Ascenso a IAS constante %.0f kt hasta la altitud de cruce', P.cas_clb);
    else
        L.name = 'C5';
        L.hold = 'mach';
        L.mach = P.M_clb;
        stop.h = T.h;
        L.desc = sprintf('Ascenso a Mach constante %.2f hasta la altitud de crucero', P.M_clb);
    end
end
L.stop = stop;
end
