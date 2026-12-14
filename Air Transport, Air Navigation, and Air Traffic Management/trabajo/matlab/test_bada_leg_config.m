% TEST_BADA_LEG_CONFIG  Descent (idle) thrust by configuration, BADA 3.7.3:
% CTdes,high above Hp,des, below it CTdes,low clean (and flap 5), CTdes,app
% in approach, CTdes,ld in landing; the gear drag CD0,LDG read from the OPF
% (0.0249 for the B738) adds CD0,LDG*q*S in landing and approach with gear.
% Run: matlab -batch "cd matlab; test_bada_leg_config"
here = fileparts(mfilename('fullpath'));
lib = fullfile(here, '..', 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','bada'));
OPF = fullfile(lib,'BADA_3.14','bada_314_96b6f733f5b65f32a5e7','B738__.OPF');
ac = LoadAircraftBADA(OPF);
ac.aero.landing.Cd0_gear = bada_gear_cd0(OPF);
C = constants();
FT2M = C.FT2M;
KTS2MPS = C.KTS2MPS;
e = ac.enginethrust;
B738_CD0_LDG = 0.0249;   % OPF B738__, Gear DOWN line
TOL = 1e-9;
TOL_N = 1e-6;
assert(abs(ac.aero.landing.Cd0_gear - B738_CD0_LDG) < TOL, 'CD0,LDG %.5f', ac.aero.landing.Cd0_gear);
W = 64000*C.G;
low = 3000*FT2M;
high = (e.h_des + 1000)*FT2M;
cas = 160*KTS2MPS;
idle = @(h, ph) nth_output(10, @() bada_leg(ac, W, h, cas, ph, 'PTH', -3, 'dVdr', 0, 30000, []));
assert(abs(idle(low, 'descent') - e.Ctcdeslow) < TOL && abs(idle(low, 'flap5') - e.Ctcdeslow) < TOL, ...
       'clean / flap 5: CTdes,low');
assert(abs(idle(low, 'approach') - e.Ctcdesapp) < TOL && ...
       abs(idle(low, 'approach_gear') - e.Ctcdesapp) < TOL, 'approach: CTdes,app');
assert(abs(idle(low, 'landing') - e.Ctcdesld) < TOL, 'landing: CTdes,ld');
assert(abs(idle(high, 'approach') - e.Ctcdeshigh) < TOL, 'above Hp,des: CTdes,high in every configuration');
[~, ~, D0, V] = bada_leg(ac, W, low, cas, 'approach', 'PTH', -3, 'dVdr', 0, 30000, []);
[~, ~, D1] = bada_leg(ac, W, low, cas, 'approach_gear', 'PTH', -3, 'dVdr', 0, 30000, []);
rho = getAtmosphericData(low);
assert(abs((D1 - D0) - B738_CD0_LDG*0.5*rho*V^2*ac.aero.S) < TOL_N, 'gear drag = CD0,LDG q S');
fprintf('test_bada_leg_config: OK (idle clean/app/ld %.4f/%.4f/%.4f, gear %.0f N)\n', ...
        e.Ctcdeslow, e.Ctcdesapp, e.Ctcdesld, D1 - D0);

function v = nth_output(n, f)
out = cell(1, n);
[out{:}] = f();
v = out{n};
end
