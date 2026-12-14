function export_vertical_tables(outDir, legs, chk, fuel, turns, prefix)
% Writes <prefix>-tramos/-comprobacion/-consumo/-virajes.xlsx with Spanish
% headers, units and rounded values; a missing limit is written as the chart
% "no limit" value (chart_no_limit), as in the phase tables.
% Input:  outDir; legs = build_profile legs; chk = check_profile output;
%         fuel = fuel study (fields as FUEL_COLS); turns = flyby_profile_check;
%         fuel or turns empty = that table is not written; prefix (default 'VERTICAL')
if nargin < 6
    prefix = 'VERTICAL';
end
% decimals: three more than the report prints, so that it does not round twice
LEG_COLS = { ...
 'tramo','Tramo',NaN; 'descripcion','Descripción',NaN; 'tipo','Tipo',NaN; 'subtipo','Subtipo',NaN; ...
 'conocidas','Variables conocidas',NaN; 'incognitas','Incógnitas',NaN; 'config','Configuración',NaN; ...
 'h_ini_ft','Altitud inicial (ft)',3; 'h_fin_ft','Altitud final (ft)',3; ...
 'cas_ini_kt','IAS inicial (kt)',3; 'cas_fin_kt','IAS final (kt)',3; ...
 'tas_ini_kt','TAS inicial (kt)',3; 'tas_fin_kt','TAS final (kt)',3; ...
 'M_ini','Mach inicial',6; 'M_fin','Mach final',6; ...
 'vs_med_fpm','Velocidad vertical media (ft/min)',3; 'FPA_deg','Ángulo de trayectoria (°)',5; ...
 'Tr_med_pct','Tr medio (%)',5; 'Tr_min_pct','Tr mínimo (%)',4; 'Tr_max_pct','Tr máximo (%)',4; ...
 'Tr_idle_pct','Tr de ralentí de la configuración (%)',4; ...
 'dist_NM','Distancia (NM)',4; 'dist_ini_NM','Distancia inicial (NM)',4; 'dist_fin_NM','Distancia final (NM)',4; ...
 't_min','Tiempo (min)',4; 'fuel_kg','Combustible (kg)',3; 'masa_fin_kg','Masa final (kg)',3; 'nota','Nota',NaN};
CHK_COLS = { ...
 'name','Fijo',NaN; 'd_NM','Distancia desde el DER (NM)',4; 'h_ft','Altitud del perfil (ft)',3; ...
 'cas_kt','IAS del perfil (kt)',3; 'alt_min','Altitud mínima (ft)',0; 'alt_max','Altitud máxima (ft)',0; ...
 'ias_max','IAS máxima (kt)',0; 'ok','Cumple',NaN};
FUEL_COLS = { ...
 'h_crucero_ft','Altitud de crucero (ft)',0; 'velocidad','Velocidad de crucero',NaN; 'Mach','Mach de crucero',5; ...
 'TOC_NM','TOC (NM)',3; 'TOD_NM','TOD (NM)',3; 'crucero_NM','Distancia de crucero (NM)',3; ...
 'fuel_ascenso_kg','Combustible de ascenso (kg)',3; 'fuel_crucero_kg','Combustible de crucero (kg)',3; ...
 'fuel_descenso_kg','Combustible de descenso (kg)',3; 'fuel_total_kg','Combustible total (kg)',3; ...
 'tiempo_h','Tiempo (h)',4};
TURN_COLS = { ...
 'fijo','Fijo',NaN; 'tas_tabla_kt','TAS de la tabla (kt)',3; 'h_perfil_ft','Altitud del perfil (ft)',3; ...
 'cas_perfil_kt','IAS del perfil (kt)',3; 'tas_perfil_kt','TAS del perfil (kt)',3; ...
 'radio_tabla_NM','Radio de la tabla (NM)',4; ...
 'radio_perfil_NM','Radio con el perfil (NM)',4; 'cambio_distancia_NM','Cambio de la distancia volada (NM)',5};
NL = chart_no_limit();
YES_NO = {'No', 'Sí'};
for k = 1:numel(chk)
    if isnan(chk(k).alt_min)
        chk(k).alt_min = NL.alt_min_ft;
    end
    if isnan(chk(k).alt_max)
        chk(k).alt_max = NL.alt_max_ft;
    end
    if isnan(chk(k).ias_max)
        chk(k).ias_max = NL.ias_max_kt;
    end
    chk(k).ok = YES_NO{1 + chk(k).ok};
end
write_sheet(fullfile(outDir, [prefix '-tramos.xlsx']), 'Tramos', legs, LEG_COLS);
write_sheet(fullfile(outDir, [prefix '-comprobacion.xlsx']), 'Comprobación', chk, CHK_COLS);
if ~isempty(fuel)
    write_sheet(fullfile(outDir, [prefix '-consumo.xlsx']), 'Consumo', fuel, FUEL_COLS);
end
if ~isempty(turns)
    write_sheet(fullfile(outDir, [prefix '-virajes.xlsx']), 'Virajes con perfil', turns, TURN_COLS);
end
end

function write_sheet(file, sheet, S, cols)
% One row per element of S; cols = {field, header, decimals (NaN = text)}
c = cell(numel(S) + 1, size(cols, 1));
c(1,:) = cols(:,2)';
for j = 1:size(cols, 1)
    v = {S.(cols{j,1})};
    if ~isnan(cols{j,3})
        v = cellfun(@(x) round(x, cols{j,3}), v, 'UniformOutput', false);
    end
    c(2:end, j) = v';
end
if isfile(file)
    delete(file);
end
writecell(c, file, 'Sheet', sheet);
end
