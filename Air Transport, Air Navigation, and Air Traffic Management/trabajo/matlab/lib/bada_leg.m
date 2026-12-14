function [T, Tr, D, V, Wdot, hdot, Vdot, ESF, M, Tr_idle] = bada_leg(ac, W, h, cas, phase, leg_type, ...
                                                                       FPA, known, value, hcross, esf)
% One instant of a vertical leg with the BADA 3 Total Energy Model.
% Adapted from kgbx-lib/bada/BADA_jet3.m (same equations, BADA 3 User
% Manual 3.2, 3.5, 3.6, 3.7, 3.8, 3.9) with these changes:
%   - no global variables; the crossover altitude is an input
%   - known = 'idle': Tr = BADA descent thrust coefficient of the
%     configuration (3.7.3: high / low clean, approach, landing)
%   - landing configuration adds the gear drag CD0,LDG (3.6-4), read into
%     ac.aero.landing.Cd0_gear by bada_gear_cd0
%   - optional energy share factor (BADA: 0.3 for acceleration in climb)
%   - PTH legs return the REQUIRED Tr without clamping (Tr below Tr_idle means
%     that speed brakes or a shallower FPA are needed, section 6.2.3)
%   - idle fuel flow (Cf3, Cf4) whenever Tr <= idle thrust (BADA 3.9-4);
%     approach / landing configuration: max(nominal, idle) (BADA 3.9-5), the
%     nominal flow at no less than the descent thrust of the configuration
% Input:
%   ac       = aircraft struct from LoadAircraftBADA
%   W        = weight (N);  h = altitude (m);  cas = calibrated airspeed (m/s)
%   phase    = drag configuration: 'takeoff' (flap 5), 'initialclimb' (flap 1),
%              'climb' (clean), 'cruise' (clean, cruise fuel correction),
%              'descent' (clean, idle), 'flap5' (flap 5 in descent), 'approach' (flap 15),
%              'approach_gear' (flap 15, gear down), 'landing' (flap 30, gear down)
%   leg_type = 'SPD' (constant CAS/Mach) or 'PTH' (constant flight path angle)
%   FPA      = flight path angle (deg), PTH legs only (negative = descent)
%   known    = second degree of freedom: 'Tr' (thrust ratio), 'idle', 'red' (BADA
%              reduced climb power, value ignored; SPD only), or
%              'dVdr' (dV/dr along the ground, 1/m; PTH only)
%   value    = value of the known variable (SI)
%   hcross   = crossover altitude (ft) used to choose the ESF (const CAS / Mach)
%   esf      = [] (BADA value) or an imposed energy share factor
% Output:
%   T = thrust (N); Tr = T/Tmax; D = drag (N); V = TAS (m/s);
%   Wdot = fuel flow (N/s, negative); hdot = vertical speed (m/s);
%   Vdot = dV/dt (m/s2); ESF = energy share factor; M = Mach;
%   Tr_idle = descent (idle) thrust ratio of the configuration at h
C = constants();
G = C.G;
KTS2MPS = C.KTS2MPS;
FT2M = C.FT2M;
HTROP = C.HTROP_FT;
kappa = C.KAPPA;
R = C.R_AIR;
Beta = C.BETA_T;
N_PER_KN = 1000;
THRUST_EQ_TOL_N = 1;
if nargin < 11
    esf = [];
end

V = cas2tas(cas, h);
[rho, ~, temp, a] = getAtmosphericData(h);
M = V / a;

% --- thrust / fuel coefficients and drag configuration (BADA 3.7, 3.9) ------
Cf = 1;
cfg = 'cruise';
switch phase
    case 'cruise'
        Cf = ac.fuel.Cfcr;
    case 'descent'
    case 'climb'
    case {'approach', 'approach_gear'}
        cfg = 'approach';
    case 'flap5'
        cfg = 'takeoff';                 % BADA TO aerodynamics are flap 5
    case 'landing'
        cfg = 'landing';
    otherwise
        cfg = phase;                 % 'takeoff', 'initialclimb'
end
e = ac.enginethrust;
Ctidle = descent_thrust_coef(e, h/FT2M, cfg);
Tr_idle = Ctidle;
Tmax = e.Ctc1 * (1 - h/(e.Ctc2*FT2M) + e.Ctc3/FT2M^2 * h^2);   % max climb thrust, ISA
Cd0 = ac.aero.(cfg).Cd0;
if any(strcmp(phase, {'landing', 'approach_gear'}))
    Cd0 = Cd0 + ac.aero.landing.Cd0_gear;
