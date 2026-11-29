% PLOT_OSM_MAPS  Capturas sobre mapa base OpenStreetMap a partir de los KML de out/.
% Teselas con cache en matlab/osm_cache/osmfr (un GET por tesela, una sola vez).
clear; clc;
here = fileparts(mfilename('fullpath'));
addpath(fullfile(here, 'lib'));
OUT_DIR   = fullfile(here, 'out');
FIG_DIR   = fullfile(here, '..', 'memoria', 'fig');
CACHE_DIR = fullfile(here, 'osm_cache', 'osmfr');
TILE_URL  = 'https://a.tile.openstreetmap.fr/osmfr/%d/%d/%d.png';   % OSM France style: Latin-script labels
USER_AGENT = 'tnyca-osm-maps/1.0 (academic report, cached tiles)';
TILE_PX = 256; MAX_TILES = 40; MAX_ZOOM = 17; PAD = 0.12;
TEXT_W_IN = 6.69;                 % A4 text width of the report (21 cm - 2 x 2 cm)
DPI = 300; FONT_PT = 7.5;
ATTRIBUTION = '© OpenStreetMap contributors, teselas OSM France';
GAP_S = 0.2;

% nombre, titulo, {[kml linea, color, estilo]}, kml de fijos, regex fijos sin etiqueta, fijos de encuadre,
% ancho impreso (fraccion del texto), aspecto, {detalles: fijos, posicion normalizada, etiqueta}
C1 = [0 0.35 0.75]; C2 = [0.85 0.33 0.1];
ENR_DETAILS = {{{'NANDO','FENXE','MABUX','RETBA','MOPIR','LASPO'}, [0.01 0.02 0.34 0.40], 'A'}, ...
               {{'PLH','TIPUS','OTREX','AMAXI','SIT'}, [0.36 0.02 0.30 0.32], 'B'}};
V = { ...
 'osm-ruta-completa', 'En-ruta NANDO–ZUKKO',{{'enroute-sinviento', C1, '-', 'Sin viento'}, {'enroute-conviento', C2, '--', 'Con viento'}}, 'enroute-sinviento', '^$', {}, 1, 2.1, ENR_DETAILS; ...
 'osm-sid-nando3r', 'SID NANDO3R', {{'SID-NANDO3R', C1, '-', 'SID NANDO3R'}}, 'SID-NANDO3R', '^$', {}, 0.8, 1.5, {}; ...
 'osm-llegada-ils21', 'Llegada ERREZ1A e ILS 21', {{'LEMD-LLBG-llegada', C1, '-', 'ERREZ1A'}, {'LEMD-LLBG-apr-ILS21', C2, '-', 'ILS 21'}}, {'LEMD-LLBG-llegada','LEMD-LLBG-apr-ILS21'}, '^$', {}, 0.85, 1.5, {}; ...
 'osm-rnpy21-arco-rf', 'RNP Y 21, arco RF', {{'LEMD-LLBG-apr-RNPY21', C1, '-', 'RNP Y 21'}}, 'LEMD-LLBG-apr-RNPY21', '^$', {'BG217','BG216'}, 0.75, 1.5, {}; ...
 'osm-frustrada-ils21', 'Frustrada ILS 21', {{'LEMD-LLBG-frustrada-ILS21', C1, '-', 'Frustrada ILS 21'}}, 'LEMD-LLBG-frustrada-ILS21', '^MAT\d+$', {}, 0.8, 1.5, {}};

if ~isfolder(CACHE_DIR), mkdir(CACHE_DIR); end
opts = weboptions('UserAgent', USER_AGENT, 'Timeout', 30);
for k = 1:size(V,1)
  [name, ttl, lines, fixfiles, skip, focus, wFrac, aspect, details] = V{k,:};
  fixes = struct('name', {}, 'lat', {}, 'lon', {});
  for f = cellstr(fixfiles), fixes = [fixes, read_kml(OUT_DIR, f{1}).fixes]; end %#ok<AGROW>
  [~, ia] = unique({fixes.name}, 'stable'); fixes = fixes(ia);
  for j = 1:numel(lines), lines{j}{5} = read_kml(OUT_DIR, lines{j}{1}).line; end
  fprintf(2, '%s [devlog] plot_osm_maps.view name=%s lines=%d fixes=%d details=%d\n', datestr(now,'HH:MM:SS'), name, numel(lines), numel(fixes), numel(details));
  draw_view(OUT_DIR, FIG_DIR, name, ttl, lines, fixes, skip, focus, details, struct('url', TILE_URL, 'opts', opts, ...
    'cache', CACHE_DIR, 'tile', TILE_PX, 'maxTiles', MAX_TILES, 'maxZoom', MAX_ZOOM, 'aspect', aspect, 'pad', PAD, ...
    'figW', wFrac*TEXT_W_IN, 'dpi', DPI, 'font', FONT_PT, 'attr', ATTRIBUTION, 'gap', GAP_S));
