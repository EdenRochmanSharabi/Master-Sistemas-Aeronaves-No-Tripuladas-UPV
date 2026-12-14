function C = constants()
% Physical, unit-conversion and BADA 3 model constants: the one source of
% every such value in matlab/ (operational limits: data/ops_limits.csv).
% Output: C = struct, field names say value and unit
persistent K
if isempty(K)
    K.G = 9.80665;                    % m/s2, standard gravity (BADA 3.14 manual 3.1)
    K.KAPPA = 1.4;                    % air adiabatic index (BADA 3.1)
    K.R_AIR = 287.05287;              % J/(kg K), air gas constant (BADA 3.1)
    K.BETA_T = -0.0065;               % K/m, ISA temperature gradient below the tropopause
    K.FT2M = 0.3048;
    K.M2FT = 1/0.3048;
    K.NM2M = 1852;
    K.M2NM = 1/1852;
    K.KTS2MPS = 1852/3600;
    K.MPS2KTS = 3600/1852;
    K.MPS2FPM = 60/0.3048;
    K.S_PER_H = 3600;
    K.S_PER_MIN = 60;
    % BADA 3.14 user manual (section in brackets)
    K.HTROP_FT = 36000;               % tropopause used for the energy share factor (3.2)
    K.ESF_ACC_CLIMB = 0.3;            % energy share factor of an acceleration in climb (3.2)
    K.CT_CR = 0.95;                   % maximum cruise thrust coefficient (3.7, 5.5)
    K.CRED_JET = 0.15;                % reduced climb power coefficient, jets (3.8, 5.11)
    K.CRED_HMAX_FRAC = 0.8;           % Cred = 0 above this share of hmax (3.8)
    K.CVMIN = 1.3;                    % minimum speed coefficient, Vmin = 1.3 Vstall (5.7)
    K.CVMIN_TO = 1.2;                 % take-off minimum speed coefficient (5.7)
    K.H_MAX_AP_FT = 8000;             % approach configuration below this altitude (3.5, 5.6)
    K.VMIN_CONFIG_MARGIN_KT = 10;     % configuration change at Vmin,CR + 10 kt (3.5)
    K.MIN_SUBLEG_NM = 0.1;            % a flap split shorter than this is not made (model choice)
    K.TURN_BANK_DEG = 25;             % bank of every modelled turn (assumption, report section 2.4)
    K.TURN_STEP_DEG = 5;              % deg between aux points of a turn or RF arc (assignment)
end
C = K;
end
