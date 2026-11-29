% TEST_PLOT_FIX_LIMITS  Fix labels of a crowded, made-up profile must not
% overlap each other nor be crossed by the profile line; a run of more than
% three close fixes gets one "FIRST–LAST" label, uncrossed by the TOC; FL660 maxima are hidden and
% do not stretch the y axis. A fix with an empty name keeps its marker
% unlabelled; the legend added by onLines is in place before the labels; an
% xline label that would leave the axes goes to the other side.
% Run: matlab -batch "cd matlab; test_plot_fix_limits"
addpath(fullfile(fileparts(mfilename('fullpath')), 'lib'));
d = [90 128 147 160 164 179 225 270 600];
amin = [15500 15500 15500 14500 14500 14500 24500 24500 20000]; amax = 66000*ones(size(d));
names = {'NANDO','FENXE','MABUX','RETBA','MOPIR','LASPO','ORVUS','GODOX',''};
f = figure('Visible', 'off', 'Position', [0 0 950 380]); hold on;
prof = plot([50 147 1950], [22000 35000 35000], 'b-');
xline(147, 'k:', 'TOC', 'LabelHorizontalAlignment', 'right');
xline(1945, 'k:', 'TOD', 'LabelHorizontalAlignment', 'right'); xlim([50 1950]);
h = plot_fix_limits(d, amin, amax, names, @(h) legend(h, 'mín', 'máx', 'Location', 'southoutside'));
assert(numel(findall(f, 'Type', 'legend')) == 1, 'onLines must add the legend');
assert(h(1).YData(end) == 20000, 'an unnamed fix keeps its marker');
assert(~any(arrayfun(@(t) abs(t.Position(1) - 600) < 1, findall(gca, 'Type', 'text'))), 'an unnamed fix gets no label');
assert(all(isnan(h(2).YData)), 'FL660 maxima must not be drawn');
assert(max(ylim) < 66000, 'FL660 maxima must not stretch the y axis');
T = findall(gca, 'Type', 'text'); T = T(~cellfun(@isempty, {T.String}));
merged = cellfun(@(s) any(contains(s, '–')), {T.String});
assert(any(merged), 'the crowded run of fixes must get one "FIRST–LAST" label');
assert(numel(T) < numel(names), 'merged and unnamed fixes must not have their own labels');
E = reshape([T.Extent], 4, [])'; B = [E(:,1), E(:,1) + E(:,3), E(:,2), E(:,2) + E(:,4)];
assert(all(B(:,1) >= 50 & B(:,2) <= 1950), 'every label must stay inside the x range');
for i = 1:size(B, 1)
    for j = i+1:size(B, 1)
        assert(~(B(i,1) < B(j,2) && B(i,2) > B(j,1) && B(i,3) < B(j,4) && B(i,4) > B(j,3)), ...
               'labels %s and %s overlap', T(i).String, T(j).String);
    end
    xs = linspace(B(i,1), B(i,2), 50); ys = interp1(prof.XData, prof.YData, xs);
    assert(~any(ys >= B(i,3) & ys <= B(i,4)), 'profile crosses label %s', T(i).String);
    assert(ismember(strtrim(T(i).String), {'TOC'}) || ~(B(i,1) < 147 && B(i,2) > 147), 'TOC crosses label %s', T(i).String);
end
close(f); fprintf('test_plot_fix_limits: OK (%d labels)\n', size(B, 1));
