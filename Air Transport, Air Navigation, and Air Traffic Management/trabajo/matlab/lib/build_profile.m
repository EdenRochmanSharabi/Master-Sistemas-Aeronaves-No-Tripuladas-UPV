function [legs, tr, R] = build_profile(ac, P)
% Vertical profile (climb - cruise - descent) of the whole route, section 6:
%  - climb: C1/C2 at V2+20 with take-off flaps (LEMD AD 2.21), C3
%    accelerations (flap 1 up to Vmin,CR + 10 kt, then clean) / speed-limited
%    climbs imposed by the SID, C4 constant IAS to the crossover, C5 constant
%    Mach to the cruise altitude. All SPD legs with fixed thrust. If a chart
%    maximum altitude is reached before its fix a level leg is inserted.
%  - cruise: level, constant Mach (MRC), T = D. The TOD is found iterating on
%    the mass at TOD (the idle descent length depends on it).
%  - descent: D4 idle SPD (Mach, then IAS) down to the first fix of P.des, then PTH
%    legs (fixed FPA and dV/dr, Tr unknown) through the STAR/approach schedule.
% Input:  ac = BADA aircraft; P = parameters (see main_vertical): m_tow (kg),
%         elev (ft, AAL reference), h_start (ft, at the DER), v2 (kt), h_thrred,
%         h_acc (ft AAL), tr_to, tr_clb, cas_clb,
%         M_clb, hcross_clb, cas_des, M_des, hcross_des, h_cruise (ft), M_cruise,
%         sid (fix struct array with d, alt_max, ias_max), des (descent schedule
%         cell: name, d NM, h ft, cas kt, config, leg label, description), dt (s)
% Output: legs = struct array, one row per leg (see fly_leg); tr = whole trace;
%         R = r_toc, r_tod (NM), fuel_climb/cruise/descent/total (kg), t_total (s),
%             m_toc, m_tod, m_ldg (kg)
C = constants();
O = ops_limits();
G = C.G;
FT2M = C.FT2M;
KTS2MPS = C.KTS2MPS;
M2NM = C.M2NM;
ALT_TOL_FT = 1;
MACH_TOL = 0.002;     % "already there" margins
TOD_ITER_MAX = 5;     % TOD iteration on the mass at TOD
TOD_MASS_TOL_KG = 20;
CRUISE_DT_S = 10;     % time step of the long cruise leg
legs = [];
tr = [];
x = struct('t', 0, 'r', 0, 'h', P.h_start*FT2M, 'V', 0, 'W', P.m_tow*G);
base = struct('hcross', P.hcross_clb, 'dt', P.dt, 'esf', [], 'FPA', 0, 'hold', 'none', 'value', []);

% ========================= CLIMB ============================================
% C1 / C2: V2+20 at take-off thrust up to the thrust reduction height, then
% at climb thrust up to the acceleration height (noise abatement, AD 2.21)
L = base;
L.type = 'SPD';
L.known = 'Tr';
L.hold = 'cas';
L.cas = P.v2 + O.v2_add_kt;
L.name = 'C1';
L.desc = sprintf(['Ascenso inicial a V2+%d = %d kt, empuje máximo de ascenso BADA ' ...
                  '(sin modelo de despegue), flap TO'], O.v2_add_kt, L.cas);
L.phase = 'takeoff';
L.value = P.tr_to;
L.stop = struct('h', P.elev + P.h_thrred);
go(L);
L.name = 'C2';
L.desc = sprintf('V2+%d con empuje de ascenso (potencia reducida BADA), flap TO', O.v2_add_kt);
L.known = 'red';
L.value = 0;
L.stop = struct('h', P.elev + P.h_acc);
go(L);

% C3 .. C5: SID-limited accelerations and climbs, crossover, cruise altitude
[x, legs, tr] = fly_climb(ac, P, x, legs, tr, base);
R.r_toc = x.r*M2NM;
R.m_toc = x.W/G;
n_clb = numel(legs);

% ========================= CRUISE ===========================================
% K1: level acceleration / deceleration from the climb Mach to the cruise Mach
[~, ~, ~, a] = getAtmosphericData(x.h);
if abs(P.M_cruise - x.V/a) > MACH_TOL
    L = base;
    L.type = 'PTH';
    L.phase = 'cruise';
    L.name = 'K1';
    L.stop = struct('mach', P.M_cruise);
    if P.M_cruise > x.V/a
        L.known = 'Tr';
        L.value = C.CT_CR;
        L.desc = sprintf('Aceleración en nivel M%.2f → M%.3f (MRC), empuje máximo de crucero', ...
                         x.V/a, P.M_cruise);
    else
        L.known = 'idle';
        L.desc = sprintf('Deceleración en nivel M%.2f → M%.3f (MRC), ralentí', x.V/a, P.M_cruise);
    end
    go(L);