end

function k = read_kml(dir_, base)
% Primera linea (LineString) y fijos (Placemark sin LineString) de un KML.
txt = fileread(fullfile(dir_, [base '.kml']));
chunks = strsplit(txt, '<Placemark>'); chunks(1) = [];
k.fixes = struct('name', {}, 'lat', {}, 'lon', {}); k.line = [];
for i = 1:numel(chunks)
  c = chunks{i};
  ls = regexp(c, '<LineString>.*?<coordinates>(.*?)</coordinates>', 'tokens', 'once');
  if ~isempty(ls)
    k.line = reshape(sscanf(ls{1}, '%f,%f,%f'), 3, [])';
    continue
  end
  nm = regexp(c, '<name>(.*?)</name>', 'tokens', 'once');
  pt = regexp(c, '<coordinates>(.*?)</coordinates>', 'tokens', 'once');
  v = sscanf(pt{1}, '%f,%f,%f');
  k.fixes(end+1) = struct('name', strtrim(nm{1}), 'lat', v(2), 'lon', v(1));
end
end

function draw_view(outDir, figDir, name, ttl, lines, fixes, skip, focus, details, S)
% Main map plus one detail inset per entry of details; the fixes of a detail
% are labelled only in its inset, and a lettered frame marks it on the map.
FRAME_PAD = 0.25;                                  % frame margin, share of the detail extent
pts = cellfun(@(l) l{5}, lines, 'UniformOutput', false); pts = vertcat(pts{:});
allLat = pts(:,2); allLon = pts(:,1);
if ~isempty(focus)
  m = fixes(ismember({fixes.name}, focus)); allLat = [m.lat]'; allLon = [m.lon]';
end
keep = fixes(cellfun(@isempty, regexp({fixes.name}, skip, 'once')));
fig = figure('Visible', 'off', 'Units', 'inches', 'Position', [0 0 S.figW S.figW/S.aspect], 'Color', 'w', 'Theme', 'light');
ax = axes(fig, 'Position', [0 0 1 1]);
[z, box, h, hf] = draw_map(ax, lines, keep, allLat, allLon, S);
inDetail = false(1, numel(keep)); frames = zeros(0, 4);
for i = 1:numel(details)
  [dn, pos, tag] = details{i}{:};
  sel = ismember({keep.name}, dn); inDetail = inDetail | sel;
  [x, y] = merc([keep(sel).lat], [keep(sel).lon], z, S.tile);
  fr = [min(x) min(y) max(x)-min(x) max(y)-min(y)]; fr = fr + FRAME_PAD*max(fr(3:4))*[-1 -1 2 2];
  frames(end+1, :) = fr; %#ok<AGROW>
  rectangle(ax, 'Position', fr, 'EdgeColor', 'k', 'LineWidth', 0.8);
  text(ax, fr(1), fr(2), tag, 'FontSize', S.font, 'FontWeight', 'bold', 'VerticalAlignment', 'bottom', ...
    'BackgroundColor', 'w', 'Margin', 0.5);
  draw_detail(fig, pos, lines, keep(sel), sprintf('%s: %s–%s', tag, dn{1}, dn{end}), S);
end
[fx, fy] = merc([keep(~inDetail).lat], [keep(~inDetail).lon], z, S.tile);
plot_place_labels(ax, {keep(~inDetail).name}, fx, fy, box.x, box.y, S.font, frames, route_xy(lines, z, S));
lg = legend(ax, [h hf], 'Location', 'northeast', 'FontSize', S.font, 'Box', 'on'); title(lg, ttl);
if isempty(details), lg.Location = 'best'; end
text(ax, box.x(2), box.y(2), [' ' S.attr ' '], 'Units', 'data', 'HorizontalAlignment', 'right', ...
  'VerticalAlignment', 'bottom', 'FontSize', S.font - 1, 'BackgroundColor', [1 1 1 0.8], 'Margin', 1);
exportgraphics(fig, fullfile(outDir, [name '.png']), 'Resolution', S.dpi);
copyfile(fullfile(outDir, [name '.png']), fullfile(figDir, [name '.png']));
close(fig);
end

