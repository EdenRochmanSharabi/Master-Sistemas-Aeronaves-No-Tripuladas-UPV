% TEST_TURN_TO_FIX  A turn of radius r from a point on course 000° to a fix
% behind it (as the missed approach turn to GEMDA): every aux point is at r from the centre, 5° apart,
% the turn ends where the course to the fix is the tangent of the arc, and a
% right turn bends right (left turn: mirror image). A fix inside the turn is rejected.
% Run: matlab -batch "cd matlab; test_turn_to_fix"
here = fileparts(mfilename('fullpath'));
lib = fullfile(here, '..', 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','geo'));
C = constants();
R_M = 4000;
STEP = 5;
TOL_M = 2;
TOL_DEG = 0.05;
FIX = [-0.05, 0];   % 3 NM behind the start, on its course: a reversal of more than 180°
for right = [true, false]
    fx = FIX;
    [P, la, lo, span, bExit] = turn_to_fix(0, 0, 0, R_M, right, fx(1), fx(2), STEP, 'T', NaN, 200, 'aux');
    s = 2*right - 1;
    [cLa, cLo] = orto_reckon(0, 0, R_M, 90*s);
    rr = cellfun(@(a, b) orto_distazi(cLa, cLo, a, b), P(:,2), P(:,3));
    assert(all(abs(rr - R_M) < TOL_M) && abs(orto_distazi(cLa, cLo, la, lo) - R_M) < TOL_M, 'points on the circle');
    assert(size(P, 1) == ceil(span/STEP - 0.01) - 1, 'aux points every %d°', STEP);
    [~, tangent] = orto_distazi(cLa, cLo, la, lo);
    tangent = mod(tangent + 90*s, 360);
    [~, toFix] = orto_distazi(la, lo, fx(1), fx(2));
    assert(abs(mod(toFix - tangent + 180, 360) - 180) < TOL_DEG, 'the course to the fix is the tangent at the end');
    assert(span > 180, 'a fix behind needs a reversal (%.1f°)', span);
    [~, b1] = orto_distazi(cLa, cLo, P{1,2}, P{1,3});
    assert(abs(mod(s*(b1 - mod(-90*s, 360)), 360) - STEP) < TOL_DEG, 'first aux point %d° into the turn', STEP);
    assert(abs(mod(bExit - tangent + 90*s + 180, 360) - 180) < TOL_DEG, 'bExit is the bearing of the end point');
end
try
    turn_to_fix(0, 0, 0, R_M, true, 0, R_M/2/C.NM2M/60, STEP, 'T', NaN, 200, 'aux');
    ok = false;
catch
    ok = true;
end
assert(ok, 'a fix inside the turn circle must be rejected');
fprintf('test_turn_to_fix: OK (span %.1f°, %d aux points)\n', span, size(P, 1));
