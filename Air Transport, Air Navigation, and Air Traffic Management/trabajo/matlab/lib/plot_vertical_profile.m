function plot_vertical_profile(tr, F, R, dPhase, V, file1, file2)
% Plots the vertical profile: (1) altitude vs distance for each phase (SID,
% en-route, arrival+approach) with the minimum / maximum altitudes of the
% horizontal study and the zooms of V.zooms; (2) whole route: altitude,
% speeds with the IAS limits (SID: held up to each fix; en-route and arrival:
% from each fix on, as plot_vertical_limits), thrust
% ratio and vertical speed.
% Input:  tr = trace (SI); F = fixes (d NM, alt_min, alt_max, ias_max); R = results
%         (r_toc, r_tod); dPhase = [d end of SID, d end of en-route] (NM);
%         V = route texts (main_vertical): phase_titles (3), zooms = rows {letter,
%         first fix, last fix, phase, tile}, zoom_events (NM, one cell per zoom),
%         xlabel, title, ias_titles (2), marks = [d (NM); h (ft)] of the leg
%         starts marked in the last phase panel; file1, file2 = output PNG files
C = constants();
M2FT = C.M2FT;
M2NM = C.M2NM;
MPS2KTS = C.MPS2KTS;
MPS2FPM = C.MPS2FPM;
X_PAD_FRAC = 0.02;
Y_HEADROOM = 1.15;
MACH_COLOR = [0 0.6 0];
IAS_LIM_COLOR = [0.85 0 0.85];
IAS_LIM_STYLE = {'--', 'Color', IAS_LIM_COLOR, 'LineWidth', 2.0};
NL = chart_no_limit();
FIG_W_IN = 6.7;
FONT_PT = 8;
DPI = 300;    % printed at the full A4 text width
FIG_OPTS = {'Visible', 'off', 'Theme', 'light', 'Units', 'inches', ...
            'DefaultAxesFontSize', FONT_PT, 'DefaultTextFontSize', FONT_PT};
XLBL = V.xlabel;
r = tr.r*M2NM;
h = tr.h*M2FT;
d = [F.d];
lim = [0, dPhase, max(d)];
ttl = V.phase_titles;
PHASE_TILES = [1 4; 5 4; 13 4];        % tile index and width (columns) of each phase panel
ZOOMS = V.zooms;
ZOOM_EVENT = V.zoom_events;
ZOOM_PAD_FRAC = 0.08;
FRAME_PAD_FRAC = 0.04;
FIG_H_IN = 8.0;
MARK_STYLE = {'d', 'MarkerSize', 7, 'MarkerFaceColor', [1 0.85 0], 'MarkerEdgeColor', [0.2 0.2 0.2], ...
              'LineWidth', 0.5, 'LineStyle', 'none', ...
              'DisplayName', 'Inicio de tramo'};
names = {F.name};
amin = [F.alt_min];
amax = [F.alt_max];
[zx, hidden] = zoom_ranges(ZOOMS, ZOOM_EVENT, names, d, ZOOM_PAD_FRAC);
f = figure(FIG_OPTS{:}, 'Position', [0 0 FIG_W_IN FIG_H_IN]);
t = tiledlayout(f, 4, 4, 'TileSpacing', 'compact', 'Padding', 'compact');
EN_ROUTE = 2;                          % phase whose minima hold on the leg ending at each fix
for k = 1:3
    x = [lim(k), lim(k+1)] + [-1 1]*X_PAD_FRAC*(lim(k+1) - lim(k));
    j = d >= lim(k) - 1e-6 & d <= lim(k+1) + 1e-6;
    z = [ZOOMS{:,4}] == k;
    shown = names;
    shown(any(hidden(z,:), 1)) = {''};
    [ax, hp] = draw_panel(t, PHASE_TILES(k,:), ttl{k}, x, r, h, R);
    if k == 3
        xlabel(ax, XLBL);
    end
    a = amin(j);
    if k > EN_ROUTE
        a(1) = NaN;   % ZUKKO minimum: en-route leg, drawn in that panel
    end
    if k == 3
        mk = V.marks(:, V.marks(1,:) >= x(1) & V.marks(1,:) <= x(2));
        hm = plot(ax, mk(1,:), mk(2,:), MARK_STYLE{:});
    end
    plot_fix_limits(d(j), a, amax(j), shown(j), ...
        @(hl) on_phase_lines(ax, hp, hl, ZOOMS(z,1), zx(z,:), R, FRAME_PAD_FRAC, k == 1, ...
                             MARK_STYLE), k == EN_ROUTE);
    if k == 3
        uistack(hm, 'top');   % leg starts over the limit markers they sit on
    end