function draw_detail(fig, pos, lines, fixes, ttl, S)
% Inset axes at pos (normalized) framing the given fixes, all of them
% labelled; the title sits in the lower left corner.
DETAIL_PAD = 0.3;                                  % wider margin than the main map: shows the coast around
Si = S; Si.aspect = (pos(3)*S.figW) / (pos(4)*S.figW/S.aspect); Si.pad = DETAIL_PAD;
ax = axes(fig, 'Position', pos, 'Box', 'on', 'LineWidth', 1);
[z, box] = draw_map(ax, lines, fixes, [fixes.lat]', [fixes.lon]', Si);
[fx, fy] = merc([fixes.lat], [fixes.lon], z, S.tile);
t = text(ax, box.x(1), box.y(2), [' ' ttl ' '], 'FontSize', S.font, 'FontWeight', 'bold', ...
  'VerticalAlignment', 'bottom', 'BackgroundColor', 'w', 'Margin', 0.5);
e = t.Extent; e(2) = e(2) - e(4);
plot_place_labels(ax, {fixes.name}, fx, fy, box.x, box.y, S.font, e, route_xy(lines, z, S));
fprintf(2, '%s [devlog] plot_osm_maps.detail title=%s zoom=%d fixes=%d\n', datestr(now,'HH:MM:SS'), ttl, z, numel(fixes));
end

function [z, box, h, hf] = draw_map(ax, lines, fixes, lat, lon, S)
% Tile mosaic framing lat/lon, the route lines and the fix markers.
[z, box] = pick_zoom(lat, lon, S);
img = fetch_mosaic(box, z, S);
hold(ax, 'on');
image(ax, [box.tx0*S.tile, (box.tx1+1)*S.tile], [box.ty0*S.tile, (box.ty1+1)*S.tile], img);
set(ax, 'XLim', box.x, 'YLim', box.y, 'XTick', [], 'YTick', [], 'YDir', 'reverse', 'DataAspectRatio', [1 1 1]);
h = gobjects(1, numel(lines));
for j = 1:numel(lines)
  [x, y] = merc(lines{j}{5}(:,2), lines{j}{5}(:,1), z, S.tile);
  h(j) = plot(ax, x, y, lines{j}{3}, 'Color', lines{j}{2}, 'LineWidth', 1.6, 'DisplayName', lines{j}{4});
end
[fx, fy] = merc([fixes.lat], [fixes.lon], z, S.tile);
hf = plot(ax, fx, fy, 'ko', 'MarkerFaceColor', 'w', 'MarkerSize', 4, 'DisplayName', 'Fijo');
end

function xy = route_xy(lines, z, S)
% First line of the view (the planned route) in map coordinates.
[x, y] = merc(lines{1}{5}(:,2), lines{1}{5}(:,1), z, S.tile); xy = [x, y];
end

function [x, y] = merc(lat, lon, z, tile)
n = tile * 2^z;
x = (lon + 180) / 360 * n;
y = (1 - asinh(tan(deg2rad(lat))) / pi) / 2 * n;
end

function [z, box] = pick_zoom(lat, lon, S)
for z = S.maxZoom:-1:2
  [x, y] = merc(lat, lon, z, S.tile);
  w = max(max(x)-min(x), S.tile/4) * (1 + 2*S.pad); hgt = max(max(y)-min(y), S.tile/4) * (1 + 2*S.pad);
  w = max(w, hgt * S.aspect); hgt = w / S.aspect;
  cx = mean([min(x) max(x)]); cy = mean([min(y) max(y)]);
  box.x = cx + [-w w]/2; box.y = cy + [-hgt hgt]/2;
  box.tx0 = floor(box.x(1)/S.tile); box.tx1 = floor(box.x(2)/S.tile);
  box.ty0 = floor(box.y(1)/S.tile); box.ty1 = floor(box.y(2)/S.tile);
  if (box.tx1-box.tx0+1) * (box.ty1-box.ty0+1) <= S.maxTiles, return; end
end
end

function img = fetch_mosaic(box, z, S)
rows = cell(1, box.ty1-box.ty0+1);
for ty = box.ty0:box.ty1
  row = cell(1, box.tx1-box.tx0+1);
  for tx = box.tx0:box.tx1
    f = fullfile(S.cache, sprintf('%d_%d_%d.png', z, tx, ty));
    if ~isfile(f)
      fprintf(2, '%s [devlog] plot_osm_maps.fetch z=%d x=%d y=%d\n', datestr(now,'HH:MM:SS'), z, tx, ty);
      websave(f, sprintf(S.url, z, tx, ty), S.opts); pause(S.gap);
    end
    [t, cm] = imread(f);
    if ~isempty(cm), t = uint8(255 * ind2rgb(t, cm)); end
    row{tx-box.tx0+1} = t(:,:,1:3);
  end
  rows{ty-box.ty0+1} = horzcat(row{:});
end
img = vertcat(rows{:});
end
