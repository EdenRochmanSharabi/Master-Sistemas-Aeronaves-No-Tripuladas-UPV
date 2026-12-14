function plot_branch_profile(tr, F, marks, d0, ttl, file)
% Altitude and IAS of one approach branch against the distance flown from its
% first fix, with the chart limits of its fixes, in the style of the arrival
% panel of plot_vertical_profile.
% Input:  tr = build_profile trace (SI); F = fixes of the branch (load_phase_table:
%         d NM along the route, alt_min, alt_max ft, ias_max kt); marks = [d (NM);
%         h (ft)] of the leg starts; d0 = route distance of F(1) (NM);
%         ttl = title; file = output PNG
K = constants();
NL = chart_no_limit();
FIG_IN = [6.7 5.0];
FONT_PT = 8;
DPI = 300;   % printed at the full A4 text width
ALT_ROWS = 2;
X_PAD_FRAC = 0.03;
X_PAD_RIGHT_FRAC = 0.1;   % room for the threshold label beside its point
START_TOL_NM = 0.01;   % the first leg may start up to 1 m short of F(1)
IAS_LIM_STYLE = {'--', 'Color', [0.85 0 0.85], 'LineWidth', 2.0};
MARK_STYLE = {'d', 'MarkerSize', 7, 'MarkerFaceColor', [1 0.85 0], 'MarkerEdgeColor', [0.2 0.2 0.2], ...
              'LineWidth', 0.5, 'LineStyle', 'none', ...
              'DisplayName', 'Inicio de tramo'};
d = [F.d] - d0;
r = tr.r*K.M2NM - d0;
s = r >= -START_TOL_NM;
xl = [-X_PAD_FRAC, 1 + X_PAD_RIGHT_FRAC]*max(d);
f = figure('Visible','off', 'Theme','light', 'Units','inches', 'Position', [0 0 FIG_IN], ...
           'DefaultAxesFontSize', FONT_PT, 'DefaultTextFontSize', FONT_PT);
t = tiledlayout(f, ALT_ROWS + 1, 1, 'TileSpacing', 'compact', 'Padding', 'compact');

axA = nexttile(t, 1, [ALT_ROWS 1]);
hold(axA, 'on');
grid(axA, 'on');
axA.YAxis.Exponent = 0;
hp = plot(axA, r(s), tr.h(s)*K.M2FT, 'b-', 'LineWidth', 2.2, 'DisplayName', 'Perfil BADA');
hm = plot(axA, marks(1,:) - d0, marks(2,:), MARK_STYLE{:});
xlim(axA, xl);
ylabel(axA, 'Altitud (ft)');
title(axA, ttl);
names = {F.name};
names(~cellfun(@isempty, regexp(names, '^ARC\d+$', 'once'))) = {''};   % RF arc points: no label
plot_fix_limits(d, [F.alt_min], [F.alt_max], names, ...
    @(h) legend(axA, [hp, h, hm], 'Location', 'northeast'));
uistack(hm, 'top');   % leg starts over the limit markers they sit on

axI = nexttile(t, ALT_ROWS + 1);
hold(axI, 'on');
grid(axI, 'on');
ias = [F.ias_max];
ias(ias >= NL.ias_max_kt) = NaN;
[xs, ys] = leg_steps(d, ias, true);
plot(axI, r(s), tr.cas(s)*K.MPS2KTS, 'b-', 'LineWidth', 1.2, 'DisplayName', 'IAS (CAS)');
plot(axI, xs, ys, IAS_LIM_STYLE{:}, 'DisplayName', 'IAS máx. (carta)');
xlim(axI, xl);
ylabel(axI, 'IAS (kt)');
xlabel(axI, sprintf('Distancia volada desde %s (NM)', F(1).name));
legend(axI, 'Location', 'southwest');
plot_comma_ticks(f);
exportgraphics(f, file, 'Resolution', DPI, 'BackgroundColor', 'white');
close(f);
end