end
% K2: cruise at constant altitude and Mach until the TOD. The length of the
% top of the descent (K3 + D4, idle) depends on the mass at TOD: iterate.
xk = x;
legs_k = legs;
tr_k = tr;
d_idle_end = P.des{1,2};
W_tod = x.W;
for it = 1:TOD_ITER_MAX
    [Ld, ~] = run_top_descent(W_tod);
    r_tod = d_idle_end - Ld;
    if r_tod < R.r_toc
        error('build_profile: route too short for %g ft (TOD before TOC)', P.h_cruise);
    end
    x = xk;
    legs = legs_k;
    tr = tr_k;
    L = base;
    L.type = 'PTH';
    L.known = 'dVdr';
    L.value = 0;
    L.phase = 'cruise';
    L.dt = CRUISE_DT_S;
    L.name = 'K2';
    L.desc = sprintf('Crucero a %.0f ft y Mach %.3f constante (MRC) hasta el K3 / TOD', ...
                     P.h_cruise, P.M_cruise);
    L.stop = struct('r', r_tod);
    go(L);
    if abs(x.W - W_tod) < TOD_MASS_TOL_KG*G
        break;
    end
    W_tod = x.W;
end
Ls = top_descent_legs();
isK3 = cellfun(@(Lt) strcmp(Lt.name, 'K3'), Ls);
for i = find(isK3)   % K3 is level flight: cruise, not descent
    go(Ls{i});
end
R.r_tod = x.r*M2NM;
R.m_tod = x.W/G;
n_cru = numel(legs);

% ========================= DESCENT ==========================================
for i = find(~isK3)
    go(Ls{i});
end
for i = 1:size(P.des,1) - 1                          % PTH legs between fixes
    d1 = P.des{i,2};
    h1 = P.des{i,3};
    c1 = P.des{i,4};
    d2 = P.des{i+1,2};
    h2 = P.des{i+1,3};
    c2 = P.des{i+1,4};
    V1 = cas2tas(c1*KTS2MPS, h1*FT2M);
    V2 = cas2tas(c2*KTS2MPS, h2*FT2M);
    L = base;
    L.type = 'PTH';
    L.known = 'dVdr';
    L.hcross = P.hcross_des;
    L.FPA = atand((h2 - h1)*FT2M / ((d2 - d1)/M2NM));
    L.value = (V2 - V1) / ((d2 - d1)/M2NM);
    L.phase = P.des{i+1,5};
    L.name = P.des{i+1,6};
    L.desc = P.des{i+1,7};
    L.stop = struct('r', d2);
    go(L);
end
R.t_total = x.t;
R.m_ldg = x.W/G;
f = [legs.fuel_kg];
R.fuel_climb = sum(f(1:n_clb));
R.fuel_cruise = sum(f(n_clb+1:n_cru));
R.fuel_descent = sum(f(n_cru+1:end));
R.fuel_total = sum(f);
R.h_cruise = P.h_cruise;
R.M_cruise = P.M_cruise;

% ----------------------------------------------------------------------------
    function go(Lg)
        [x, legs, tr] = append_leg(ac, x, legs, tr, Lg);
    end
    function Ls = top_descent_legs()      % K3 (Mach change) + D4 (idle descent)
        Ls = {};
        Lb = base;
        Lb.hcross = P.hcross_des;
        Lb.phase = 'descent';
        if abs(P.M_des - P.M_cruise) > MACH_TOL
            L3 = Lb;
            L3.type = 'PTH';
            L3.phase = 'cruise';
            L3.name = 'K3';
            L3.stop = struct('mach', P.M_des);
            if P.M_des < P.M_cruise
                L3.known = 'idle';
                L3.desc = sprintf('Deceleración en nivel M%.3f → M%.2f de descenso, ralentí', ...
                                  P.M_cruise, P.M_des);
            else
                L3.known = 'Tr';
                L3.value = C.CT_CR;
                L3.desc = sprintf('Aceleración en nivel M%.3f → M%.2f de descenso', P.M_cruise, P.M_des);
            end
            Ls{end+1} = L3;
        end
        h_end = P.des{1,3};
        if P.h_cruise > P.hcross_des + ALT_TOL_FT
            L4 = Lb;
            L4.type = 'SPD';
            L4.known = 'idle';
            L4.hold = 'mach';
            L4.mach = P.M_des;
            L4.name = 'D4.1';
            L4.desc = sprintf('Descenso en ralentí a Mach constante %.2f hasta la altitud de cruce', P.M_des);
            L4.stop = struct('h', max(P.hcross_des, h_end));
            Ls{end+1} = L4;
        end
        if h_end < min(P.hcross_des, P.h_cruise)
            L4 = Lb;
            L4.type = 'SPD';
            L4.known = 'idle';
            L4.hold = 'cas';
            L4.cas = P.cas_des;
            L4.name = 'D4.2';
            L4.desc = sprintf('Descenso en ralentí a IAS constante %.0f kt hasta %s (%.0f ft)', ...
                              P.cas_des, P.des{1,1}, h_end);
            L4.stop = struct('h', h_end);
            Ls{end+1} = L4;
        end
    end
    function [Ld, Wend] = run_top_descent(W0)   % length (NM) of K3 + D4 from TOD
        [~, ~, ~, a0] = getAtmosphericData(P.h_cruise*FT2M);
        xd = struct('t', 0, 'r', 0, 'h', P.h_cruise*FT2M, 'V', P.M_cruise*a0, 'W', W0);
        Lt = top_descent_legs();
        for j = 1:numel(Lt)
            xd = fly_leg(ac, xd, Lt{j});
        end
        Ld = xd.r*M2NM;
        Wend = xd.W;
    end
end
