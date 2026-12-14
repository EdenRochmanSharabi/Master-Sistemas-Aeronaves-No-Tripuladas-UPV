% TEST_ADD_FLYBY_TURNS  A 90° fly-by at 250 kt TAS: tangent points r·tan(45°)
% from the fix, midpoint keeps the fix name and limits, aux points every 5°
% with no altitude limit, path shorter by 2·a - r·Δ; turns of 30° or less,
% fly-over fixes (NaN TAS) and overlapping turns are rejected.
% Run: matlab -batch "cd matlab; test_add_flyby_turns"
here = fileparts(mfilename('fullpath'));
lib = fullfile(here, '..', 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','geo'), fullfile(lib,'kgbx-lib','kml'));
C = constants();
G = C.G;
KTS2MPS = C.KTS2MPS;
TAS = 250;
IAS = 220;
BANK = 25;
STEP = 5;
TOL_M = 5;
P = {'A', 0, 0, NaN, NaN, 'a'; 'F', 0, 1, 7000, IAS, 'f'; 'B', 1, 1, NaN, NaN, 'b'};
wp = build_procedure(P);
r = (TAS*KTS2MPS)^2 / (G*tand(BANK));
out = add_flyby_turns(wp, [NaN TAS NaN], [NaN IAS NaN]);
names = {out.name};
iF = find(strcmp(names, 'F'));
assert(strcmp(names{1}, 'A') && strcmp(names{end}, 'B') && iF > 2, 'order of the points');
assert(all(is_aux_point(names(2:end-1)) == ((2:numel(names)-1) ~= iF)), 'aux names FIX-k / FIX+k');
assert(iF - 2 == numel(out) - 1 - iF, 'the midpoint splits the arc in two equal halves');
assert(out(iF).alt_chart == 7000 && contains(out(iF).desc, 'viraje de paso'), 'midpoint keeps the fix limits');
aux = out([2:iF-1, iF+1:end-1]);
assert(all(isnan([aux.alt_chart])) && all([aux.ias_chart] == IAS), 'aux: no altitude limit, fix IAS');
t1 = orto_distazi(0, 1, out(2).lat, out(2).lon);
t2 = orto_distazi(0, 1, out(end-1).lat, out(end-1).lon);
assert(abs(t1 - r*tand(45)) < TOL_M && abs(t2 - r*tand(45)) < TOL_M, 'tangent points at r tan(Δ/2) from the fix');
chord = arrayfun(@(k) orto_distazi(out(k).lat, out(k).lon, out(k+1).lat, out(k+1).lon), 2:iF-2);
assert(all(abs(chord - 2*r*sind(STEP/2)) < TOL_M), 'aux points every 5° on the arc');
L = @(w) sum(arrayfun(@(k) orto_distazi(w(k).lat, w(k).lon, w(k+1).lat, w(k+1).lon), 1:numel(w)-1));
saved = L(wp) - L(out);
assert(abs(saved - (2*r - r*pi/2)) < 0.01*saved, 'saving %.1f m, expected %.1f m', saved, 2*r - r*pi/2);
P(3,2:3) = {0.36, 2};
small = build_procedure(P);   % about 20° left
assert(numel(add_flyby_turns(small, [NaN TAS NaN], [NaN IAS NaN])) == 3, 'a turn of 30° or less is kept as a vertex');
assert(numel(add_flyby_turns(wp, [NaN NaN NaN], [NaN IAS NaN])) == 3, 'NaN TAS (fly-over) is kept as a vertex');
P(3,2:3) = {0.02, 1};
short = build_procedure(P);
try
    add_flyby_turns(short, [NaN TAS NaN], [NaN IAS NaN]);
    ok = false;
catch
    ok = true;
end
assert(ok, 'a turn longer than its leg must be rejected');
fprintf('test_add_flyby_turns: OK (r = %.2f NM, %d points, saved %.3f NM)\n', r/C.NM2M, numel(out), saved/C.NM2M);
