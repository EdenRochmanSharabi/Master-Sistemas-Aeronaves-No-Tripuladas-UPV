function wp_missed = build_missed_approach(thr, altMaxDefault, iasMaxDefault)
% Missed approach ILS / RNP Y RWY 21 (IAC-21ILS-4): course 204M (= final
% approach track, VAR 5E) to 1000 ft at 4.5 %, then LEFT turn at max 190 KIAS
% to GEMDA 5000 and hold. The 4.5 % climb goes on through the turn up to
% GEMDA; 5000 ft is the hold altitude (a ceiling), not a crossing minimum.
% Input:  thr = threshold fix (name, lat, lon, alt_chart, ias_chart, track,
%         with the distances of route_distances); defaults (ft, kt)
% Output: wp_missed = THR21, CA1000, turn aux points MATn, MATEND, GEMDA with
%         limits (apply_restrictions) and distances from THR21
MA_GRAD = 0.045; MA_TURN_ALT = 1000; MA_HOLD_ALT = 5000; MA_IAS = 190;
MA_BANK = 25;   % deg, assumed bank of the turn
MA_STEP = 5;    % deg between aux points of the turn
C = constants();
gem = {'GEMDA','320326N','0345948E',NaN,MA_IAS,sprintf('DF, aprox. frustrada, espera a %d ft', MA_HOLD_ALT),MA_HOLD_ALT};
crs = thr.track;
dCA = (MA_TURN_ALT - thr.alt_chart) / MA_GRAD * C.FT2M;
[aLat, aLon] = orto_reckon(thr.lat, thr.lon, dCA, crs);
rTurn = (MA_IAS*C.KTS2MPS)^2 / (C.G*tand(MA_BANK));
[cLat, cLon] = orto_reckon(aLat, aLon, rTurn, mod(crs-90, 360));
[dG, bG] = orto_distazi(cLat, cLon, dms2deg(gem{2}), dms2deg(gem{3}));
bExit = mod(bG + acosd(rTurn/dG), 360);   % centre bearing where the tangent hits GEMDA
[tLat, tLon] = orto_reckon(cLat, cLon, rTurn, bExit);
TURN = add_arc_points(cLat, cLon, rTurn/C.NM2M, mod(crs+90, 360), bExit, false, MA_STEP, 'MAT', NaN, MA_IAS, 'Aux. viraje');
M = [ {thr.name, thr.lat, thr.lon, thr.alt_chart, thr.ias_chart, 'MAPt', NaN}; ...
      {'CA1000', aLat, aLon, MA_TURN_ALT, NaN, sprintf('CA 204°M hasta %d ft (%.1f %%), viraje izq.', MA_TURN_ALT, 100*MA_GRAD), NaN}; ...
      [TURN, repmat({NaN}, size(TURN,1), 1)]; ...
      {'MATEND', tLat, tLon, NaN, MA_IAS, 'Fin del viraje izq., DF a GEMDA', NaN}; gem ];
wp_missed = apply_restrictions(route_distances(build_procedure(M)), thr.alt_chart, MA_GRAD, 'GEMDA', altMaxDefault, iasMaxDefault);
for i = 1:numel(wp_missed), wp_missed(i).alt_min = min(wp_missed(i).alt_min, MA_HOLD_ALT); end
end
