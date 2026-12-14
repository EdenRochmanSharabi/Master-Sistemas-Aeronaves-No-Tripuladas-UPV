% MAIN_STAR_APP  Arrival ERREZ1A (ZUKKO -> TOPPU), ILS RWY 21 with its missed
% approach and RNP Y RWY 21 at LLBG, and the KML of the whole route
% (AIP Israel eAIP AIRAC 001/2026: TRANS 21-26 of 18 MAY 23, IAC-21ILS-4 of 31 OCT 24).
clear;
clc;
here = fileparts(mfilename('fullpath'));
lib  = fullfile(here, '..', 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','geo'), fullfile(lib,'kgbx-lib','kml'), ...
        fullfile(lib,'kgbx-lib','bada'));
NL = chart_no_limit();
ALT_MAX_DEFAULT = NL.alt_max_ft;
IAS_MAX_DEFAULT = NL.ias_max_kt;
apd = readtable(fullfile(here,'data','apd_b738.csv'), 'TextType','string');
IAS_DESCENT = apd.ias_kt(apd.fase == "descent");   % kt, fly-by turns where the chart sets none above FL100
out = fullfile(here,'out');
C = constants();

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
ILS_GP_DEG = 3;                           % glide path printed on IAC-21ILS-4 ("GP 3°")
wp = chart_slopes(wp, ILS_GP_DEG);
iT = find(strcmp({wp.name},'TOPPU'));
wp_llegada = wp(1:iT);                    % STAR/transition phase
wp_apr     = wp(iT:end);                  % approach phase (from TOPPU)
cum = wpCum;
for i=1:numel(cum)
    cum(i).alt_min = wp(i).alt_min;
    cum(i).alt_max = wp(i).alt_max;
    cum(i).ias_max = wp(i).ias_max;
end

fix = @(n) wpCum(strcmp({wpCum.name}, n));
thr = fix('THR21');
% Missed approach (IAC-21ILS-4): course 204°M (= final approach track, VAR 5E)
% to 1000 ft at 4.5 %, LEFT turn at max 190 KIAS to GEMDA 5000 and hold
MA = struct('grad', 0.045, 'turn_alt_ft', 1000, 'ias_kt', 190, 'left', true, 'hold_alt_ft', 5000, ...
            'hold_fix', {{'GEMDA', '320326N', '0345948E'}}, 'crs_txt', '204°M');
wp_missed = build_missed_approach(thr, MA, ALT_MAX_DEFAULT, IAS_MAX_DEFAULT);
% RNP Y RWY 21 (IAC 21RNPY-3, AIRAC AMDT 001/2026) from GINTU (IAF, link from
% TOPPU assumed); BG217 -> BG216 is an RF arc centred on BG999
Y.P = { ...
 'GINTU', '320448N',   '0350958E',   6000, NaN, 'IAF RNP Y 21 (enlace ATC desde TOPPU, supuesto)', NaN; ...
 'RABIN', '320732N',   '0350721E',   4000, NaN, 'TF 320.8T',     NaN; ...
 'OFFIK', '321131.5N', '0350048.2E', 3500, NaN, 'TF 305.7T',     NaN; ...
 'VATAT', '321300.0N', '0345613.0E', 3500, 210, 'TF 290.7T',     NaN; ...
 'NAMIM', '320915N',   '0345609E',   2500, 185, 'IF, TF 180.9T', NaN; ...
 'BG217', '320503.8N', '0345610.0E', 1200, 185, 'TF 179.5T',     NaN; ...
 'BG216', '320350.7N', '0345547.7E', 1200, 185, 'FAF, arco RF der., r = 2.55 NM', NaN};
Y.rf = struct('centre', {{'320504.6N', '0345310.0E'}}, 'r_nm', 2.55, 'from', 'BG217', 'to', 'BG216', 'right', true);
Y.toppu_desc = 'TF 209.0T (carta: mín. %d; mín. %d para enlazar con GINTU, supuesto); DCT GINTU supuesto';
Y.thr_desc = 'MAPt, TF 208.8T';
Y.thr_ias_kt = 190;                       % "-190" coded at the MAPt (THR21) of the RNP Y chart
Y.vpa_deg = 3.0;                          % "VPA 3.0°" of the RNP Y chart
[wpR, cumR, turnsR] = build_rnp_y(fix('ANOZA'), fix('TOPPU'), thr, Y, IAS_DESCENT, ALT_MAX_DEFAULT, IAS_MAX_DEFAULT);
wpR = chart_slopes(wpR, Y.vpa_deg);

