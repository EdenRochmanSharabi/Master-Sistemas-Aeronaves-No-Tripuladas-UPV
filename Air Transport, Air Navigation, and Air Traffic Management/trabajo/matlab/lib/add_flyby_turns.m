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
%         anticipation, aux points, saving 2a - r·delta against the vertex),
%         Spanish headers with units, rounded for the VIRAJES-*.xlsx sheets
FLYBY_MIN_TURN_DEG = 30;
C = constants();
G = C.G;
KTS2MPS = C.KTS2MPS;
M2NM = C.M2NM;
BANK_DEG = C.TURN_BANK_DEG;
ARC_STEP_DEG = C.TURN_STEP_DEG;
DEC_DEG = 3;
DEC_NM = 4;
DEC_SAVED = 5;   % three more than the report prints
n = numel(wp);
dTrk = zeros(1, n);
r = zeros(1, n);
ant = zeros(1, n);
for i = 2:n-1
    if isnan(tasKt(i))
        continue;
    end
    [~, ~, bBack] = orto_distazi(wp(i-1).lat, wp(i-1).lon, wp(i).lat, wp(i).lon);
    [~, crsOut] = orto_distazi(wp(i).lat, wp(i).lon, wp(i+1).lat, wp(i+1).lon);
    d = mod(crsOut - bBack, 360) - 180;   % bBack = inbound course + 180; right turn > 0
    if abs(d) <= FLYBY_MIN_TURN_DEG
        continue;
    end
    dTrk(i) = d;
    r(i) = (tasKt(i)*KTS2MPS)^2 / (G*tand(BANK_DEG));
    ant(i) = r(i)*tand(abs(d)/2);
end
for i = 1:n-1
    s = orto_distazi(wp(i).lat, wp(i).lon, wp(i+1).lat, wp(i+1).lon);
    assert(ant(i) + ant(i+1) <= s, ...
           'add_flyby_turns: turns at %s and %s overlap (%.2f + %.2f > %.2f NM)', ...
           wp(i).name, wp(i+1).name, ant(i)*M2NM, ant(i+1)*M2NM, s*M2NM);
end
out = wp([]);
T = table();
for i = 1:n
    if dTrk(i) == 0
        out(end+1) = wp(i); %#ok<AGROW>
        continue;
    end
    P = turn_points(wp(i-1), wp(i), wp(i+1), dTrk(i), r(i), ant(i), iasKt(i), ARC_STEP_DEG);
    out = [out, P]; %#ok<AGROW>
    saved = (2*ant(i) - r(i)*deg2rad(abs(dTrk(i))))*M2NM;
    T = [T; table(string(wp(i).name), round(dTrk(i), DEC_DEG), iasKt(i), round(tasKt(i), DEC_DEG), ...
         round(r(i)*M2NM, DEC_NM), ...
         round(ant(i)*M2NM, DEC_NM), numel(P) - 1, round(saved, DEC_SAVED), 'VariableNames', {'Fijo', ...
         'Cambio de derrota (°)', 'IAS máxima (kt)', 'TAS (kt)', 'Radio (NM)', 'Anticipación (NM)', ...
         'Puntos auxiliares', 'Ahorro (NM)'})]; %#ok<AGROW>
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
label = ['Aux. viraje de paso ' fix.name];
C = constants();
A = add_arc_points(cLat, cLon, r/C.NM2M, bm, b1, ~right, stepDeg, [fix.name '-'], NaN, ias, label);
B = add_arc_points(cLat, cLon, r/C.NM2M, bm, b2, right, stepDeg, [fix.name '+'], NaN, ias, label);
A(end+1,:) = {sprintf('%s-%d', fix.name, size(A,1)+1), t1Lat, t1Lon, NaN, ias, sprintf('%s, %.0f°', label, b1)};
B(end+1,:) = {sprintf('%s+%d', fix.name, size(B,1)+1), t2Lat, t2Lon, NaN, ias, sprintf('%s, %.0f°', label, b2)};
mid = fix;
[mid.lat, mid.lon] = orto_reckon(cLat, cLon, r, bm);
mid.desc = sprintf(['%s; viraje de paso de %.0f° (r = %.2f NM), punto medio del arco; ' ...
                    'fijo de carta: lat %.6f, lon %.6f'], ...
                   fix.desc, abs(dTrk), r/C.NM2M, fix.lat, fix.lon);
P = [aux_rows(prev, flipud(A)), mid, aux_rows(fix, B)];
end

function P = aux_rows(base, R)
P = repmat(base, 1, size(R, 1));
for k = 1:size(R, 1)
    P(k).name = R{k,1};
    P(k).lat = R{k,2};
    P(k).lon = R{k,3};
    P(k).desc = R{k,6};
    if isfield(base, 'alt_chart')
        P(k).alt_chart = NaN;
        P(k).alt_max_chart = NaN;
        P(k).ias_chart = R{k,5};
    end
end
end
