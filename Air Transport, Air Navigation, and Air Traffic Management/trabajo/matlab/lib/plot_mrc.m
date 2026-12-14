function plot_mrc(C, h_cruise, m_cru, file)
% Specific range against Mach at the cruise altitude and mass, with the MRC and
% LRC points (section 6.3.1), printed at 0.72 of the A4 text width.
% Input:  C = cruise speeds (see cruise_speeds: M, mileage, M_mrc, M_lrc);
%         h_cruise = cruise altitude (ft); m_cru = cruise mass (kg); file = PNG path
% Output: none; writes the PNG
MRC_FIG_IN = [4.8 3.0];
MRC_FONT_PT = 8;
PER_T = 1000;   % mileage per 1000 kg
THIN_SPACE = char(8201);
f = figure('Visible','off', 'Theme','light', 'Units','inches', 'Position', [0 0 MRC_FIG_IN], ...
           'DefaultAxesFontSize', MRC_FONT_PT);
plot(C.M, C.mileage*PER_T, 'b-', 'LineWidth', 1.5);
hold on;
grid on;
plot(C.M_mrc, C.mileage(C.M == C.M_mrc)*PER_T, 'rx', C.M_lrc, C.mileage(C.M == C.M_lrc)*PER_T, 'bx', ...
     'MarkerSize', 10, 'LineWidth', 2);
xlabel('Mach');
ylabel('Alcance específico (NM / 1000 kg)');
legend('BADA B738', 'MRC', 'LRC', 'Location', 'southeast');
thousands = @(x) regexprep(sprintf('%.0f', x), '\d(?=(\d{3})+$)', ['$0' THIN_SPACE]);
title(sprintf('Crucero a %s ft, masa %s kg', thousands(h_cruise), thousands(m_cru)));
plot_comma_ticks(f);
exportgraphics(f, file, 'Resolution', 300, 'BackgroundColor', 'white');
close(f);
end
