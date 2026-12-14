% MAIN_ENROUTE  En-route phase NANDO -> ZUKKO, without and with wind.
clear;
clc;
here = fileparts(mfilename('fullpath'));
root = fullfile(here, '..');
lib  = fullfile(root, 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','geo'), fullfile(lib,'kgbx-lib','kml'), ...
        fullfile(here,'lib','xml2struct_r2026'), fullfile(lib,'simbrief-flightplan-example'));
out = fullfile(here,'out');
C = constants();
O = ops_limits();
TAS = O.enroute_tas_kt;   % kt, cruise speed required by the assignment

% --- Horizontal profile from the SimBrief LIDO plan, fly-by turns at TAS ----
[wp, turns] = build_enroute(fullfile(root,'simbrief','LEMDLLBG_XML_1793965869.xml'), 'NANDO', 'ZUKKO', ...
                            fullfile(here,'data','enroute_limits.csv'), TAS);
NL = chart_no_limit();
turns.('IAS máxima (kt)')(:) = NL.ias_max_kt;   % en-route: no IAS limit
writetable(turns, fullfile(out,'VIRAJES-ENRUTA.xlsx'), 'Sheet', 'Virajes', 'WriteMode', 'replacefile');

% --- Case 1: no wind -------------------------------------------------------
w0 = route_time_nowind(wp, TAS);
% --- Case 2: wind (constant heading per leg, computeWT) --------------------
% Fix to fix with no fly-by: off track, the aircraft would pass aux points 0.3 NM apart.
wp_fijos = build_enroute(fullfile(root,'simbrief','LEMDLLBG_XML_1793965869.xml'), 'NANDO', 'ZUKKO', ...
                         fullfile(here,'data','enroute_limits.csv'), NaN);
wp_viento = route_time_wind(wp_fijos, TAS);

% --- Outputs ----------------------------------------------------------------
KML_COLOR_NOWIND = 'ff0000ff';   % aabbggrr, opaque red
KML_COLOR_WIND   = 'ffffff00';   % opaque cyan
attr = create_attr();
attr.label = 'LEMD-LLBG en-ruta';
attr.edgecolor = KML_COLOR_NOWIND;
kmlwrite_polyline(w0, fullfile(out,'enroute-sinviento.kml'), attr);
attr.label = 'LEMD-LLBG en-ruta con viento (posiciones reales)';
attr.edgecolor = KML_COLOR_WIND;
wreal = wp_viento;
for i=1:numel(wreal)
    wreal(i).lat = wp_viento(i).lat_real;
    wreal(i).lon = wp_viento(i).lon_real;
end
for i=2:numel(wreal)
    wreal(i).name = [wreal(i).name ' (real)'];   % position reached, not the fix
end
kmlwrite_polyline(wreal, fullfile(out,'enroute-conviento.kml'), attr);
export_route_table(fullfile(out,'enroute-sinviento'), w0);
export_route_table(fullfile(out,'enroute-conviento'), wp_viento, w0);
MERCATOR_INSETS = {'NANDO', 'LASPO', [0.58 0.57 0.33 0.36]; ...   % normalized position
                   'PLH',   'SIT',   [0.52 0.14 0.30 0.23]};
try
    plot_enroute_mercator(w0, wreal, MERCATOR_INSETS, fullfile(out,'ENRUTA-mercator.png'));
catch err
    warning('main_enroute:mercator', 'Figura Mercator no generada: %s', err.message);
end

fprintf('Fixes: %d | Distancia planificada: %.1f NM\n', numel(wp), w0(end).Total_dist/C.NM2M);
fprintf('Sin viento : %.0f s = %.2f h\n', w0(end).time, w0(end).time/C.S_PER_H);
fprintf('Con viento : %.0f s = %.2f h (t=d/TAS) | %.2f h (d/GS)\n', ...
        wp_viento(end).time, wp_viento(end).time/C.S_PER_H, wp_viento(end).time_gs/C.S_PER_H);
fprintf('Desviacion max en un fijo: %.2f NM\n', max([wp_viento.dev_m])/C.NM2M);