end
for z = 1:size(ZOOMS, 1)
    x = zx(z,:);
    j = d >= x(1) & d <= x(2);
    shown = names;
    stepped = ZOOMS{z,4} == EN_ROUTE;
    i0 = find(j, 1);
    if stepped && i0 > 1
        j(i0 - 1) = true;   % leg into the first fix
        shown{i0 - 1} = '';
    end
    draw_panel(t, [ZOOMS{z,5} 1], sprintf('%s: %s–%s', ZOOMS{z,1:3}), x, r, h, R);
    plot_fix_limits(d(j), amin(j), amax(j), shown(j), [], stepped);
end
plot_comma_ticks(f);
exportgraphics(f, file1, 'Resolution', DPI, 'BackgroundColor', 'white');
close(f);

FULL = [1 2];                          % main panels span both columns; zooms of the IAS below
f = figure(FIG_OPTS{:}, 'Position', [0 0 FIG_W_IN 8.0]);
t = tiledlayout(f, 5, 2, 'TileSpacing', 'compact', 'Padding', 'compact');
ax = nexttile(t, FULL);
plot(r, h, 'b-', 'LineWidth', 1.5);
grid on;
hold on;
ax.YAxis.Exponent = 0;
mark_toc_tod(R, [0, max(r)]);
ylim([0, Y_HEADROOM*max(h)]);
ylabel('Altitud (ft)');
title(t, V.title, 'FontSize', FONT_PT + 1, 'FontWeight', 'bold');
ias = [F.ias_max];
ias(ias >= NL.ias_max_kt) = NaN;
isSid = d <= dPhase(1);
[xc, yc] = leg_steps(d(isSid), ias(isSid));
[xa, ya] = leg_steps(d(~isSid), ias(~isSid), true);
xs = [xc, NaN, xa];
ys = [yc, NaN, ya];
ax(2) = nexttile(t, FULL);
hv = plot(r, tr.cas*MPS2KTS, 'b-', r, tr.V*MPS2KTS, 'r-', 'LineWidth', 1.2);
grid on;
hold on;
hl = plot(xs, ys, IAS_LIM_STYLE{:});
yyaxis right;
hm = plot(r, tr.M, 'Color', MACH_COLOR, 'LineWidth', 1.2);
ylim([0 1]);
ylabel('Mach');
ax(2).YAxis(2).Color = MACH_COLOR;
yyaxis left;
ylabel('Velocidad (kt)');
legend([hv; hl; hm], {'IAS (CAS)', 'TAS', 'IAS máx. (cartas)', 'Mach'}, ...
       'Location', 'south', 'Orientation', 'horizontal');
ax(3) = nexttile(t, FULL);
plot(r, 100*tr.Tr, 'b-', 'LineWidth', 1.2);
grid on;
ylabel('Empuje T/T_{max} (%)');
ylim([0, 100*Y_HEADROOM]);
ax(4) = nexttile(t, FULL);
plot(r, tr.hdot*MPS2FPM, 'r-', 'LineWidth', 1.2);
grid on;
ylabel('Vel. vertical (fpm)');
linkaxes(ax, 'x');
xlim(ax(1), [0, max(r)]);
xlabel(t, XLBL, 'FontSize', FONT_PT);
ZOOM_TTL = V.ias_titles;
zx = {[0, lim(2)], [lim(3), lim(4)]};
for z = 1:2
    nexttile(t);
    s = r >= zx{z}(1) & r <= zx{z}(2);
    plot(r(s), tr.cas(s)*MPS2KTS, 'b-', 'LineWidth', 1.2);
    hold on;
    grid on;
    plot(xs, ys, IAS_LIM_STYLE{:});
    xlim(zx{z});
    title(ZOOM_TTL{z});
    if z == 1
        ylabel('IAS (kt)');
    end
