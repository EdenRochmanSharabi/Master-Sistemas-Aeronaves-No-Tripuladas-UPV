function [wpR, cumR, turns] = build_rnp_y(iaf, thr, Y, iasNoLimitKt, altMaxDefault, iasMaxDefault)
% RNP approach from its IAF (the end fix of the arrival) to the threshold, as
% coded on the chart; fly-by turns as add_flyby_turns, Y.rf is the RF arc.
% Input:  iaf, thr = fixes of the ILS route (lat, lon, alt_chart, ias_chart,
%         alt_max_chart, desc); Y = chart data (main_star_app): P = rows after
%         the IAF to the FAF {name, lat, lon, alt min, IAS max, desc, alt max};
%         rf = struct(centre = {lat, lon}, r_nm, from, to, right); thr_desc;
%         thr_ias_kt (IAS max coded at the MAPt, NaN = none); iasNoLimitKt =
%         IAS of a turn with no chart limit; defaults (ft, kt)
% Output: wpR = limits and distance remaining to the threshold; cumR = same
%         points with distance flown from the IAF; turns = fly-by turn table
C = constants();
cLat = dms2deg(Y.rf.centre{1});
cLon = dms2deg(Y.rf.centre{2});
iA = find(strcmp(Y.P(:,1), Y.rf.from));
iB = strcmp(Y.P(:,1), Y.rf.to);
[~, bA] = orto_distazi(cLat, cLon, dms2deg(Y.P{iA,2}), dms2deg(Y.P{iA,3}));
[~, bB] = orto_distazi(cLat, cLon, dms2deg(Y.P{iB,2}), dms2deg(Y.P{iB,3}));
ARC = add_arc_points(cLat, cLon, Y.rf.r_nm, bA, bB, Y.rf.right, C.TURN_STEP_DEG, 'ARC', ...
                     Y.P{iA,4}, Y.P{iA,5}, 'Aux. arco RF');
PR = [ {iaf.name, iaf.lat, iaf.lon, iaf.alt_chart, iaf.ias_chart, iaf.desc, iaf.alt_max_chart}; ...
       Y.P(1:iA,:); [ARC, repmat({NaN}, size(ARC,1), 1)]; Y.P(iA+1:end,:); ...
       {thr.name, thr.lat, thr.lon, thr.alt_chart, Y.thr_ias_kt, Y.thr_desc, NaN} ];
wpR = build_procedure(PR);
w0 = apply_chart_limits(wpR, altMaxDefault, iasMaxDefault);
[wpR, turns] = add_flyby_turns(wpR, flyby_tas(w0, iasNoLimitKt, iasMaxDefault), [w0.ias_max]);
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
