function [x, S, tr] = fly_leg(ac, x, L)
% Integrates ONE vertical leg with the BADA total energy model (bada_leg)
% by explicit Euler steps in time until the first end condition is met.
% The last step is shortened so the end condition is met exactly.
% Input:
%   ac = BADA aircraft struct
%   x  = state at the start: t (s), r (m along the route), h (m), V (TAS m/s), W (N)
%   L  = leg definition, struct with fields:
%        name, desc   = label and description for the tables
%        type         = 'SPD' | 'PTH';  known = 'Tr' | 'idle' | 'dVdr';  value
%        phase        = drag configuration (see bada_leg)
%        hold         = 'cas' (L.cas in kt), 'mach' (L.mach) or 'none'
%        FPA          = flight path angle (deg), PTH legs
%        esf          = [] or imposed energy share factor (acceleration legs)
%        hcross       = crossover altitude (ft)
%        stop         = struct with any of: h (ft), r (NM, route distance),
%                       cas (kt), mach. The leg ends at the first one reached.
%        dt           = time step (s), default 1
% Output:
%   x  = state at the end of the leg
%   S  = summary of the leg (one row of the results table)
%   tr = trace: arrays t, r, h, V, cas, M, Tr, Tr_idle, hdot, Vdot, W (SI)
C = constants();
KTS2MPS = C.KTS2MPS;
FT2M = C.FT2M;
NM2M = C.NM2M;
DT_DEFAULT_S = 1;
N_STEPS_MAX = 200000;
DT_MIN_S = 1e-3;
H_STOP_TOL_M = 0.01;
R_STOP_TOL_M = 1;
V_STOP_TOL_MPS = 0.05;
if ~isfield(L, 'dt') || isempty(L.dt)
    L.dt = DT_DEFAULT_S;
end
if ~isfield(L, 'esf')
    L.esf = [];
end
if ~isfield(L, 'FPA')
    L.FPA = 0;
end
x.V = held_speed(x, L);
n = 0;
N = N_STEPS_MAX;
done = false;
tr = struct('t',zeros(1,0),'r',[],'h',[],'V',[],'cas',[],'M',[],'Tr',[],'Tr_idle',[], ...
            'hdot',[],'Vdot',[],'W',[]);
while ~done
    n = n + 1;
    if n > N
        error('fly_leg: leg %s does not reach its end condition', L.name);
    end
    cas = tas2cas(x.V, x.h);
    [~, Tr, ~, ~, Wdot, hdot, Vdot, ~, M, Tr_idle] = bada_leg(ac, x.W, x.h, cas, L.phase, L.type, ...
        L.FPA, L.known, L.value, L.hcross, L.esf);
    tr.t(n) = x.t;
    tr.r(n) = x.r;
    tr.h(n) = x.h;
    tr.V(n) = x.V;
    tr.cas(n) = cas;
    tr.M(n) = M;
    tr.Tr(n) = Tr;
    tr.Tr_idle(n) = Tr_idle;
    tr.hdot(n) = hdot;
    tr.Vdot(n) = Vdot;
    tr.W(n) = x.W;
    % --- time to the end conditions ------------------------------------------
    gam = asin(max(-1, min(1, hdot / x.V)));
    dt = L.dt;
    tol = DT_MIN_S;
    if isfield(L.stop, 'h')
        dh = L.stop.h*FT2M - x.h;
        if abs(dh) < H_STOP_TOL_M || dh*hdot < 0 && n > 1
            done = true;
        end
        if hdot ~= 0 && dh*hdot > 0
            dt = min(dt, dh/hdot);
        end
    end
    if isfield(L.stop, 'r')
        dr = L.stop.r*NM2M - x.r;
        vg = x.V*cos(gam);
        if dr < R_STOP_TOL_M
            done = true;
        end
        dt = min(dt, max(dr/vg, tol));
    end
    if isfield(L.stop, 'cas')
        dV = cas2tas(L.stop.cas*KTS2MPS, x.h) - x.V;
        if abs(dV) < V_STOP_TOL_MPS || (dV*Vdot < 0 && n > 1)
            done = true;
        end
        if Vdot ~= 0 && dV*Vdot > 0
            dt = min(dt, dV/Vdot);
        end
    end
    if isfield(L.stop, 'mach')
        [~, ~, ~, a] = getAtmosphericData(x.h);
        dV = L.stop.mach*a - x.V;
        if abs(dV) < V_STOP_TOL_MPS || (dV*Vdot < 0 && n > 1)
            done = true;
        end
        if Vdot ~= 0 && dV*Vdot > 0
            dt = min(dt, dV/Vdot);
        end
    end
    if done
        break;
    end
    if strcmp(L.type,'SPD') && isfield(L.stop,'h') && isempty(L.esf) && hdot*(L.stop.h*FT2M - x.h) <= 0
        error('fly_leg: leg %s cannot reach %g ft (vertical speed %.0f fpm)', ...
              L.name, L.stop.h, hdot*C.MPS2FPM);
    end
    dt = max(dt, tol);
    % --- Euler step ---------------------------------------------------------
    x.r = x.r + x.V*cos(gam)*dt;
    x.h = x.h + hdot*dt;
    x.V = x.V + Vdot*dt;
    x.W = x.W + Wdot*dt;
    x.t = x.t + dt;
    x.V = held_speed(x, L);
