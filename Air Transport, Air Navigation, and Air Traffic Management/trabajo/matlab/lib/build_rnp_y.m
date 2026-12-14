function [wpR, cumR, turns] = build_rnp_y(anoza, toppu, thr, Y, iasNoLimitKt, ...
                                          altMaxDefault, iasMaxDefault)
% RNP approach from the end of the arrival (toppu) through an IAF reached by
% an assumed ATC direct (no published link). The IAF is flown over and the
% reversal towards the next fix is a turn at the IAF limits (turn_to_fix,
% aux points IAF+k every TURN_STEP_DEG, the last one where the DF starts).
% Y.rf is the RF arc. ANOZA only gives the inbound leg of the fly-by turn at
% TOPPU and is dropped after it.
% Input:  anoza, toppu, thr = fixes of the ILS route (lat, lon, alt_chart,
%         ias_chart, desc); Y = chart data (main_star_app): P = rows IAF to FAF
%         {name, lat, lon, alt min, IAS max, desc, alt max}; rf = struct(centre
%         = {lat, lon}, r_nm, from, to, right); toppu_desc (sprintf of the
%         chart and the link minima); thr_desc; thr_ias_kt (IAS max coded at
%         the MAPt, NaN = none); iasNoLimitKt = IAS of a turn
%         with no chart limit; defaults (ft, kt)
% Output: wpR = limits and distance remaining to the threshold; cumR = same
%         points with distance flown from the start; turns = turn table
%         (fly-by turns and the reversal at the IAF, anticipation 0)
C = constants();
cLat = dms2deg(Y.rf.centre{1});
cLon = dms2deg(Y.rf.centre{2});
iA = find(strcmp(Y.P(:,1), Y.rf.from));
iB = strcmp(Y.P(:,1), Y.rf.to);
[~, bA] = orto_distazi(cLat, cLon, dms2deg(Y.P{iA,2}), dms2deg(Y.P{iA,3}));
[~, bB] = orto_distazi(cLat, cLon, dms2deg(Y.P{iB,2}), dms2deg(Y.P{iB,3}));
ARC = add_arc_points(cLat, cLon, Y.rf.r_nm, bA, bB, Y.rf.right, C.TURN_STEP_DEG, 'ARC', ...
                     Y.P{iA,4}, Y.P{iA,5}, 'Aux. arco RF');
toppuAlt = max(toppu.alt_chart, Y.P{1,4});
head = [ {anoza.name, anoza.lat, anoza.lon, anoza.alt_chart, anoza.ias_chart, anoza.desc, NaN}; ...
         {toppu.name, toppu.lat, toppu.lon, toppuAlt, toppu.ias_chart, ...
          sprintf(Y.toppu_desc, toppu.alt_chart, toppuAlt), NaN}; ...
         Y.P(1,:) ];
tail = [ Y.P(2:iA,:); [ARC, repmat({NaN}, size(ARC,1), 1)]; Y.P(iA+1:end,:); ...
         {thr.name, thr.lat, thr.lon, thr.alt_chart, Y.thr_ias_kt, Y.thr_desc, NaN} ];
w0 = apply_chart_limits(build_procedure([head; tail]), altMaxDefault, iasMaxDefault);
tas = flyby_tas(w0, iasNoLimitKt, iasMaxDefault);
iI = size(head, 1);
[REV, revT] = reversal(w0(iI-1:iI+1), tas(iI));
PR = [head; [REV, repmat({NaN}, size(REV,1), 1)]; tail];
wpR = build_procedure(PR);
w0 = apply_chart_limits(wpR, altMaxDefault, iasMaxDefault);
tas = flyby_tas(w0, iasNoLimitKt, iasMaxDefault);
tas(iI) = NaN;   % the IAF is flown over: its turn is the reversal above
[wpR, turns] = add_flyby_turns(wpR, tas, [w0.ias_max]);
turns = [turns; revT];
[~, o] = sort(cellfun(@(n) find(strcmp(PR(:,1), n), 1), cellstr(turns.Fijo)));
turns = turns(o,:);
wpR = wpR(~strcmp({wpR.name}, anoza.name));   % the approach starts where the turn at TOPPU starts
wpR = route_distances(wpR);
cumR = wpR;
wpR = to_remaining_dist(wpR);
wpR = apply_chart_limits(wpR, altMaxDefault, iasMaxDefault);
for i = 1:numel(cumR)
    cumR(i).alt_min = wpR(i).alt_min;
    cumR(i).alt_max = wpR(i).alt_max;
    cumR(i).ias_max = wpR(i).ias_max;
end
end

function [R, T] = reversal(w, tasKt)
% Fly-over of w(2), inbound from w(1), and turn of radius TAS^2/(g tan bank)
% until the tangent passes through w(3), to the side with the shorter path.
% Output: R = aux rows w(2).name+k (the last one ends the turn); T = turn row
C = constants();
fix = w(2);
nxt = w(3);
ias = fix.ias_max;
r = (tasKt*C.KTS2MPS)^2 / (C.G*tand(C.TURN_BANK_DEG));
[~, ~, bBack] = orto_distazi(w(1).lat, w(1).lon, fix.lat, fix.lon);
crsIn = mod(bBack + 180, 360);
dVertex = orto_distazi(fix.lat, fix.lon, nxt.lat, nxt.lon);
label = ['Aux. inversión tras sobrevolar ' fix.name];
flown = Inf;
for side = [true, false]   % the side with the shorter turn + DF
    [Rs, la, lo, sp, be] = turn_to_fix(fix.lat, fix.lon, crsIn, r, side, nxt.lat, nxt.lon, ...
                                       C.TURN_STEP_DEG, [fix.name '+'], NaN, ias, label);
    fl = r*deg2rad(sp) + orto_distazi(la, lo, nxt.lat, nxt.lon);
    if fl < flown
        flown = fl;
        R = Rs;
        eLat = la;
        eLon = lo;
        span = sp;
        bExit = be;
        right = side;
    end
end
R(end+1,:) = {sprintf('%s+%d', fix.name, size(R,1)+1), eLat, eLon, NaN, ias, ...
              sprintf('Fin de la inversión, DF a %s; %s, %.0f°', nxt.name, label, bExit)};
DEC_DEG = 3;
DEC_NM = 4;
DEC_SAVED = 5;   % as add_flyby_turns
T = table(string(fix.name), round((2*right - 1)*span, DEC_DEG), ias, round(tasKt, DEC_DEG), ...
          round(r*C.M2NM, DEC_NM), 0, size(R,1), round((dVertex - flown)*C.M2NM, DEC_SAVED), ...
          'VariableNames', {'Fijo', ...
          'Cambio de derrota (°)', 'IAS máxima (kt)', 'TAS (kt)', 'Radio (NM)', 'Anticipación (NM)', ...
          'Puntos auxiliares', 'Ahorro (NM)'});
end
