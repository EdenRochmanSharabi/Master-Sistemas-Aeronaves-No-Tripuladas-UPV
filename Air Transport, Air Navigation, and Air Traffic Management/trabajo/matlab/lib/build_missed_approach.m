function wp_missed = build_missed_approach(thr, MA, altMaxDefault, iasMaxDefault)
% Missed approach: climb on the final approach track (thr.track) at MA.grad
% up to MA.turn_alt_ft (CA), turn at MA.ias_kt (turn_to_fix) and direct to
% the hold fix. The gradient goes on through the turn up to the hold fix;
% MA.hold_alt_ft is the hold altitude (a ceiling), not a crossing minimum.
% Input:  thr = threshold fix (name, lat, lon, alt_chart, ias_chart, track,
%         with the distances of route_distances); MA = chart data (main_star_app):
%         grad, turn_alt_ft, ias_kt, left (turn side), hold_alt_ft, hold_fix =
%         {name, lat, lon}, crs_txt (course as printed); defaults (ft, kt)
% Output: wp_missed = THR21, CA point, turn aux points MATn, MATEND and the hold
%         fix with limits (apply_restrictions) and distances from the threshold
C = constants();
crs = thr.track;
dCA = (MA.turn_alt_ft - thr.alt_chart) / MA.grad * C.FT2M;
[aLat, aLon] = orto_reckon(thr.lat, thr.lon, dCA, crs);
rTurn = (MA.ias_kt*C.KTS2MPS)^2 / (C.G*tand(C.TURN_BANK_DEG));
[TURN, tLat, tLon] = turn_to_fix(aLat, aLon, crs, rTurn, ~MA.left, dms2deg(MA.hold_fix{2}), dms2deg(MA.hold_fix{3}), ...
                                 C.TURN_STEP_DEG, 'MAT', NaN, MA.ias_kt, 'Aux. viraje');
side = 'der.'; if MA.left, side = 'izq.'; end
caName = sprintf('CA%d', MA.turn_alt_ft);
M = [ {thr.name, thr.lat, thr.lon, thr.alt_chart, thr.ias_chart, 'MAPt', NaN}; ...
      {caName, aLat, aLon, MA.turn_alt_ft, NaN, sprintf('CA %s hasta %d ft (%.1f %%), viraje %s', MA.crs_txt, MA.turn_alt_ft, 100*MA.grad, side), NaN}; ...
      [TURN, repmat({NaN}, size(TURN,1), 1)]; ...
      {'MATEND', tLat, tLon, NaN, MA.ias_kt, sprintf('Fin del viraje %s, DF a %s', side, MA.hold_fix{1}), NaN}; ...
      {MA.hold_fix{:}, NaN, MA.ias_kt, sprintf('DF, aprox. frustrada, espera a %d ft', MA.hold_alt_ft), MA.hold_alt_ft} ];
wp_missed = apply_restrictions(route_distances(build_procedure(M)), thr.alt_chart, MA.grad, MA.hold_fix{1}, altMaxDefault, iasMaxDefault);
for i = 1:numel(wp_missed), wp_missed(i).alt_min = min(wp_missed(i).alt_min, MA.hold_alt_ft); end
end
