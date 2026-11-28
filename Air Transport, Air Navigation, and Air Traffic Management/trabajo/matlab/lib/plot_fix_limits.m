function h = plot_fix_limits(d, amin, amax, names)
% Draws the minimum / maximum altitude of each fix on the current axes, sets
% the y range and labels the fixes with vertical text clear of every line and
% text already drawn. Fixes closer than a label width form a group whose
% labels alternate above / below, in order, with leader lines. Call it after the profile, the TOC/TOD
% xlines and xlim. Chart "no limit" values (minimum 0 ft; maximum 40000 ft or
% more, e.g. en-route FL660) are not drawn and do not stretch the axis.
% Input:  d (NM), amin, amax (ft), names (cell array of fix names)
% Output: h = [minimum line, maximum line] for the legend
NO_MIN_FT = 0; NO_MAX_FT = 40000;
Y_HEADROOM = 1.15; LABEL_FONT = 9;
BOX_PAD = 1.25;                        % label length margin, also absorbs the legend shrinking the axes
PITCH_PAD = 1.05;                      % spacing of side-by-side labels, in text heights
GAP_FRAC = 0.03;                       % gap between a fix and its label, share of the y range
amin(amin <= NO_MIN_FT) = NaN; amax(amax >= NO_MAX_FT) = NaN;
h = [plot(d, amin, '-o',  'Color', [0 0.6 0],   'LineWidth', 1.5), ...
     plot(d, amax, '--s', 'Color', [0.85 0 0], 'LineWidth', 1.5)];
ax = gca; xlim(ax, xlim(ax));
L = findobj(ax, 'Type', 'line');
ylim(ax, [0, Y_HEADROOM*max([L.YData])]);
xline_labels_to_text(ax);
y = amax; y(isnan(y)) = amin(isnan(y)); k = find(~isnan(y));
T = gobjects(size(k)); len = zeros(size(k)); pitch = 0;
for j = 1:numel(k)
    T(j) = text(ax, d(k(j)), y(k(j)), names{k(j)}, 'FontSize', LABEL_FONT, 'Rotation', 90, ...
                'Units', 'data', 'HorizontalAlignment', 'center', 'VerticalAlignment', 'middle');
    e = T(j).Extent; pitch = max(pitch, PITCH_PAD*e(3)); len(j) = BOX_PAD*e(4);
end
gap = GAP_FRAC*diff(ylim(ax));
[c, grp] = spread(d(k), pitch/2);
nLead = 0; nMiss = 0; done = false(size(k));
for g = unique(grp)
    m = grp == g;
    [box, ok] = place_group(ax, T(~done), d(k(m)), y(k(m)), c(m), pitch, len(m), gap);
    nMiss = nMiss + ~ok; done(m) = true;
    nLead = nLead + draw_group(ax, T(m), d(k(m)), y(k(m)), box, pitch);
end
fprintf(2, '%s [devlog] plot_fix_limits.labels n=%d groups=%d leaders=%d no_free_spot=%d\n', ...
        char(datetime('now', 'Format', 'HH:mm:ss')), numel(k), numel(unique(grp)), nLead, nMiss);
end

function [c, grp] = spread(x, p)
% Label centres at least p apart, in the order of x: runs of labels that
% would overlap form a group spaced evenly about the mean of its fixes.
c = x(:)'; grp = 1:numel(c); moved = true;
while moved
    moved = false;
    for i = 2:numel(c)
        if c(i) - c(i-1) < p*(1 - 1e-9)
            m = grp == grp(i-1) | grp == grp(i); grp(m) = grp(i-1); n = nnz(m);
            c(m) = mean(x(m)) + ((1:n) - (n + 1)/2)*p; moved = true;
        end
    end
end
end

function [box, ok] = place_group(ax, self, x, y, c, p, len, gap)
% Boxes [x1 x2 y1 y2] (one row per label) for the first free spot of the
% group: labels alternate above / below its fixes, shifted sideways and then
% away from them.
MAX_SHIFT = 4;                         % largest sideways shift tried, in label widths (half steps)
MAX_LEVELS = 10;                       % steps of one gap away from the fixes
xl = ax.XLim; yl = ax.YLim;
[B, X, Y] = obstacles(ax, self);
shifts = [0, reshape([-1; 1]*(0.5:0.5:MAX_SHIFT), 1, [])]*p;
n = numel(c); alt = mod(0:n - 1, 2)' == 1; one = true(n, 1);
sides = {alt, ~alt, ~one, one};        % below flags: alternating, then all on one side
cx = {c(:), c(:), mean(c) + ((1:n)' - (n + 1)/2)*p, mean(c) + ((1:n)' - (n + 1)/2)*p};
for lev = 0:MAX_LEVELS
    for s = shifts
        for v = 1:numel(sides)
            below = sides{v};
            top = min(y) - gap*(1 + lev); bot = max(y) + gap*(1 + lev);
            y12 = [bot + 0*len(:), bot + len(:)];
            y12(below,:) = [top - len(below)', top + 0*len(below)'];
            box = [cx{v} + s - p/2, cx{v} + s + p/2, y12];
            if any(box(:,1) < xl(1) | box(:,2) > xl(2) | box(:,3) < yl(1) | box(:,4) > yl(2)), continue; end
            if any(arrayfun(@(i) boxes_overlap(B, box(i,:)) || segments_hit_box(X, Y, box(i,:)), 1:numel(c))), continue; end
            if any(arrayfun(@(i) leader_hits_text(leader(x(i), y(i), box(i,:)), B), 1:numel(c))), continue; end
            ok = true; return;
        end
    end
