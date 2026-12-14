% TEST_COMPUTEWT  Wind triangle of one leg flown at constant heading: with no
% wind GS = TAS and the aircraft reaches the fix; a pure tailwind adds to the
% TAS on the same track and overshoots the fix along it; a crosswind from the
% left drifts the track right by atan(W/TAS) with GS = sqrt(TAS^2 + W^2).
% Run: matlab -batch "cd matlab; test_computeWT"
here = fileparts(mfilename('fullpath'));
lib = fullfile(here, '..', 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','geo'));
C = constants();
TAS = 450;
W = 50;
TOL_KT = 1e-6;
TOL_DEG = 1e-6;
TOL_M = 1;
LAT1 = 0;
LON1 = 0;
LAT2 = 1;
LON2 = 0;   % leg due north along a meridian
[d, crs] = orto_distazi(LAT1, LON1, LAT2, LON2);

[gs, trk, la, lo] = computeWT(LAT1, LON1, LAT2, LON2, 0, 0, TAS);
assert(abs(gs - TAS) < TOL_KT, 'no wind: GS %.3f kt, expected TAS', gs);
assert(abs(mod(trk - crs + 180, 360) - 180) < TOL_DEG, 'no wind: track %.4f°, expected the course', trk);
assert(orto_distazi(la, lo, LAT2, LON2) < TOL_M, 'no wind: the leg must end at the fix');

[gs, trk, la, lo] = computeWT(LAT1, LON1, LAT2, LON2, W, crs + 180, TAS);   % wind from behind
assert(abs(gs - (TAS + W)) < TOL_KT, 'tailwind: GS %.3f kt, expected %g', gs, TAS + W);
assert(abs(mod(trk - crs + 180, 360) - 180) < TOL_DEG, 'tailwind: track %.4f° off the course', trk);
over = orto_distazi(LAT2, LON2, la, lo);
assert(abs(over - d*W/TAS) < TOL_M, 'tailwind: overshoot %.1f m, expected %.1f m', over, d*W/TAS);

[gs, trk] = computeWT(LAT1, LON1, LAT2, LON2, W, crs - 90, TAS);              % wind from the left (west)
assert(abs(gs - hypot(TAS, W)) < TOL_KT, 'crosswind: GS %.3f kt, expected %.3f', gs, hypot(TAS, W));
assert(abs(trk - mod(crs + atand(W/TAS), 360)) < TOL_DEG, ...
       'crosswind: track %.4f°, expected %.4f°', trk, crs + atand(W/TAS));
fprintf('test_computeWT: OK (crosswind drift %.2f°, tailwind overshoot %.2f NM)\n', atand(W/TAS), over/C.NM2M);
