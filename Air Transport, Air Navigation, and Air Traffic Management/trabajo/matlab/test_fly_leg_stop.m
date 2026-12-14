% TEST_FLY_LEG_STOP  A leg stopped by altitude must end at that altitude
% (fly_leg shortens the last step), not up to 0.5 m short of it: the idle
% descent to ZUKKO must not cross its 13000 ft maximum.
% Run: matlab -batch "cd matlab; test_fly_leg_stop"
here = fileparts(mfilename('fullpath'));
lib = fullfile(here, '..', 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','bada'));
ac = LoadAircraftBADA(fullfile(lib,'BADA_3.14','bada_314_96b6f733f5b65f32a5e7','B738__.OPF'));
C = constants();
FT2M = C.FT2M;
KTS2MPS = C.KTS2MPS;
G = C.G;
H_STOP_TOL_FT = 0.1;
for h0 = 20000:500:32500
    x = struct('t', 0, 'r', 0, 'h', h0*FT2M, 'V', cas2tas(280*KTS2MPS, h0*FT2M), 'W', 64700*G);
    L = struct('name', 'D4.2', 'desc', '', 'type', 'SPD', 'known', 'idle', 'value', [], 'phase', 'descent', ...
               'hold', 'cas', 'cas', 280, 'hcross', 32498, 'esf', [], 'FPA', 0, 'dt', 1, 'stop', struct('h', 13000));
    x = fly_leg(ac, x, L);
    assert(abs(x.h/FT2M - 13000) < H_STOP_TOL_FT, 'from %d ft the leg ends at %.2f ft', h0, x.h/FT2M);
end
fprintf('test_fly_leg_stop: OK\n');
