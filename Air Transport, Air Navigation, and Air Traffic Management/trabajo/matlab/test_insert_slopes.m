% TEST_INSERT_SLOPES  insert_on_route puts a point on its leg without changing
% the path and with the IAS limit of the fix ending the leg; chart_slopes gives
% the slope between chart minima and the chart angle on the final leg.
% Run: matlab -batch "cd matlab; test_insert_slopes"
here = fileparts(mfilename('fullpath'));
lib = fullfile(here, '..', 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','geo'), fullfile(lib,'kgbx-lib','kml'));
C = constants();
NM = C.NM2M;
TOL_M = 1;
GP_DEG = 3;
P = {'A', '400000N', '0030000W', 3000, NaN, 'a'; ...
     'B', '401000N', '0030000W', 2000, 240, 'b'; ...
     'C', '402000N', '0030000W', NaN,  NaN, 'c'; ...
     'D', '403000N', '0030000W', 1000, NaN, 'd'};
wp = route_distances(build_procedure(P));
dIns = wp(2).Total_dist / 2;
w2 = insert_on_route(wp, dIns, 'X', 'x');
assert(strcmp(w2(2).name, 'X') && numel(w2) == numel(wp) + 1, 'X between A and B');
assert(abs(w2(2).Total_dist - dIns) < TOL_M, 'X at the requested distance');
assert(abs(w2(end).Total_dist - wp(end).Total_dist) < TOL_M, 'same path length');
assert(w2(2).ias_chart == 240 && isnan(w2(2).alt_chart), 'IAS of the leg end fix, no altitude');
s = chart_slopes(wp, GP_DEG);
expB = (2000 - 3000) / (wp(2).Total_dist*C.M2FT) * 100;
assert(abs(s(2).slope - expB) < 1e-9, 'B: slope between chart minima');
assert(isnan(s(3).slope), 'C: no chart minimum, no slope');
assert(abs(s(4).slope + 100*tand(GP_DEG)) < 1e-9, 'D: chart glide path on the final');
fprintf('test_insert_slopes: OK (B %.2f %%, final %.2f %%, X at %.2f NM)\n', s(2).slope, s(4).slope, dIns/NM);