% --- Outputs ------------------------------------------------------------------
KML_COLOR_ARRIVAL  = 'ff0080ff';   % aabbggrr, opaque orange
KML_COLOR_ILS      = 'ff00ff00';   % opaque green
KML_COLOR_MISSED   = 'ffff00ff';   % opaque magenta
KML_COLOR_RNP      = 'ffffff00';   % opaque cyan
KML_COLOR_COMPLETE = 'ff0000ff';   % opaque red, as the no-wind en-route
attr = create_attr();
attr.label = 'LEMD-LLBG llegada ERREZ1A';
attr.edgecolor = KML_COLOR_ARRIVAL;
kmlwrite_polyline(wp_llegada, fullfile(out,'LEMD-LLBG-llegada.kml'), attr);
attr.label = 'LLBG ILS 21 aproximación';
attr.edgecolor = KML_COLOR_ILS;
kmlwrite_polyline(wp_apr,     fullfile(out,'LEMD-LLBG-apr-ILS21.kml'), attr);
attr.label = 'LLBG ILS 21 frustrada';
attr.edgecolor = KML_COLOR_MISSED;
kmlwrite_polyline(wp_missed,  fullfile(out,'LEMD-LLBG-frustrada-ILS21.kml'), attr);
attr.label = 'LLBG RNP Y 21 aproximación';
attr.edgecolor = KML_COLOR_RNP;
kmlwrite_polyline(wpR, fullfile(out,'LEMD-LLBG-apr-RNPY21.kml'), attr);
REST = 'Distancia restante a THR21 (NM)';
SLOPE_APP = 'Pendiente entre altitudes mínimas (%)';
export_proc_table(fullfile(out,'LLEGADA-ERREZ1A'), wp_llegada, REST, SLOPE_APP);
export_proc_table(fullfile(out,'APR-ILS21'),       wp_apr,     REST, SLOPE_APP);
export_proc_table(fullfile(out,'FRUSTRADA-ILS21'), wp_missed,  'Distancia total desde THR21 (NM)');
export_proc_table(fullfile(out,'APR-RNPY21'),      wpR,        REST, SLOPE_APP);
writetable(turnsR, fullfile(out,'VIRAJES-RNPY21.xlsx'), 'Sheet', 'Virajes', 'WriteMode', 'replacefile');
build_complete_kml(out, {'SID-NANDO3R', 'enroute-sinviento', 'LLEGADA-ERREZ1A', 'APR-ILS21'}, ...
    fullfile(out, 'LEMD-LLBG-completa.kml'), ...
    'LEMD-LLBG ruta completa (SID NANDO3R, en-ruta, ERREZ1A, ILS 21)', KML_COLOR_COMPLETE);

plot_vertical_limits(cum(1:iT),   'Llegada ERREZ1A – límites de altitud e IAS', ...
                     fullfile(out,'LLEGADA-vertical.png'), 'ZUKKO');
plot_vertical_limits(cum(iT:end), 'ILS 21 – límites de altitud e IAS', ...
                     fullfile(out,'APR-ILS21-vertical.png'), 'TOPPU');
plot_vertical_limits(cumR,        'RNP Y 21 – límites de altitud e IAS', ...
                     fullfile(out,'APR-RNPY21-vertical.png'), 'TOPPU');
% turn aux points: no fix limits
misFix = wp_missed(cellfun(@isempty, regexp({wp_missed.name}, '^MAT\d+$', 'once')));
plot_vertical_limits(misFix, 'Frustrada ILS / RNP Y 21 – límites de altitud e IAS', ...
                     fullfile(out,'FRUSTRADA-ILS21-vertical.png'), 'THR21');

nm = @(m) m/C.NM2M;
fprintf('Total ZUKKO->THR21: %.1f NM | llegada %.1f NM\n', nm(wpCum(end).Total_dist), nm(wpCum(iT).Total_dist));
for i=1:numel(wp)
    fprintf('%-6s trk %6.1f  d %5.1f NM  rest %5.1f  alt %5d-%5d  IAS<=%d\n', ...
        wp(i).name, wp(i).track, nm(wp(i).dist), nm(wp(i).Total_dist), ...
        wp(i).alt_min, wp(i).alt_max, wp(i).ias_max);
end
fprintf('Frustrada THR21->GEMDA: %.1f NM\n', nm(wp_missed(end).Total_dist));
for i=1:numel(wp_missed)
    fprintf('%-6s trk %6.1f  d %5.2f NM  tot %5.2f  alt %5d  IAS<=%d\n', wp_missed(i).name, ...
        wp_missed(i).track, nm(wp_missed(i).dist), nm(wp_missed(i).Total_dist), ...
        wp_missed(i).alt_min, wp_missed(i).ias_max);
end
fprintf('\nRNP Y 21 desde TOPPU: %d puntos, %.1f NM (ILS 21 desde TOPPU: %.1f NM)\n', ...
        numel(wpR), nm(cumR(end).Total_dist), nm(wp(iT).Total_dist));
for i=1:numel(wpR)
    fprintf('%-6s trk %6.1f  d %5.2f NM  rest %5.1f  alt %5d-%5d  IAS<=%d\n', ...
        wpR(i).name, wpR(i).track, nm(wpR(i).dist), nm(wpR(i).Total_dist), ...
        wpR(i).alt_min, wpR(i).alt_max, wpR(i).ias_max);
end
