function [R, eLat, eLon, span, bExit] = turn_to_fix(lat, lon, crs, r_m, right, toLat, toLon, ...
                                                    stepDeg, prefix, altMin, iasMax, label)
% Turn of radius r_m that starts at (lat, lon) on course crs and ends where
% its tangent passes through the fix (toLat, toLon), as a DF leg after the turn.
% Input:  lat, lon, crs (deg); r_m (m); right = true for a right turn;
%         toLat, toLon = fix to proceed direct to; stepDeg, prefix, altMin,
%         iasMax, label = aux points, as in add_arc_points
% Output: R = aux points of the arc (add_arc_points rows); eLat, eLon = end of
%         the turn; span = turned angle (deg); bExit = bearing of the end
%         point from the centre (deg)
s = 2*right - 1;
[cLat, cLon] = orto_reckon(lat, lon, r_m, mod(crs + 90*s, 360));
[d, b] = orto_distazi(cLat, cLon, toLat, toLon);
assert(d > r_m, 'turn_to_fix: the fix is inside the turn (%.0f m < r = %.0f m)', d, r_m);
bStart = mod(crs - 90*s, 360);
bExit = mod(b - s*acosd(r_m/d), 360);
[eLat, eLon] = orto_reckon(cLat, cLon, r_m, bExit);
span = mod(s*(bExit - bStart), 360);
C = constants();
R = add_arc_points(cLat, cLon, r_m/C.NM2M, bStart, bExit, right, stepDeg, prefix, altMin, iasMax, ...
                   label);
end