end
ok = false; top = min(y) - gap; box = [c(:) - p/2, c(:) + p/2, top - len(:), repmat(top, numel(len), 1)];
end

function n = draw_group(ax, T, x, y, box, p)
% Moves the labels into their boxes and draws a leader when a box is not
% straight above / below its fix.
LEADER_GAP = 0.3;                      % sideways offset (label widths) that needs a leader
n = 0;
for i = 1:numel(T)
    T(i).Position = [mean(box(i,1:2)), mean(box(i,3:4)), 0];
    s = leader(x(i), y(i), box(i,:));
    if abs(s(2,1) - x(i)) > LEADER_GAP*p || numel(T) > 1
        plot(ax, s(:,1), s(:,2), '-', 'Color', [0.5 0.5 0.5], 'LineWidth', 0.5, 'HandleVisibility', 'off');
        n = n + 1;
    end
end
end

function s = leader(x, y, b)
% Segment from the fix to the near end of its label box.
yb = b(4); if b(3) > y, yb = b(3); end
s = [x, y; mean(b(1:2)), yb];
end

function [B, X, Y] = obstacles(ax, self)
% Text boxes B (rows [x1 x2 y1 y2]) and NaN-separated polyline X, Y of all
% lines and xlines of the axes, except the labels being placed.
T = findall(ax, 'Type', 'text'); T = T(~ismember(T, self) & ~cellfun(@isempty, {T.String}'));
E = reshape([T.Extent], 4, [])';
B = [E(:,1), E(:,1) + E(:,3), E(:,2), E(:,2) + E(:,4)];
X = []; Y = [];
for o = findall(ax, 'Type', 'line')'
    X = [X, o.XData, NaN]; Y = [Y, o.YData, NaN]; %#ok<AGROW>
end
for o = findall(ax, 'Type', 'constantline')'
    X = [X, o.Value, o.Value, NaN]; Y = [Y, ax.YLim, NaN]; %#ok<AGROW>
end
end

function hit = boxes_overlap(B, r)
hit = any(B(:,1) < r(2) & B(:,2) > r(1) & B(:,3) < r(4) & B(:,4) > r(3));
end

function hit = leader_hits_text(s, B)
hit = any(arrayfun(@(k) segments_hit_box(s(:,1)', s(:,2)', B(k,:)), 1:size(B, 1)));
end

function hit = segments_hit_box(X, Y, r)
% Exact test of the polyline (NaN-separated) against an axis-aligned box.
xa = X(1:end-1); xb = X(2:end); ya = Y(1:end-1); yb = Y(2:end);
k = ~isnan(xa + xb + ya + yb) & max(xa, xb) >= r(1) & min(xa, xb) <= r(2);
xa = xa(k); xb = xb(k); ya = ya(k); yb = yb(k);
t1 = zeros(size(xa)); t2 = ones(size(xa)); s = xb ~= xa;
ta = (r(1) - xa(s))./(xb(s) - xa(s)); tb = (r(2) - xa(s))./(xb(s) - xa(s));
t1(s) = max(0, min(ta, tb)); t2(s) = min(1, max(ta, tb));
y1 = ya + t1.*(yb - ya); y2 = ya + t2.*(yb - ya);
hit = any(max(y1, y2) >= r(3) & min(y1, y2) <= r(4));
end

function xline_labels_to_text(ax)
% Moves xline labels (TOC/TOD) to horizontal text at the top of the axes so
% that the fix labels can avoid them.
for o = findall(ax, 'Type', 'constantline')'
    if isempty(o.Label), continue; end
    right = strcmp(o.LabelHorizontalAlignment, 'right');
    al = {'left', 'right'}; txt = {[o.Label ' '], [' ' o.Label]};
    text(ax, o.Value, ax.YLim(2), txt{1 + right}, 'Units', 'data', 'FontWeight', 'bold', ...
         'HorizontalAlignment', al{2 - right}, 'VerticalAlignment', 'top');
    o.Label = '';
end
end
