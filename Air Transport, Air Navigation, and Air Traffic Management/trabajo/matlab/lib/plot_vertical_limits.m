function plot_vertical_limits(wp, ttl, pngfile)
% Distance/altitude plot of the minimum and maximum altitude at each fix.
% Input: wp (alt_min, alt_max, Total_dist in m), ttl = title, pngfile = output
FIG_IN = [5.4 3.0]; FONT_PT = 8; DPI = 300;   % printed size: 0.8 of the A4 text width
f = figure('Visible','off', 'Theme','light', 'Units','inches', 'Position', [0 0 FIG_IN], ...
           'DefaultAxesFontSize', FONT_PT, 'DefaultTextFontSize', FONT_PT);
hold on; grid on;
xlabel('Distancia (NM)'); ylabel('Altitud (ft)'); title(ttl);
wp = wp(~is_aux_point({wp.name}));   % fly-by aux points have no limit of a fix
plot_fix_limits([wp.Total_dist] / 1852, [wp.alt_min], [wp.alt_max], {wp.name}, @add_legend);
plot_comma_ticks(f); exportgraphics(f, pngfile, 'Resolution', DPI, 'BackgroundColor', 'white'); close(f);
end

function add_legend(h)
lg = legend(h, 'Altitud mínima', 'Altitud máxima', 'Location', 'southoutside', 'Orientation', 'horizontal');
title(lg, 'Sin marca = sin límite en la carta', 'FontWeight', 'normal');
end
