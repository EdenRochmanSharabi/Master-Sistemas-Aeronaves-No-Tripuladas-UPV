function C = cruise_speeds(ac, h_ft, m_kg)
% MRC and LRC speeds at a given cruise altitude and mass (section 6.3.1).
% Level flight (T = D) is evaluated with the BADA model for every CAS
% between 0.5*Vmo and Vmo/Mmo; the fuel mileage (NM per kg) is maximum
% at MRC, and LRC is the first speed above MRC with 1 % less mileage.
% Same method as matlab_utilities/MAIN_Cost_Index.m, without integrating.
% Input:  ac = BADA aircraft; h_ft = cruise altitude (ft); m_kg = mass (kg)
% Output: C struct: M_mrc, cas_mrc (kt), tas_mrc (kt), M_lrc, cas_lrc, tas_lrc,
%         and the sweep arrays cas (kt), M, tas (kt), mileage (NM/kg), ff (kg/min)
K = constants();
KTS2MPS = K.KTS2MPS;
FT2M = K.FT2M;
G = K.G;
NM2M = K.NM2M;
LRC_MILEAGE_FRAC = 0.99;   % LRC: 1 % less specific range than MRC
SWEEP_FROM_VMO_FRAC = 0.5;
SPD_STEP_KT = 1;
ALT_ABOVE_CROSS_FT = 1;    % crossover above h: constant-CAS energy share
h = h_ft*FT2M;
W = m_kg*G;
cas = [];
M = [];
tas = [];
ff = [];
for v = round(SWEEP_FROM_VMO_FRAC*ac.envelope.Vmo):SPD_STEP_KT:ac.envelope.Vmo
    [~, Tr, ~, V, Wdot, ~, ~, ~, Mm] = bada_leg(ac, W, h, v*KTS2MPS, 'cruise', 'PTH', 0, 'dVdr', 0, ...
                                                h_ft+ALT_ABOVE_CROSS_FT, []);
    if Mm > ac.envelope.Mmo
        break;
    end
    if Tr > K.CT_CR       % above max cruise thrust (BADA)
        break;
    end
    cas(end+1) = v; %#ok<AGROW>
    M(end+1) = Mm; %#ok<AGROW>
    tas(end+1) = V/KTS2MPS; %#ok<AGROW>
    ff(end+1) = -Wdot/G*K.S_PER_MIN; %#ok<AGROW>
end
mileage = tas*KTS2MPS*K.S_PER_MIN ./ (ff*NM2M);                % NM per kg
[mx, i] = max(mileage);
j = find(mileage <= LRC_MILEAGE_FRAC*mx & (1:numel(mileage)) > i, 1);
if isempty(j)
    j = numel(mileage);
end
C = struct('M_mrc', M(i), 'cas_mrc', cas(i), 'tas_mrc', tas(i), ...
           'M_lrc', M(j), 'cas_lrc', cas(j), 'tas_lrc', tas(j), ...
           'cas', cas, 'M', M, 'tas', tas, 'mileage', mileage, 'ff', ff);
end