end
D = Cd0 * 0.5*rho*V^2*ac.aero.S + 2*ac.aero.(cfg).Cd2 * W^2 / (rho*V^2*ac.aero.S);

% --- energy share factor (BADA 3.8) -----------------------------------------
dT = temp - 288.15;
if ~isempty(esf)
    ESF = esf;
elseif h < HTROP*FT2M && h < hcross*FT2M        % constant CAS, below tropopause
    ESF = (1 + kappa*R*Beta/(2*G)*M^2*(temp-dT)/temp + (1+(kappa-1)/2*M^2)^(-1/(kappa-1)) ...
          * ((1+(kappa-1)/2*M^2)^(kappa/(kappa-1)) - 1))^(-1);
elseif h < HTROP*FT2M                            % constant Mach, below tropopause
    ESF = (1 + kappa*R*Beta/(2*G)*M^2*(temp-dT)/temp)^(-1);
elseif h < hcross*FT2M                           % constant CAS, above tropopause
    ESF = (1 + (1+(kappa-1)/2*M^2)^(-1/(kappa-1)) * ((1+(kappa-1)/2*M^2)^(kappa/(kappa-1)) - 1))^(-1);
else
    ESF = 1;                                     % constant Mach, above tropopause
end

% --- leg equations (total energy model, BADA 3.2) --------------------------
switch leg_type
    case 'SPD'
        switch known
            case 'Tr'
                Tr = value;
            case 'idle'
                Tr = Ctidle;
            case 'red'    % BADA 3.8 reduced climb power: Cpow,red multiplies the excess power
                Cred = C.CRED_JET;
                if h >= C.CRED_HMAX_FRAC*ac.envelope.hmax*FT2M
                    Cpow = 1;
                else
                    Cpow = 1 - Cred*(ac.mass.m_max - W/G)/(ac.mass.m_max - ac.mass.m_min);
                end
                Tr = (D + Cpow*(Tmax - D)) / Tmax;             % thrust giving (T-D) = Cpow (Tmax-D)
            otherwise
                error('bada_leg: SPD legs need known = Tr, idle or red');
        end
        T = Tr * Tmax;
        Vdot = (1 - ESF) * (T - D) * G / W;
        hdot = ESF * (T - D) * V / W;
    case 'PTH'
        hdot = V * sind(FPA);
        switch known
            case {'Tr', 'idle'}
                if strcmp(known, 'Tr')
                    Tr = value;
                else
                    Tr = Ctidle;
                end
                T = Tr * Tmax;
                Vdot = G * ((T - D)/W - sind(FPA));
            case 'dVdr'
                Vdot = value * V * cosd(FPA);
                T = D + W*sind(FPA) + W/G*Vdot;
                Tr = T / Tmax;
            otherwise
                error('bada_leg: PTH legs need known = Tr, idle or dVdr');
        end
        if abs(T - D) < THRUST_EQ_TOL_N
            ESF = 0;
        else
            ESF = W*sind(FPA)/(T - D);
        end
    otherwise
        error('bada_leg: leg type must be SPD or PTH');
end

% --- fuel flow (BADA 3.9): nominal, or minimum (idle) when Tr <= idle; in
% approach and landing configuration max(nominal, minimum) (3.9-5) -------
f = ac.fuel;
eta  = f.Cf1*G/(C.S_PER_MIN*N_PER_KN) * (1 + V/(f.Cf2*KTS2MPS));    % N/(s*N)
fnom = eta * T * Cf;
fmin = f.Cf3*G/C.S_PER_MIN * (1 - h/(f.Cf4*FT2M));
if any(strcmp(cfg, {'approach', 'landing'}))
    Wdot = -max(eta * max(T, Ctidle*Tmax) * Cf, fmin);
elseif Tr > Ctidle
    Wdot = -fnom;
else
    Wdot = -fmin;
end
end

function Ct = descent_thrust_coef(e, h_ft, cfg)
% BADA 3.7.3: CTdes,high above Hp,des; below it CTdes,low (clean), app or ld.
% Flap 1 / flap 5 have no BADA descent thrust: the clean value is used.
if h_ft > e.h_des
    Ct = e.Ctcdeshigh;
    return;
end
switch cfg
    case 'approach'
        Ct = e.Ctcdesapp;
    case 'landing'
        Ct = e.Ctcdesld;
    otherwise
        Ct = e.Ctcdeslow;
end
end
