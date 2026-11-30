function plot_vertical_profile(tr, F, R, dPhase, file1, file2)
% Plots the vertical profile: (1) altitude vs distance for each phase (SID,
% en-route, arrival+approach) with the minimum / maximum altitudes of the
% horizontal study; (2) whole route: altitude, speeds, thrust ratio and
% vertical speed.
% Input:  tr = trace (SI); F = fixes (d NM, alt_min, alt_max); R = results
%         (r_toc, r_tod); dPhase = [d end of SID, d end of en-route] (NM);
%         file1, file2 = output PNG files
M2FT = 1/0.3048; M2NM = 1/1852; MPS2KTS = 3600/1852; MPS2FPM = 60/0.3048;
X_PAD_FRAC = 0.02; Y_HEADROOM = 1.15; MACH_COLOR = [0 0.6 0];
FIG_W_IN = 6.7; FONT_PT = 8; DPI = 300;    % printed at the full A4 text width
FIG_OPTS = {'Visible', 'off', 'Theme', 'light', 'Units', 'inches', 'DefaultAxesFontSize', FONT_PT, 'DefaultTextFontSize', FONT_PT};
XLBL = 'Distancia desde el DER 36R (NM)';
r = tr.r*M2NM; h = tr.h*M2FT; d = [F.d];
lim = [0, dPhase, max(d)]; ttl = {'Salida (SID NANDO3R)', 'En-ruta (NANDO–ZUKKO)', 'Llegada ERREZ1A + ILS 21'};
PHASE_TILES = [1 4; 5 4; 13 4];        % tile index and width (columns) of each phase panel
ZOOMS = {'A', 'NANDO', 'LASPO', 2, 9; 'B', 'PLH', 'SIT', 2, 10; ...
         'C', 'PIKOG', 'ZUKKO', 2, 11; 'D', 'DER36R', 'MD047', 1, 12};   % letter, first/last fix, phase, tile
ZOOM_EVENT = {[], [], R.r_tod, []};    % TOD before PIKOG is part of zoom C
ZOOM_PAD_FRAC = 0.08; FRAME_PAD_FRAC = 0.04; FIG_H_IN = 8.0;
names = {F.name}; amin = [F.alt_min]; amax = [F.alt_max];
[zx, hidden] = zoom_ranges(ZOOMS, ZOOM_EVENT, names, d, ZOOM_PAD_FRAC);
f = figure(FIG_OPTS{:}, 'Position', [0 0 FIG_W_IN FIG_H_IN]);
t = tiledlayout(f, 4, 4, 'TileSpacing', 'compact', 'Padding', 'compact');
shown = names; shown(hidden) = {''};
for k = 1:3
    x = [lim(k), lim(k+1)] + [-1 1]*X_PAD_FRAC*(lim(k+1) - lim(k));
    j = d >= lim(k) - 1e-6 & d <= lim(k+1) + 1e-6; z = [ZOOMS{:,4}] == k;
    [ax, hp] = draw_panel(t, PHASE_TILES(k,:), ttl{k}, x, r, h, R);
    if k == 3, xlabel(ax, XLBL); end
    plot_fix_limits(d(j), amin(j), amax(j), shown(j), ...
        @(hl) on_phase_lines(ax, hp, hl, ZOOMS(z,1), zx(z,:), R, FRAME_PAD_FRAC, k == 1));
end
for z = 1:size(ZOOMS, 1)
    x = zx(z,:); j = d >= x(1) & d <= x(2);
    fprintf(2, '%s [devlog] plot_vertical_profile.zoom tag=%s x=%.1f-%.1f fixes=%d\n', ...
            char(datetime('now', 'Format', 'HH:mm:ss')), ZOOMS{z,1}, x, nnz(j));
    draw_panel(t, [ZOOMS{z,5} 1], sprintf('%s: %s–%s', ZOOMS{z,1:3}), x, r, h, R);
    plot_fix_limits(d(j), amin(j), amax(j), names(j));
end
plot_comma_ticks(f); exportgraphics(f, file1, 'Resolution', DPI, 'BackgroundColor', 'white'); close(f);

