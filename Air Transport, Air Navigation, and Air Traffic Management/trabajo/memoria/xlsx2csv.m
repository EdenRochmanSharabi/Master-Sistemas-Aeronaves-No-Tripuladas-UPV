% XLSX2CSV  Vuelca matlab/out/*.xlsx a memoria/csv/*.csv para gen_tablas.py.
% Anade enroute-viento-extra.csv (rumbo, desviacion, t = d/GS, distancia
% planificada de fijo a fijo, sin viraje de paso: mismas
% funciones que main_enroute) y simbrief.csv (datos del plan LIDO).
here = fileparts(mfilename('fullpath')); root = fullfile(here, '..');
mat = fullfile(root, 'matlab'); lib = fullfile(root, 'Bada-matlab-Fatzip');
addpath(fullfile(mat,'lib'), fullfile(lib,'kgbx-lib','geo'), fullfile(lib,'kgbx-lib','kml'), ...
        fullfile(mat,'lib','xml2struct_r2026'), fullfile(lib,'simbrief-flightplan-example'));
o = fullfile(here, 'csv'); if ~exist(o, 'dir'), mkdir(o); end

f = dir(fullfile(mat, 'out', '*.xlsx'));
for i = 1:numel(f)
    c = readcell(fullfile(f(i).folder, f(i).name));
    m = cellfun(@(v) ~ischar(v) && ~isstring(v) && ~isnumeric(v) && ~islogical(v), c); c(m) = {''};
    [~, n] = fileparts(f(i).name);
    writecell(c, fullfile(o, [n '.csv']), 'QuoteStrings', true);
end

xml = fullfile(root, 'simbrief', 'LEMDLLBG_XML_1793965869.xml');
O = ops_limits(); K = constants();
wp = build_enroute(xml, 'NANDO', 'ZUKKO', fullfile(mat, 'data', 'enroute_limits.csv'), NaN);   % wind case: no fly-by
wp_viento = route_time_wind(wp, O.enroute_tas_kt);
c = {'Nombre','Rumbo','Derrota_real','GS','WCA_equiv','Lat_real','Lon_real','Desv_NM','t_dTAS_s','t_dGS_s','D_plan_NM'};
for i = 1:numel(wp_viento)
    v = wp_viento(i);
    c(end+1,:) = {v.name, v.head, v.track, v.GS, v.track - v.head, v.lat_real, v.lon_real, ...
                  v.dev_m/K.NM2M, v.time, v.time_gs, wp(i).Total_dist/K.NM2M}; %#ok<SAGROW>
end
writecell(c, fullfile(o, 'enroute-viento-extra.csv'), 'QuoteStrings', true);

fp = xml2struct(xml); g = fp.OFP.general; w = fp.OFP.weights; fu = fp.OFP.fuel; t = fp.OFP.times;
c = {'airac', fp.OFP.params.airac.Text; 'route', g.route.Text; 'costindex', g.costindex.Text; ...
     'stepclimb_string', g.stepclimb_string.Text; 'route_distance', g.route_distance.Text; ...
     'cruise_mach', g.cruise_mach.Text; 'cruise_tas', g.cruise_tas.Text; 'passengers', g.passengers.Text; ...
     'est_tow', w.est_tow.Text; 'est_ldw', w.est_ldw.Text; 'max_tow', w.max_tow.Text; 'max_zfw', w.max_zfw.Text; ...
     'enroute_burn', fu.enroute_burn.Text; 'est_time_enroute', t.est_time_enroute.Text};
writecell([c(:,1)'; c(:,2)'], fullfile(o, 'simbrief.csv'), 'QuoteStrings', true);
disp(c');
