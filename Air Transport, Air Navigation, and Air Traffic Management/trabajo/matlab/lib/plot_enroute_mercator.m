function plot_enroute_mercator(w0, wreal, insets, pngfile)
% En-route phase on a Web Mercator map (geoaxes), the projection of the
% Google Maps view of the assignment (section 3): planned route without wind
% (great-circle legs, curved in Mercator) and the positions reached with wind
% (joined straight), with the fixes labelled (no fly-by aux points) where the
% label touches no other label, the route or an inset. Each row of insets is
% {first fix, last fix, normalized position}: those fixes go in an inset.
% Needs the Mapping Toolbox (track2); without it, warns and draws nothing. If
% the Esri basemap cannot be loaded (no internet), warns and uses BASEMAP_OFFLINE.
% Input:
%        w0 = planned no-wind route, struct array with lat, lon (deg) and name
%             (fly-by aux points included; they are drawn but not labelled)
%        wreal = route with wind, struct array with lat, lon (deg) of the
%             positions reached (lat_real/lon_real copied to lat/lon)
%        insets = cell array, one row per inset {first fix name, last fix name,
%             position [x y w h] normalized in the figure}; empty for none
%        pngfile = output PNG path
% Output:
%        none; the map is written to pngfile (PNG, 300 dpi, 6.3 x 3.3 in)
FIG_IN = [6.3 3.3];
FONT_PT = 8;
LABEL_PT = 6;
DPI = 300;   % printed at the A4 text width
GC_POINTS = 50;                                 % points of each great-circle leg
BASEMAP = 'streets-light';                  % Esri basemap (needs internet)
BASEMAP_OFFLINE = 'landcover';              % installed with MATLAB
MAP_PAD_DEG = 1.2;
INSET_PAD_DEG = 0.2;
LABEL_GAP_PT = 2;
LABEL_RINGS = 4;              % offsets tried, from the fix outwards
CHAR_W_EM = 0.72;
LINE_H_EM = 1.2;              % label size estimate (capitals)
ATTRIB_PT = 8;                                  % basemap credits strip at the bottom
if isempty(ver('map'))
    warning('plot_enroute_mercator:toolbox', ...
            'Sin Mapping Toolbox (track2): no se genera %s', pngfile);
    return
end
la = [];
lo = [];
for i = 1:numel(w0) - 1
    [a, b] = track2('gc', w0(i).lat, w0(i).lon, w0(i+1).lat, w0(i+1).lon, [], 'degrees', GC_POINTS);
    la = [la; a]; %#ok<AGROW>
    lo = [lo; b]; %#ok<AGROW>
end
fx = w0(~is_aux_point({w0.name}));
nIn = size(insets, 1);
idx = cell(nIn, 1);
box = zeros(nIn, 4);
for k = 1:nIn
    idx{k} = find(strcmp({fx.name}, insets{k,1})):find(strcmp({fx.name}, insets{k,2}));
    box(k,:) = [min([fx(idx{k}).lat]) max([fx(idx{k}).lat]) ...
                min([fx(idx{k}).lon]) max([fx(idx{k}).lon])] ...
               + INSET_PAD_DEG*[-1 1 -1 1];
end
try
    render(BASEMAP);
catch e
    warning('plot_enroute_mercator:basemap', 'Mapa base %s no disponible (%s): se usa %s', ...
            BASEMAP, e.message, BASEMAP_OFFLINE);
    render(BASEMAP_OFFLINE);