f = figure(FIG_OPTS{:}, 'Position', [0 0 FIG_W_IN 6.4]);
t = tiledlayout(f, 4, 1, 'TileSpacing', 'compact', 'Padding', 'compact');
ax = nexttile(t); plot(r, h, 'b-', 'LineWidth', 1.5); grid on; hold on; ax.YAxis.Exponent = 0;
mark_toc_tod(R, [0, max(r)]); ylim([0, Y_HEADROOM*max(h)]); ylabel('Altitud (ft)');
title(t, 'Perfil vertical LEMD 36R – LLBG 21 (B738, BADA 3.14)', 'FontSize', FONT_PT + 1, 'FontWeight', 'bold');
ax(2) = nexttile(t); plot(r, tr.cas*MPS2KTS, 'b-', r, tr.V*MPS2KTS, 'r-', 'LineWidth', 1.2); grid on;
yyaxis right; plot(r, tr.M, 'Color', MACH_COLOR, 'LineWidth', 1.2); ylim([0 1]); ylabel('Mach');
ax(2).YAxis(2).Color = MACH_COLOR; yyaxis left; ylabel('Velocidad (kt)');
legend('IAS (CAS)', 'TAS', 'Mach', 'Location', 'south', 'Orientation', 'horizontal');
ax(3) = nexttile(t); plot(r, 100*tr.Tr, 'b-', 'LineWidth', 1.2); grid on; ylabel('Empuje T/T_{max} (%)'); ylim([0, 100*Y_HEADROOM]);
ax(4) = nexttile(t); plot(r, tr.hdot*MPS2FPM, 'r-', 'LineWidth', 1.2); grid on; ylabel('Vel. vertical (fpm)');
linkaxes(ax, 'x'); xlim(ax(1), [0, max(r)]); xlabel(t, XLBL, 'FontSize', FONT_PT);
plot_comma_ticks(f); exportgraphics(f, file2, 'Resolution', DPI, 'BackgroundColor', 'white'); close(f);
end

function [zx, hidden] = zoom_ranges(Z, events, names, d, padFrac)
% x range of each zoom (its fixes and events, padded) and the fixes that are
% labelled only in a zoom.
zx = zeros(size(Z, 1), 2); hidden = false(size(d));
for z = 1:size(Z, 1)
    i = find(strcmp(names, Z{z,2})):find(strcmp(names, Z{z,3}));
    hidden(i) = true; xs = [d(i), events{z}];
    zx(z,:) = [min(xs), max(xs)] + [-1 1]*padFrac*(max(xs) - min(xs));
end
end

function [ax, hp] = draw_panel(t, tile, ttl, x, r, h, R)
ax = nexttile(t, tile(1), [1 tile(2)]); hold on; grid on; ax.YAxis.Exponent = 0; title(ttl);
if mod(tile(1) - 1, t.GridSize(2)) == 0, ylabel(ax, 'Altitud (ft)'); end
s = r >= x(1) & r <= x(2);
hp = plot(r(s), h(s), 'b-', 'LineWidth', 1.6);
mark_toc_tod(R, x); xlim(x);
end

function on_phase_lines(ax, hp, hl, tags, zx, R, padFrac, withLegend)
% Frames of the zooms of a phase panel and, once, the common legend; both
% before the fix labels so that these avoid them.
for z = 1:numel(tags)
    x = zx(z,:); ev = [R.r_toc, R.r_tod]; ev = ev(ev >= x(1) & ev <= x(2));
    y = arrayfun(@(e) hp.YData(find(hp.XData >= e, 1)), ev);
    for o = hl, y = [y, o.YData(o.XData >= x(1) & o.XData <= x(2))]; end %#ok<AGROW>
    y = [min(y), max(y)] + [-1 1]*padFrac*max(hp.YData);
    plot(ax, x([1 2 2 1 1]), y([1 1 2 2 1]), 'k-', 'LineWidth', 0.8, 'HandleVisibility', 'off');
    tx = text(ax, x(1), y(1), tags{z}, 'FontWeight', 'bold', 'VerticalAlignment', 'top', 'HorizontalAlignment', 'right');
    if tx.Extent(2) < 0, tx.Position(2) = y(2); tx.VerticalAlignment = 'bottom'; end
    fprintf(2, '%s [devlog] plot_vertical_profile.frame tag=%s y=%.0f-%.0f events=%d letter=%s\n', ...
            char(datetime('now', 'Format', 'HH:mm:ss')), tags{z}, y, numel(ev), tx.VerticalAlignment);
end
if ~withLegend, return; end
lg = legend(ax, [hp, hl], 'Perfil BADA', 'Altitud mínima', 'Altitud máxima', 'Orientation', 'horizontal');
title(lg, 'Sin marca = sin límite en la carta', 'FontWeight', 'normal'); lg.Layout.Tile = 'south';
end

function mark_toc_tod(R, x)
if R.r_toc >= x(1) && R.r_toc <= x(2)
    xline(R.r_toc, 'k:', 'TOC', 'LabelVerticalAlignment', 'middle', 'LabelHorizontalAlignment', 'right', 'HandleVisibility', 'off');
end
if R.r_tod >= x(1) && R.r_tod <= x(2)
    xline(R.r_tod, 'k:', 'TOD', 'LabelVerticalAlignment', 'middle', 'LabelHorizontalAlignment', 'left', 'HandleVisibility', 'off');
end
end