end
S = summary(L, tr, ac.enginethrust);
end

function V = held_speed(x, L)
% TAS that keeps the held CAS or Mach at the current altitude
C = constants();
KTS2MPS = C.KTS2MPS;
switch L.hold
    case 'cas'
        V = cas2tas(L.cas*KTS2MPS, x.h);
    case 'mach'
        [~, ~, ~, a] = getAtmosphericData(x.h);
        V = L.mach*a;
    otherwise
        V = x.V;
end
end

function S = summary(L, tr, e)
% One table row with the parameters of the leg (units of the assignment).
% PTH note: speed brakes below the clean idle at the altitude (BADA 3.7.3).
C = constants();
MPS2KTS = C.MPS2KTS;
M2FT = C.M2FT;
M2NM = C.M2NM;
G = C.G;
PCT = 100;
EPS_DIV = 1e-9;
S.tramo = L.name;
S.descripcion = L.desc;
S.tipo = L.type;
% sub-type: second degree of freedom, known and unknown variables (6.1)
switch [L.type '/' L.known]
    case {'SPD/Tr', 'SPD/red'}
        if isempty(L.esf)
            S.subtipo = 'Tr fijo';
            S.conocidas = 'IAS o Mach, Tr';
            S.incognitas = 'VS (ROCD), FPA';
        else
            S.subtipo = 'Tr fijo + ESF';
            S.conocidas = sprintf('Tr, ESF=%.1f', L.esf);
            S.incognitas = 'VS, dV/dt (aceleración)';
        end
    case 'SPD/idle'
        S.subtipo = 'Tr ralentí';
        S.conocidas = 'IAS o Mach, Tr = ralentí (BADA)';
        S.incognitas = 'VS (ROD), FPA';
    case 'PTH/dVdr'
        S.subtipo = 'dV/dr fijo';
        S.conocidas = 'FPA, dV/dr (IAS inicial y final)';
        S.incognitas = 'Tr';
    otherwise
        S.subtipo = 'Tr fijo';
        S.conocidas = 'FPA, Tr';
        S.incognitas = 'dV/dt';
end
CONFIG_ES = struct('takeoff', 'despegue', 'flap5', 'flap 5', 'initialclimb', 'ascenso inicial', ...
    'climb', 'ascenso', 'cruise', 'crucero', 'descent', 'descenso', 'approach', 'aproximación', ...
    'approach_gear', 'aproximación y tren', 'landing', 'aterrizaje');
S.config = CONFIG_ES.(L.phase);
S.h_ini_ft = tr.h(1)*M2FT;
S.h_fin_ft = tr.h(end)*M2FT;
S.cas_ini_kt = tr.cas(1)*MPS2KTS;
S.cas_fin_kt = tr.cas(end)*MPS2KTS;
S.tas_ini_kt = tr.V(1)*MPS2KTS;
S.tas_fin_kt = tr.V(end)*MPS2KTS;
S.M_ini = tr.M(1);
S.M_fin = tr.M(end);
dtt = max(tr.t(end) - tr.t(1), EPS_DIV);
S.vs_med_fpm = (tr.h(end) - tr.h(1)) / dtt * M2FT * C.S_PER_MIN;
S.FPA_deg = atand((tr.h(end) - tr.h(1)) / max(tr.r(end) - tr.r(1), EPS_DIV));
S.Tr_med_pct = PCT*mean(tr.Tr);
S.Tr_min_pct = PCT*min(tr.Tr);
S.Tr_max_pct = PCT*max(tr.Tr);
S.Tr_idle_pct = PCT*mean(tr.Tr_idle);
S.dist_NM = (tr.r(end) - tr.r(1)) * M2NM;
S.dist_ini_NM = tr.r(1) * M2NM;
S.dist_fin_NM = tr.r(end) * M2NM;
S.t_min = dtt / C.S_PER_MIN;
S.fuel_kg = (tr.W(1) - tr.W(end)) / G;
S.masa_fin_kg = tr.W(end) / G;
S.nota = '';
cleanIdle = e.Ctcdeslow + (tr.h*M2FT > e.h_des)*(e.Ctcdeshigh - e.Ctcdeslow);
if strcmp(L.type, 'PTH') && any(tr.Tr < cleanIdle)
    S.nota = 'Tr < ralentí limpio a su altitud (CTdes,high o CTdes,low): aerofrenos';
elseif strcmp(L.type, 'PTH') && any(tr.Tr < tr.Tr_idle)
    S.nota = 'Tr entre el ralentí limpio y el CTdes de la configuración: sin medida';
end
if max(tr.Tr) > 1
    S.nota = 'Tr>1: empuje insuficiente';
end
end