end

    function render(basemap)
        f = figure('Visible','off', 'Theme','light', 'Units','inches', 'Position', [0 0 FIG_IN]);
        closer = onCleanup(@() close(f));
        lastwarn('');
        g = geoaxes(f, 'FontSize', FONT_PT);
        draw(g, basemap);
        geolimits(g, [min(la) max(la)] + MAP_PAD_DEG*[-1 1], ...
                  [min(lo) max(lo)] + MAP_PAD_DEG*[-1 1]);
        for j = 1:nIn
            geoplot(g, box(j,[1 2 2 1 1]), box(j,[3 3 4 4 3]), 'k-', 'LineWidth', 0.6, ...
                    'HandleVisibility', 'off');
        end
        lg = legend(g, {'Sin viento (ortodrómica por tramo)', 'Con viento (posiciones reales)'}, ...
                    'Location', 'southwest', 'FontSize', FONT_PT);
        g.LatitudeLabel.String = 'Latitud';
        g.LongitudeLabel.String = 'Longitud';
        gi = gobjects(nIn, 1);
        for j = 1:nIn
            gi(j) = geoaxes(f, 'Position', insets{j,3}, 'FontSize', LABEL_PT);
            draw(gi(j), basemap);
            geolimits(gi(j), box(j,1:2), box(j,3:4));
            gi(j).LatitudeLabel.String = '';
            gi(j).LongitudeLabel.String = '';
            gi(j).LatitudeAxis.TickLabels = {};
            gi(j).LongitudeAxis.TickLabels = {};
        end
        drawnow;
        [msg, id] = lastwarn;
        if contains(lower([id ' ' msg]), {'basemap', 'tile', 'internet', 'connect'})
            error(id, '%s', msg);
        end
        firsts = cellfun(@(v) v(2:end), idx, 'UniformOutput', false);
        label(g, fx(setdiff(1:numel(fx), [firsts{:}])), [lg; gi], true);
        for j = 1:nIn
            label(gi(j), fx(idx{j}), [], false);
        end
        exportgraphics(f, pngfile, 'Resolution', DPI, 'BackgroundColor', 'white');
    end
    function draw(ax, basemap)
        geobasemap(ax, basemap);
        hold(ax, 'on');
        ax.Scalebar.Visible = 'off';
        geoplot(ax, la, lo, '-', 'Color', [0.85 0 0], 'LineWidth', 1.2);   % red, as the KML
        geoplot(ax, [wreal.lat], [wreal.lon], '-', 'Color', [0 0.55 0.75], ...
                'LineWidth', 1);   % cyan
        geoplot(ax, [fx.lat], [fx.lon], 'k.', 'MarkerSize', 6, 'HandleVisibility', 'off');
    end
    function label(ax, p, blockers, vertical)
        ax.Units = 'points';
        pos = ax.InnerPosition;
        frame = pos + [0 ATTRIB_PT 0 -ATTRIB_PT];
        [lt, ln] = geolimits(ax);
        my = merc(lt);
        sx = diff(ln)/pos(3);
        sy = diff(my)/pos(4);
        toPt = @(lat, lon) [pos(1) + (lon(:) - ln(1))/sx, pos(2) + (merc(lat(:)) - my(1))/sy];
        toGeo = @(P) deal(imerc(my(1) + (P(2) - pos(2))*sy), ln(1) + (P(1) - pos(1))*sx);
        pts = [densify(toPt(la, lo)); densify(toPt([wreal.lat], [wreal.lon])); ...
               toPt([fx.lat], [fx.lon])];
        for j = 1:nIn*vertical
            pts = [pts; densify(toPt(box(j,[1 2 2 1 1]), box(j,[3 3 4 4 3])))]; %#ok<AGROW>
        end
        taken = zeros(0, 4);
        for bl = blockers(:)'
            bl.Units = 'points';
            taken(end+1,:) = bl.Position; %#ok<AGROW>
        end
        for q = 1:numel(p)
            c = toPt(p(q).lat, p(q).lon);
            [r, rot, ring] = free_rect(c, CHAR_W_EM*LABEL_PT*numel(p(q).name), LINE_H_EM*LABEL_PT, ...
                                       frame, taken, pts, vertical);
            taken(end+1,:) = r; %#ok<AGROW>
            [lat, lon] = toGeo(r(1:2) + [r(3)*(rot ~= 0) 0]);   % rotated text anchors bottom right
            text(ax, lat, lon, p(q).name, 'FontSize', LABEL_PT, 'Margin', 0.1, 'Rotation', rot, ...
                 'HorizontalAlignment', 'left', 'VerticalAlignment', 'bottom');
            if ring > 1
                [tlat, tlon] = toGeo(min(max(c, r(1:2)), r(1:2) + r(3:4)));
                geoplot(ax, [p(q).lat tlat], [p(q).lon tlon], '-', 'Color', [0.4 0.4 0.4], ...
                        'LineWidth', 0.4, 'HandleVisibility', 'off');
            end
        end
    end
    function [r, rot, ring] = free_rect(c, w, h, frame, taken, pts, vertical)
        G = LABEL_GAP_PT;
        cands = zeros(0, 6);
        if vertical
            cands = [-h/2 G h w 90 1; -h/2 -w-G h w 90 1];
        end
        for ri = 1:LABEL_RINGS
            d = G + (ri - 1)*h;
            offs = [d d; d -h-d; -w-d d; -w-d -h-d; -w/2 d; -w/2 -h-d; d -h/2; -w-d -h/2];
            cands = [cands; offs, repmat([w h 0 ri], 8, 1)]; %#ok<AGROW>
        end
        for cand = cands'
            r = [c + cand(1:2)', cand(3:4)'];
            rot = cand(5);
            ring = cand(6);
            if inside(r, frame) && ~any(overlaps(r, taken)) && ~any(contains_pts(r, pts))
                return;
            end
        end
        warning('plot_enroute_mercator:label', 'Rótulo sin hueco libre en (%.0f, %.0f) pt', ...
                c(1), c(2));
        r = [c + [G G], w, h];
        rot = 0;
        ring = 1;
    end
end

function m = merc(lat)
m = log(tan(pi/4 + deg2rad(lat)/2));
end

function lat = imerc(m)
lat = rad2deg(2*atan(exp(m)) - pi/2);
end

function q = densify(P)
q = P(1,:);
for i = 2:size(P, 1)
    n = max(2, ceil(norm(P(i,:) - P(i-1,:))) + 1);
    q = [q; linspace(P(i-1,1), P(i,1), n)', linspace(P(i-1,2), P(i,2), n)']; %#ok<AGROW>
end
end

function tf = inside(r, frame)
tf = r(1) >= frame(1) && r(2) >= frame(2) && ...
     r(1) + r(3) <= frame(1) + frame(3) && r(2) + r(4) <= frame(2) + frame(4);
end

function tf = overlaps(r, R)
tf = r(1) < R(:,1) + R(:,3) & R(:,1) < r(1) + r(3) & r(2) < R(:,2) + R(:,4) & R(:,2) < r(2) + r(4);
end

function tf = contains_pts(r, P)
tf = P(:,1) >= r(1) & P(:,1) <= r(1) + r(3) & P(:,2) >= r(2) & P(:,2) <= r(2) + r(4);
end
