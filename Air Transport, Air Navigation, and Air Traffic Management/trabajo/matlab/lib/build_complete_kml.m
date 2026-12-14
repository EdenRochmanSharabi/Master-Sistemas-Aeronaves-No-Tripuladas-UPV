function build_complete_kml(outDir, phases, kmlFile, label, color)
% KML of the whole route from the phase tables written by the main programs;
% a link fix that ends one phase and starts the next is kept once.
% Input:  outDir = folder of the .xlsx tables; phases = table names in flight
%         order (no extension); kmlFile = output; label, color (aabbggrr)
R = [];
for f = phases
    T = readtable(fullfile(outDir, [f{1} '.xlsx']), 'VariableNamingRule', 'preserve', ...
                  'TextType', 'char');
    if ~ismember('Descripción', T.Properties.VariableNames)
        T.('Descripción') = repmat({''}, height(T), 1);
    end
    R = [R; T(:, {'Nombre', 'Latitud (°)', 'Longitud (°)', 'Descripción'})]; %#ok<AGROW>
end
isLink = [false; strcmp(R.Nombre(2:end), R.Nombre(1:end-1))];
R = R(~isLink, :);
wpAll = struct('name', R.Nombre, 'lat', num2cell(R{:,2}), 'lon', num2cell(R{:,3}), ...
               'alt', 0, 'desc', R{:,4});
attr = create_attr();
attr.label = label;
attr.edgecolor = color;
kmlwrite_polyline(wpAll, kmlFile, attr);
end
