% TEST_PLOT_FIX_LIMITS  Fix labels of a crowded, made-up profile must not
% overlap each other nor be crossed by the profile line; a run of more than
% three close fixes gets one "FIRST–LAST" label, uncrossed by the TOC; FL660 maxima are hidden and
% do not stretch the y axis. A fix with an empty name keeps its marker
% unlabelled; the legend added by onLines is in place before the labels; an
% xline label that would leave the axes goes to the other side. In a SID-like
% climb, no leader line crosses the profile.
% Run: matlab -batch "cd matlab; test_plot_fix_limits"
addpath(fullfile(fileparts(mfilename('fullpath')), 'lib'));
d = [90 128 147 160 164 179 225 270 600];
amin = [15500 15500 15500 14500 14500 14500 24500 24500 20000];
amax = 66000*ones(size(d));
names = {'NANDO','FENXE','MABUX','RETBA','MOPIR','LASPO','ORVUS','GODOX',''};
f = figure('Visible', 'off', 'Position', [0 0 950 380]);
hold on;
prof = plot([50 147 1950], [22000 35000 35000], 'b-');
xline(147, 'k:', 'TOC', 'LabelHorizontalAlignment', 'right');
xline(1945, 'k:', 'TOD', 'LabelHorizontalAlignment', 'right');
xlim([50 1950]);
h = plot_fix_limits(d, amin, amax, names, @(h) legend(h, 'mín', 'máx', 'Location', 'southoutside'));
assert(numel(findall(f, 'Type', 'legend')) == 1, 'onLines must add the legend');
assert(h(1).YData(end) == 20000, 'an unnamed fix keeps its marker');
assert(~any(arrayfun(@(t) abs(t.Position(1) - 600) < 1, findall(gca, 'Type', 'text'))), ...
       'an unnamed fix gets no label');
assert(all(isnan(h(2).YData)), 'FL660 maxima must not be drawn');
assert(max(ylim) < 66000, 'FL660 maxima must not stretch the y axis');
T = findall(gca, 'Type', 'text');
T = T(~cellfun(@isempty, {T.String}));
merged = cellfun(@(s) any(contains(s, '–')), {T.String});
assert(any(merged), 'the crowded run of fixes must get one "FIRST–LAST" label');
assert(numel(T) < numel(names), 'merged and unnamed fixes must not have their own labels');
E = reshape([T.Extent], 4, [])';
B = [E(:,1), E(:,1) + E(:,3), E(:,2), E(:,2) + E(:,4)];
assert(all(B(:,1) >= 50 & B(:,2) <= 1950), 'every label must stay inside the x range');
for i = 1:size(B, 1)
    for j = i+1:size(B, 1)
        assert(~(B(i,1) < B(j,2) && B(i,2) > B(j,1) && B(i,3) < B(j,4) && B(i,4) > B(j,3)), ...
               'labels %s and %s overlap', T(i).String, T(j).String);
    end
    xs = linspace(B(i,1), B(i,2), 50);
    ys = interp1(prof.XData, prof.YData, xs);
    assert(~any(ys >= B(i,3) & ys <= B(i,4)), 'profile crosses label %s', T(i).String);
    assert(ismember(strtrim(T(i).String), {'TOC'}) || ~(B(i,1) < 147 && B(i,2) > 147), ...
           'TOC crosses label %s', T(i).String);
end
close(f);

f = figure('Visible', 'off', 'Units', 'inches', 'Position', [0 0 6.7 1.8], 'DefaultAxesFontSize', 8);
hold on;
prof = plot([0 5 7 17 18 41 50 93], [2000 5000 5400 11000 11300 20700 21800 29500], 'b-', 'LineWidth', 1.6);
xlim([-2 95]);
plot_fix_limits([0 1.5 3.9 16.5 21.6 41 62.6 93], [2000 2500 3300 7500 9200 15500 15500 15500], ...
                66000*ones(1, 8), {'','','','MD048','MD049','MD824','MD922','NANDO'});
T = findall(gca, 'Type', 'text');
E = reshape([T.Extent], 4, [])';
assert(all(E(:,2) >= 0 & E(:,2) + E(:,4) <= max(ylim)), 'every label must stay inside the y range');
P = [prof.XData; prof.YData];
for o = findall(gca, 'Type', 'line', 'LineWidth', 0.5)'
    s = [o.XData; o.YData];
    for i = 1:size(P, 2) - 1
        A = [s(:,2) - s(:,1), P(:,i) - P(:,i+1)];
        if abs(det(A)) < eps
            continue;
        end
        tu = A \ (P(:,i) - s(:,1));
        assert(~all(tu > 1e-6 & tu <= 1), 'a leader crosses the profile at x = %.1f', s(1,1));
    end
end
close(f);

EDGE_CLEAR_WIDTHS = 0.3;
f = figure('Visible', 'off', 'Units', 'inches', 'Position', [0 0 5.4 3.0], 'DefaultAxesFontSize', 8);
hold on;
plot_fix_limits([0 11.9 15.4 22.3 38.7], [4000 6000 4000 3500 183], 66000*ones(1, 5), ...
                {'TOPPU','GINTU','RABIN','OFFIK','THR21'}, ...
                @(h) legend(h, 'mín', 'máx', 'Location', 'southoutside'));
T = findall(gca, 'Type', 'text');
E = reshape([T.Extent], 4, [])';
xl = xlim;
assert(all(E(:,1) - xl(1) >= EDGE_CLEAR_WIDTHS*E(:,3)), 'a label touches the left edge of the axes');
close(f);
fprintf('test_plot_fix_limits: OK (%d labels)\n', size(B, 1));
