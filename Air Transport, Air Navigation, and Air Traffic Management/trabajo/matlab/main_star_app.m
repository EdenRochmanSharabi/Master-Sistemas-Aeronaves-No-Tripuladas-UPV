% MAIN_STAR_APP  Arrival ERREZ1A (ZUKKO -> TOPPU) + ILS RWY 21 at LLBG
% (AIP Israel eAIP AIRAC 001/2026: TRANS 21-26 of 18 MAY 23, IAC-21ILS-4 of 31 OCT 24).
clear; clc;
here = fileparts(mfilename('fullpath'));
lib  = fullfile(here, '..', 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','geo'), fullfile(lib,'kgbx-lib','kml'), fullfile(lib,'kgbx-lib','bada'));
NL = chart_no_limit(); ALT_MAX_DEFAULT = NL.alt_max_ft; IAS_MAX_DEFAULT = NL.ias_max_kt;
apd = readtable(fullfile(here,'data','apd_b738.csv'), 'TextType','string');
IAS_DESCENT = apd.ias_kt(apd.fase == "descent");   % kt, fly-by turns where the chart sets none above FL100
out = fullfile(here,'out');

% name, lat, lon, "at or above" alt (ft), max IAS (kt), description, max alt (ft)
% "@9000" in the chart is min = max = 9000; "-13000" is max only.
P = { ...
 'ZUKKO', '323342N',   '0335657E',   NaN,   NaN, 'IF, inicio de la ERREZ1A (máx. 13000)', 13000; ...
 'KONFO', '322542N',   '0340656E',   10000, NaN, 'TF 133.4T (10000-11000)',      11000; ...
 'ERREZ', '323301.1N', '0343259.9E', 9000,  NaN, 'TF 071.5T, viraje izq. (@9000)', 9000; ...
 'IVONA', '323604.3N', '0344400.0E', 9000,  NaN, 'TF 071.8T (@9000)',            9000; ...
 'RAPIV', '323512N',   '0345554E',   9000,  NaN, 'TF 094.9T, viraje der. (@9000)', 9000; ...
 'ALIQA', '323449.8N', '0350148.1E', 9000,  250, 'TF 094.9T (@9000, máx. 250)',  9000; ...
 'LEGOH', '323353.1N', '0351520.5E', 9000,  250, 'TF 094.9T (@9000, máx. 250)',  9000; ...
 'ANOZA', '321750.95N','0350452.30E',5000,  250, 'TF 209.0T, viraje der. (mín. 5000)', NaN; ...
 'TOPPU', '321507.8N', '0350306.5E', 4000,  250, 'TF 209.0T (mín. 4000); luego ATC (fallo com.: DCT GALGA)', NaN; ...
 'GALGA', '320925N',   '0345924E',   2600,  NaN, 'IF ILS 21 (mín. 2600)',        NaN; ...
 'BG074', '320736.81N','0345813.95E',2600,  NaN, 'FAP ILS 21 (7.4 DME BN)',      NaN; ...
 'THR21', '320105.25N','0345400.81E',183,   NaN, 'Umbral de la pista 21',        NaN};
wp = build_procedure(P);
w0 = apply_chart_limits(wp, ALT_MAX_DEFAULT, IAS_MAX_DEFAULT);
[wp, turns] = add_flyby_turns(wp, flyby_tas(w0, IAS_DESCENT, IAS_MAX_DEFAULT), [w0.ias_max]);
writetable(turns, fullfile(out,'VIRAJES-LLEGADA.xlsx'), 'Sheet', 'Virajes', 'WriteMode', 'replacefile');
wp = route_distances(wp);                 % distance flown along the whole path
wpCum = wp;                               % keep "flown" distance for the plots
wp = to_remaining_dist(wp);               % tables: distance remaining to THR21
wp = apply_chart_limits(wp, ALT_MAX_DEFAULT, IAS_MAX_DEFAULT);

iT = find(strcmp({wp.name},'TOPPU')); iG = find(strcmp({wp.name},'GALGA'));
wp_llegada = wp(1:iT);                    % STAR/transition phase
wp_apr     = wp(iT:end);                  % approach phase (from TOPPU)
cum = wpCum; for i=1:numel(cum), cum(i).alt_min = wp(i).alt_min; cum(i).alt_max = wp(i).alt_max; end

% --- Missed approach (chart): course 204M to 1000 ft at 4.5 %, then LEFT turn
% (max 190 KIAS) to GEMDA 5000 and hold. 204M (VAR 5E) = final approach track.
% The 4.5 % climb goes on through the turn up to GEMDA; 5000 ft is the hold
% altitude (a ceiling, may be reached in the hold), not a crossing minimum.
MA_GRAD = 0.045; MA_TURN_ALT = 1000; MA_HOLD_ALT = 5000; MA_IAS = 190; MA_BANK = 25; MA_STEP = 5;
G = 9.80665; KTS2MPS = 1852/3600; FT2M = 0.3048;
thr = wpCum(strcmp({wpCum.name}, 'THR21'));
gem = {'GEMDA','320326N','0345948E',NaN,MA_IAS,sprintf('DF, aprox. frustrada, espera a %d ft', MA_HOLD_ALT),MA_HOLD_ALT};
crs = thr.track;
dCA = (MA_TURN_ALT - thr.alt_chart) / MA_GRAD * FT2M;
[aLat, aLon] = orto_reckon(thr.lat, thr.lon, dCA, crs);
rTurn = (MA_IAS*KTS2MPS)^2 / (G*tand(MA_BANK));
[cLat, cLon] = orto_reckon(aLat, aLon, rTurn, mod(crs-90, 360));
[dG, bG] = orto_distazi(cLat, cLon, dms2deg(gem{2}), dms2deg(gem{3}));
bExit = mod(bG + acosd(rTurn/dG), 360);   % centre bearing where the tangent hits GEMDA
[tLat, tLon] = orto_reckon(cLat, cLon, rTurn, bExit);
TURN = add_arc_points(cLat, cLon, rTurn/1852, mod(crs+90, 360), bExit, false, MA_STEP, 'MAT', NaN, MA_IAS, 'Aux. viraje');
M = [ {thr.name, thr.lat, thr.lon, thr.alt_chart, thr.ias_chart, 'MAPt', NaN}; ...
      {'CA1000', aLat, aLon, MA_TURN_ALT, NaN, sprintf('CA 204°M hasta %d ft (%.1f %%), viraje izq.', MA_TURN_ALT, 100*MA_GRAD), NaN}; ...
      [TURN, repmat({NaN}, size(TURN,1), 1)]; ...
      {'MATEND', tLat, tLon, NaN, MA_IAS, 'Fin del viraje izq., DF a GEMDA', NaN}; gem ];
wp_missed = apply_restrictions(route_distances(build_procedure(M)), thr.alt_chart, MA_GRAD, 'GEMDA', ALT_MAX_DEFAULT, IAS_MAX_DEFAULT);
for i = 1:numel(wp_missed), wp_missed(i).alt_min = min(wp_missed(i).alt_min, MA_HOLD_ALT); end

% --- Outputs ------------------------------------------------------------------
KML_COLOR_ARRIVAL  = 'ff0080ff';   % aabbggrr, opaque orange
KML_COLOR_ILS      = 'ff00ff00';   % opaque green
KML_COLOR_MISSED   = 'ffff00ff';   % opaque magenta
KML_COLOR_RNP      = 'ffffff00';   % opaque cyan
KML_COLOR_COMPLETE = 'ff0000ff';   % opaque red, as the no-wind en-route
attr = create_attr();
attr.label = 'LEMD-LLBG llegada ERREZ1A'; attr.edgecolor = KML_COLOR_ARRIVAL;
kmlwrite_polyline(wp_llegada, fullfile(out,'LEMD-LLBG-llegada.kml'), attr);
attr.label = 'LLBG ILS 21 aproximacion';  attr.edgecolor = KML_COLOR_ILS;
kmlwrite_polyline(wp_apr,     fullfile(out,'LEMD-LLBG-apr-ILS21.kml'), attr);
attr.label = 'LLBG ILS 21 frustrada';     attr.edgecolor = KML_COLOR_MISSED;
kmlwrite_polyline(wp_missed,  fullfile(out,'LEMD-LLBG-frustrada-ILS21.kml'), attr);
export_proc_table(fullfile(out,'LLEGADA-ERREZ1A'), wp_llegada, 'Distancia restante a THR21 (NM)');
export_proc_table(fullfile(out,'APR-ILS21'),       wp_apr,     'Distancia restante a THR21 (NM)');
export_proc_table(fullfile(out,'FRUSTRADA-ILS21'), wp_missed,  'Distancia total desde THR21 (NM)');
% --- Whole route LEMD-LLBG: SID + en-route (no wind) + ERREZ1A + ILS 21 ------
R = [];
for f = {'SID-NANDO3R', 'enroute-sinviento', 'LLEGADA-ERREZ1A', 'APR-ILS21'}
    T = readtable(fullfile(out, [f{1} '.xlsx']), 'VariableNamingRule', 'preserve', 'TextType', 'char');
    if ~ismember('Descripción', T.Properties.VariableNames), T.('Descripción') = repmat({''}, height(T), 1); end
    R = [R; T(:, {'Nombre', 'Latitud (°)', 'Longitud (°)', 'Descripción'})]; %#ok<AGROW>
end
isLink = [false; strcmp(R.Nombre(2:end), R.Nombre(1:end-1))];   % link fix ends one phase and starts the next
R = R(~isLink, :);
wpAll = struct('name', R.Nombre, 'lat', num2cell(R{:,2}), 'lon', num2cell(R{:,3}), 'alt', 0, 'desc', R{:,4});
attr = create_attr(); attr.label = 'LEMD-LLBG ruta completa (SID NANDO3R, en-ruta, ERREZ1A, ILS 21)';
attr.edgecolor = KML_COLOR_COMPLETE;
kmlwrite_polyline(wpAll, fullfile(out, 'LEMD-LLBG-completa.kml'), attr);

plot_vertical_limits(cum(1:iT),  'Llegada ERREZ1A – perfil vertical mín./máx.', fullfile(out,'LLEGADA-vertical.png'));
plot_vertical_limits(cum(iT:end),'ILS 21 – perfil vertical mín./máx.',          fullfile(out,'APR-ILS21-vertical.png'));

fprintf('Total ZUKKO->THR21: %.1f NM | llegada %.1f NM\n', wpCum(end).Total_dist/1852, wpCum(iT).Total_dist/1852);
for i=1:numel(wp), fprintf('%-6s trk %6.1f  d %5.1f NM  rest %5.1f  alt %5d-%5d  IAS<=%d\n', ...
   wp(i).name, wp(i).track, wp(i).dist/1852, wp(i).Total_dist/1852, wp(i).alt_min, wp(i).alt_max, wp(i).ias_max); end
fprintf('Frustrada THR21->GEMDA: %.1f NM\n', wp_missed(end).Total_dist/1852);
for i=1:numel(wp_missed), fprintf('%-6s trk %6.1f  d %5.2f NM  tot %5.2f  alt %5d  IAS<=%d\n', wp_missed(i).name, ...
   wp_missed(i).track, wp_missed(i).dist/1852, wp_missed(i).Total_dist/1852, wp_missed(i).alt_min, wp_missed(i).ias_max); end

% ============================ RNP Y RWY 21 (non-precision) ===================
% Link TOPPU -> GINTU (IAF) is NOT published: ATC instructions are assumed.
% Source: IAC 21RNPY-3 (AIRAC AMDT 001/2026). BG217 -> BG216 is an RF arc.
cLat = dms2deg('320504.6N'); cLon = dms2deg('0345310.0E'); rArc = 2.55;   % centre BG999
RF_STEP = 5;   % deg between aux points of the RF arc
ARC_ALT_FT = 1200; ARC_IAS_KT = 185;   % limits of BG217, the arc and BG216
BG217 = {'320503.8N', '0345610.0E'}; BG216 = {'320350.7N', '0345547.7E'};
[~, bA] = orto_distazi(cLat, cLon, dms2deg(BG217{1}), dms2deg(BG217{2}));
[~, bB] = orto_distazi(cLat, cLon, dms2deg(BG216{1}), dms2deg(BG216{2}));
ARC = add_arc_points(cLat, cLon, rArc, bA, bB, true, RF_STEP, 'ARC', ARC_ALT_FT, ARC_IAS_KT, 'Aux. arco RF');
% ANOZA only gives the inbound leg of the fly-by turn at TOPPU; it is dropped after it
anoza = wpCum(strcmp({wpCum.name}, 'ANOZA')); toppu = wpCum(strcmp({wpCum.name}, 'TOPPU'));
toppuDesc = regexprep(toppu.desc, ';.*$', '; enlace supuesto DCT GINTU');
PR = [ {anoza.name, anoza.lat, anoza.lon, anoza.alt_chart, anoza.ias_chart, anoza.desc, NaN}; ...
       {toppu.name, toppu.lat, toppu.lon, toppu.alt_chart, toppu.ias_chart, toppuDesc, NaN}; ...
 {'GINTU', '320448N',   '0350958E',   6000, NaN, 'IAF RNP Y 21 (enlace ATC desde TOPPU, supuesto)', NaN; ...
  'RABIN', '320732N',   '0350721E',   4000, NaN, 'TF 320.8T',                 NaN; ...
  'OFFIK', '321131.5N', '0350048.2E', 3500, NaN, 'TF 305.7T',                 NaN; ...
  'VATAT', '321300.0N', '0345613.0E', 3500, 210, 'TF 290.7T',                 NaN; ...
  'NAMIM', '320915N',   '0345609E',   2500, 185, 'IF, TF 180.9T',             NaN; ...
  'BG217', BG217{:}, ARC_ALT_FT, ARC_IAS_KT, 'TF 179.5T',                     NaN}; ...
 [ARC, repmat({NaN},size(ARC,1),1)]; ...
 {'BG216', BG216{:}, ARC_ALT_FT, ARC_IAS_KT, sprintf('FAF, arco RF der., r = %.2f NM', rArc), NaN; ...
  'THR21', thr.lat, thr.lon, thr.alt_chart, MA_IAS, 'MAPt, TF 208.8T',        NaN}];
wpR = build_procedure(PR);
w0 = apply_chart_limits(wpR, ALT_MAX_DEFAULT, IAS_MAX_DEFAULT);
tas = flyby_tas(w0, IAS_DESCENT, IAS_MAX_DEFAULT);
tas(strcmp({wpR.name}, 'GINTU')) = NaN;   % 170° reversal after the assumed ATC direct: no coded fly-by
[wpR, turns] = add_flyby_turns(wpR, tas, [w0.ias_max]);
wpR = wpR(~strcmp({wpR.name}, 'ANOZA'));   % the approach starts where the turn at TOPPU starts
writetable(turns, fullfile(out,'VIRAJES-RNPY21.xlsx'), 'Sheet', 'Virajes', 'WriteMode', 'replacefile');
wpR = route_distances(wpR); cumR = wpR;
wpR = to_remaining_dist(wpR);
wpR = apply_chart_limits(wpR, ALT_MAX_DEFAULT, IAS_MAX_DEFAULT);
for i=1:numel(cumR), cumR(i).alt_min = wpR(i).alt_min; cumR(i).alt_max = wpR(i).alt_max; end

attr = create_attr(); attr.label = 'LLBG RNP Y 21 aproximacion'; attr.edgecolor = KML_COLOR_RNP;
kmlwrite_polyline(wpR, fullfile(out,'LEMD-LLBG-apr-RNPY21.kml'), attr);
export_proc_table(fullfile(out,'APR-RNPY21'), wpR, 'Distancia restante a THR21 (NM)');
plot_vertical_limits(cumR, 'RNP Y 21 – perfil vertical mín./máx.', fullfile(out,'APR-RNPY21-vertical.png'));
fprintf('\nRNP Y 21 desde TOPPU: %d puntos, %.1f NM (ILS 21 desde TOPPU: %.1f NM)\n', numel(wpR), cumR(end).Total_dist/1852, wp(iT).Total_dist/1852);
for i=1:numel(wpR), fprintf('%-6s trk %6.1f  d %5.2f NM  rest %5.1f  alt %5d-%5d  IAS<=%d\n', ...
   wpR(i).name, wpR(i).track, wpR(i).dist/1852, wpR(i).Total_dist/1852, wpR(i).alt_min, wpR(i).alt_max, wpR(i).ias_max); end