end
plot_comma_ticks(f);
exportgraphics(f, file2, 'Resolution', DPI, 'BackgroundColor', 'white');
close(f);
end

function [zx, hidden] = zoom_ranges(Z, events, names, d, padFrac)
% x range of each zoom (its fixes and events, padded) and, one row per zoom,
% the fixes labelled only in that zoom and not in its phase panel.
zx = zeros(size(Z, 1), 2);
hidden = false(size(Z, 1), numel(d));
for z = 1:size(Z, 1)
    i = find(strcmp(names, Z{z,2})):find(strcmp(names, Z{z,3}));
    hidden(z,i) = true;
    xs = [d(i), events{z}];
    zx(z,:) = [min(xs), max(xs)] + [-1 1]*padFrac*(max(xs) - min(xs));
end
end

function [ax, hp] = draw_panel(t, tile, ttl, x, r, h, R)
ax = nexttile(t, tile(1), [1 tile(2)]);
hold on;
grid on;
ax.YAxis.Exponent = 0;
title(ttl);
if mod(tile(1) - 1, t.GridSize(2)) == 0
    ylabel(ax, 'Altitud (ft)');
end
s = r >= x(1) & r <= x(2);
hp = plot(r(s), h(s), 'b-', 'LineWidth', 2.2);
mark_toc_tod(R, x);
xlim(x);
end

function on_phase_lines(ax, hp, hl, tags, zx, R, padFrac, withLegend, markStyle)
% Frames of the zooms of a phase panel and, once, the common legend; both
% before the fix labels so that these avoid them. A tag that cannot go below
% its frame goes above it, or inside its top right corner when a TOC/TOD
% label (top of the axes, next to its line) is in the frame.
for z = 1:numel(tags)
    x = zx(z,:);
    ev = [R.r_toc, R.r_tod];
    ev = ev(ev >= x(1) & ev <= x(2));
    y = arrayfun(@(e) hp.YData(find(hp.XData >= e, 1)), ev);
    for o = hl
        y = [y, o.YData(o.XData >= x(1) & o.XData <= x(2))]; %#ok<AGROW>
    end
    y = [min(y), max(y)] + [-1 1]*padFrac*max(hp.YData);
    plot(ax, x([1 2 2 1 1]), y([1 1 2 2 1]), 'k-', 'LineWidth', 0.8, 'HandleVisibility', 'off');
    tx = text(ax, x(1), y(1), tags{z}, 'FontWeight', 'bold', 'VerticalAlignment', 'top', ...
              'HorizontalAlignment', 'right');
    if tx.Extent(2) >= 0
        continue;
    end
    if isempty(ev)
        tx.Position(2) = y(2);
        tx.VerticalAlignment = 'bottom';
    else
        tx.Position(1:2) = [x(2), y(2)];
    end
end
if ~withLegend
    return;
end
hk = plot(ax, NaN, NaN, markStyle{:});   % legend entry of the leg starts of the arrival panel
lg = legend(ax, [hp, hl, hk], 'Perfil BADA', 'Altitud mínima', 'Altitud máxima', ...
            'Inicio de tramo D', 'Orientation', 'horizontal');
lg.Layout.Tile = 'south';
end

function mark_toc_tod(R, x)
if R.r_toc >= x(1) && R.r_toc <= x(2)
    xline(R.r_toc, 'k:', 'TOC', 'LabelVerticalAlignment', 'middle', ...
          'LabelHorizontalAlignment', 'right', 'HandleVisibility', 'off');
end
if R.r_tod >= x(1) && R.r_tod <= x(2)
    xline(R.r_tod, 'k:', 'TOD', 'LabelVerticalAlignment', 'middle', ...
          'LabelHorizontalAlignment', 'left', 'HandleVisibility', 'off');
end
end
