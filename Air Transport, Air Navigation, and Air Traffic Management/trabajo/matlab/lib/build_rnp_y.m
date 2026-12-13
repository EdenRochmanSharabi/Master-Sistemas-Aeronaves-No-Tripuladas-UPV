function [wpR, cumR, turns] = build_rnp_y(anoza, toppu, thr, iasNoLimitKt, altMaxDefault, iasMaxDefault)
% RNP Y RWY 21 (non-precision, IAC 21RNPY-3, AIRAC AMDT 001/2026) from TOPPU.
% The link TOPPU -> GINTU (IAF) is NOT published: ATC instructions are
% assumed. BG217 -> BG216 is an RF arc. ANOZA only gives the inbound leg of
% the fly-by turn at TOPPU and is dropped after it.
% Input:  anoza, toppu, thr = fixes of the ILS route (lat, lon, alt_chart,
%         ias_chart, desc); iasNoLimitKt = IAS of a turn with no chart limit;
%         defaults (ft, kt)
% Output: wpR = limits and distance remaining to THR21; cumR = same points
%         with distance flown from the start; turns = fly-by turn table
cLat = dms2deg('320504.6N'); cLon = dms2deg('0345310.0E'); rArc = 2.55;   % centre BG999
RF_STEP = 5;   % deg between aux points of the RF arc
ARC_ALT_FT = 1200; ARC_IAS_KT = 185;   % limits of BG217, the arc and BG216
GINTU_ALT_FT = 6000;                   % IAF, at or above: also the TOPPU minimum of this link
BG217 = {'320503.8N', '0345610.0E'}; BG216 = {'320350.7N', '0345547.7E'};
[~, bA] = orto_distazi(cLat, cLon, dms2deg(BG217{1}), dms2deg(BG217{2}));
[~, bB] = orto_distazi(cLat, cLon, dms2deg(BG216{1}), dms2deg(BG216{2}));
ARC = add_arc_points(cLat, cLon, rArc, bA, bB, true, RF_STEP, 'ARC', ARC_ALT_FT, ARC_IAS_KT, 'Aux. arco RF');
toppuAlt = max(toppu.alt_chart, GINTU_ALT_FT);
toppuDesc = sprintf('TF 209.0T (carta: mín. %d; mín. %d para enlazar con GINTU, supuesto); DCT GINTU supuesto', ...
                    toppu.alt_chart, toppuAlt);
PR = [ {anoza.name, anoza.lat, anoza.lon, anoza.alt_chart, anoza.ias_chart, anoza.desc, NaN}; ...
       {toppu.name, toppu.lat, toppu.lon, toppuAlt, toppu.ias_chart, toppuDesc, NaN}; ...
 {'GINTU', '320448N',   '0350958E',   GINTU_ALT_FT, NaN, 'IAF RNP Y 21 (enlace ATC desde TOPPU, supuesto)', NaN; ...
  'RABIN', '320732N',   '0350721E',   4000, NaN, 'TF 320.8T',                 NaN; ...
  'OFFIK', '321131.5N', '0350048.2E', 3500, NaN, 'TF 305.7T',                 NaN; ...
  'VATAT', '321300.0N', '0345613.0E', 3500, 210, 'TF 290.7T',                 NaN; ...
  'NAMIM', '320915N',   '0345609E',   2500, 185, 'IF, TF 180.9T',             NaN; ...
  'BG217', BG217{:}, ARC_ALT_FT, ARC_IAS_KT, 'TF 179.5T',                     NaN}; ...
 [ARC, repmat({NaN},size(ARC,1),1)]; ...
 {'BG216', BG216{:}, ARC_ALT_FT, ARC_IAS_KT, sprintf('FAF, arco RF der., r = %.2f NM', rArc), NaN; ...
  'THR21', thr.lat, thr.lon, thr.alt_chart, thr.ias_chart, 'MAPt, TF 208.8T', NaN}];
wpR = build_procedure(PR);
w0 = apply_chart_limits(wpR, altMaxDefault, iasMaxDefault);
tas = flyby_tas(w0, iasNoLimitKt, iasMaxDefault);
tas(strcmp({wpR.name}, 'GINTU')) = NaN;   % 170° reversal after the assumed ATC direct: no coded fly-by
[wpR, turns] = add_flyby_turns(wpR, tas, [w0.ias_max]);
wpR = wpR(~strcmp({wpR.name}, anoza.name));   % the approach starts where the turn at TOPPU starts
wpR = route_distances(wpR); cumR = wpR;
wpR = to_remaining_dist(wpR);
wpR = apply_chart_limits(wpR, altMaxDefault, iasMaxDefault);
for i = 1:numel(cumR), cumR(i).alt_min = wpR(i).alt_min; cumR(i).alt_max = wpR(i).alt_max; cumR(i).ias_max = wpR(i).ias_max; end
end
