function [out, T] = add_flyby_turns(wp, tasKt, iasKt)
% Replaces each fly-by fix whose track change exceeds FLYBY_MIN_TURN_DEG by
% the arc tangent to both legs, radius TAS^2/(g tan BANK_DEG). The arc
% midpoint (on the bisector) keeps the fix name, fields and limits; the aux
% points FIX-k (before) and FIX+k (after), every ARC_STEP_DEG from the
% midpoint and ending at the tangent points, have no altitude limit and the
% IAS limit iasKt of the fix (NaN: field left as copied).
% Input:  wp = struct array (name, lat, lon, desc; alt_chart, alt_max_chart,
%         ias_chart if a procedure); tasKt, iasKt = one value per fix;
%         tasKt NaN = no fly-by (fly-over, RF, CA/DF). First and last fixes are kept.
% Output: out = wp with the arcs inserted; T = one row per turn (delta, TAS, r,
%         anticipation, aux points, saving 2a - r·delta against the vertex)
FLYBY_MIN_TURN_DEG = 30; BANK_DEG = 25; ARC_STEP_DEG = 5;
G = 9.80665; KTS2MPS = 1852/3600; M2NM = 1/1852;
n = numel(wp); dTrk = zeros(1, n); r = zeros(1, n); ant = zeros(1, n);
for i = 2:n-1
    if isnan(tasKt(i)), continue; end
    [~, ~, bBack] = orto_distazi(wp(i-1).lat, wp(i-1).lon, wp(i).lat, wp(i).lon);
    [~, crsOut] = orto_distazi(wp(i).lat, wp(i).lon, wp(i+1).lat, wp(i+1).lon);
    d = mod(crsOut - bBack, 360) - 180;   % bBack = inbound course + 180; right turn > 0
    if abs(d) <= FLYBY_MIN_TURN_DEG, continue; end
    dTrk(i) = d; r(i) = (tasKt(i)*KTS2MPS)^2 / (G*tand(BANK_DEG)); ant(i) = r(i)*tand(abs(d)/2);
end
for i = 1:n-1
    s = orto_distazi(wp(i).lat, wp(i).lon, wp(i+1).lat, wp(i+1).lon);
    assert(ant(i) + ant(i+1) <= s, 'add_flyby_turns: turns at %s and %s overlap (%.2f + %.2f > %.2f NM)', ...
           wp(i).name, wp(i+1).name, ant(i)*M2NM, ant(i+1)*M2NM, s*M2NM);
end
out = wp([]); T = table();
for i = 1:n
    if dTrk(i) == 0, out(end+1) = wp(i); continue; end %#ok<AGROW>
    P = turn_points(wp(i-1), wp(i), wp(i+1), dTrk(i), r(i), ant(i), iasKt(i), ARC_STEP_DEG);
    out = [out, P]; %#ok<AGROW>
    saved = (2*ant(i) - r(i)*deg2rad(abs(dTrk(i))))*M2NM;
    T = [T; table(string(wp(i).name), dTrk(i), iasKt(i), tasKt(i), r(i)*M2NM, ant(i)*M2NM, numel(P) - 1, saved, ...
         'VariableNames', {'fijo', 'delta_derrota_deg', 'ias_max_kt', 'tas_kt', 'radio_NM', 'anticipacion_NM', ...
                           'puntos_aux', 'ahorro_NM'})]; %#ok<AGROW>
    fprintf(2, '%s [devlog] add_flyby_turns.turn fix=%s dtrk=%.1f tas=%.0f r_nm=%.2f ant_nm=%.2f aux=%d saved_nm=%.3f\n', ...
            char(datetime('now', 'Format', 'HH:mm:ss')), wp(i).name, dTrk(i), tasKt(i), r(i)*M2NM, ant(i)*M2NM, ...
            numel(P) - 1, saved);
end
end

function P = turn_points(prev, fix, next, dTrk, r, ant, ias, stepDeg)
% Aux points before the midpoint copy the previous fix (fields of the inbound leg).
[~, ~, bBack] = orto_distazi(prev.lat, prev.lon, fix.lat, fix.lon);
[~, crsOut] = orto_distazi(fix.lat, fix.lon, next.lat, next.lon);
right = dTrk > 0;
[t1Lat, t1Lon] = orto_reckon(fix.lat, fix.lon, ant, bBack);
[t2Lat, t2Lon] = orto_reckon(fix.lat, fix.lon, ant, crsOut);
[~, ~, crsT1] = orto_distazi(fix.lat, fix.lon, t1Lat, t1Lon);
[cLat, cLon] = orto_reckon(t1Lat, t1Lon, r, mod(crsT1 + 90*sign(dTrk), 360));
[~, b1] = orto_distazi(cLat, cLon, t1Lat, t1Lon);
[~, b2] = orto_distazi(cLat, cLon, t2Lat, t2Lon);
[~, bm] = orto_distazi(cLat, cLon, fix.lat, fix.lon);
A = add_arc_points(cLat, cLon, r/1852, bm, b1, ~right, stepDeg, [fix.name '-'], NaN, ias);
B = add_arc_points(cLat, cLon, r/1852, bm, b2, right, stepDeg, [fix.name '+'], NaN, ias);
A(end+1,:) = {sprintf('%s-%d', fix.name, size(A,1)+1), t1Lat, t1Lon, NaN, ias, sprintf('Aux. arco RF, %.0f°', b1)};
B(end+1,:) = {sprintf('%s+%d', fix.name, size(B,1)+1), t2Lat, t2Lon, NaN, ias, sprintf('Aux. arco RF, %.0f°', b2)};
mid = fix;
[mid.lat, mid.lon] = orto_reckon(cLat, cLon, r, bm);
mid.desc = sprintf('%s; viraje de paso de %.0f° (r = %.2f NM), punto medio del arco; fijo de carta: lat %.6f, lon %.6f', ...
                   fix.desc, abs(dTrk), r/1852, fix.lat, fix.lon);
P = [aux_rows(prev, flipud(A), fix.name), mid, aux_rows(fix, B, fix.name)];
end

function P = aux_rows(base, R, fixName)
P = repmat(base, 1, size(R, 1));
for k = 1:size(R, 1)
    P(k).name = R{k,1}; P(k).lat = R{k,2}; P(k).lon = R{k,3};
    P(k).desc = strrep(R{k,6}, 'Aux. arco RF', ['Aux. viraje de paso ' fixName]);
    if isfield(base, 'alt_chart')
        P(k).alt_chart = NaN; P(k).alt_max_chart = NaN; P(k).ias_chart = R{k,5};
    end
end
end
