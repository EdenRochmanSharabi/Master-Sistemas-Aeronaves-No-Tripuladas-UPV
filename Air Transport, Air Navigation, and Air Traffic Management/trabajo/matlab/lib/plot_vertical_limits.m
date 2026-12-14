function plot_vertical_limits(wp, ttl, pngfile, fromFix)
% Limits of a phase against the distance flown from one of its fixes:
% minimum and maximum altitude at each fix (top) and maximum IAS (bottom),
% drawn as a step: on a descending procedure (arrival, approach) an IAS limit
% holds from its fix on, on a climbing one (SID, missed approach) up to it.
% Input: wp (alt_min, alt_max, ias_max, Total_dist in m, flown), ttl = title,
%        pngfile = output, fromFix = name of the fix at distance 0
FIG_IN = [5.4 4.2];
FONT_PT = 8;
DPI = 300;   % printed size: 0.8 of the A4 text width
ALT_ROWS = 2;                                 % altitude panel twice as tall as the IAS panel
IAS_PAD_KT = 20;
MIN_TICK_GAP_KT = 10;   % closer IAS limits share one label
X_PAD_FRAC = 0.03;
IAS_STYLE = {'-d', 'Color', [0.45 0.2 0.7], 'LineWidth', 1.5, 'MarkerSize', 4};
C = constants();
NL = chart_no_limit();
wp = wp(~is_aux_point({wp.name}));   % fly-by aux points have no limit of a fix
d = ([wp.Total_dist] - wp(strcmp({wp.name}, fromFix)).Total_dist) / C.NM2M;
f = figure('Visible','off', 'Theme','light', 'Units','inches', 'Position', [0 0 FIG_IN], ...
           'DefaultAxesFontSize', FONT_PT, 'DefaultTextFontSize', FONT_PT);
t = tiledlayout(f, ALT_ROWS + 1, 1, 'TileSpacing', 'compact', 'Padding', 'compact');
xl = [min(d), max(d)] + [-1 1]*X_PAD_FRAC*(max(d) - min(d));

axI = nexttile(t, ALT_ROWS + 1);
hold(axI, 'on');
grid(axI, 'on');
ias = [wp.ias_max];
ias(ias >= NL.ias_max_kt) = NaN;
amin = [wp.alt_min];
amin = amin(amin > NL.alt_min_ft);
descending = numel(amin) > 1 && amin(end) < amin(1);
[xs, ys, iFix] = leg_steps(d, ias, descending);
plot(axI, xs, ys, IAS_STYLE{:}, 'MarkerIndices', iFix, 'DisplayName', 'IAS máxima');
xlim(axI, xl);
ylabel(axI, 'IAS máx. (kt)');
xlabel(axI, sprintf('Distancia volada desde %s (NM)', fromFix));
v = unique(ias(~isnan(ias)));
if ~isempty(v)
    ylim(axI, [min(v) - IAS_PAD_KT, max(v) + IAS_PAD_KT]);
    yticks(axI, spaced_ticks(v, MIN_TICK_GAP_KT));
end

axA = nexttile(t, 1, [ALT_ROWS 1]);
hold(axA, 'on');
grid(axA, 'on');
ylabel(axA, 'Altitud (ft)');
title(axA, ttl);
xlim(axA, xl);
hI = plot(axA, NaN, NaN, IAS_STYLE{:}, ...
          'DisplayName', 'IAS máxima (panel inferior)');   % legend entry only
plot_fix_limits(d, [wp.alt_min], [wp.alt_max], {wp.name}, @(h) add_legend([h, hI]));
plot_comma_ticks(f);
exportgraphics(f, pngfile, 'Resolution', DPI, 'BackgroundColor', 'white');
close(f);
end

function v = spaced_ticks(v, gap)
% Drops the inner value of any pair closer than gap; the extremes stay.
k = 1;
for i = 2:numel(v)
    if v(i) - v(k) >= gap
        k = i;
    elseif i == numel(v) && k > 1
        v(k) = NaN;
        k = i;
    else
        v(i) = NaN;
    end
end
v = v(~isnan(v));
end

function add_legend(h)
drawn = arrayfun(@(o) any(~isnan(o.YData)), h(1:end-1));
lg = legend(h([drawn, true]), 'Orientation', 'horizontal');
lg.Layout.Tile = 'south';
end
