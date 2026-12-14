function h = plot_fix_limits(d, amin, amax, names, onLines, stepped)
% Draws the minimum / maximum altitude of each fix on the current axes, sets
% the y range and labels the fixes with vertical text clear of every line and
% text already drawn; a fix with an empty name keeps its markers unlabelled.
% onLines(h), if given, runs before the labels (e.g. to add the legend, which
% shrinks the axes). Fixes closer than a label width form a group whose
% labels alternate above / below, in order, with leader lines; a group of more
% than MAX_NAMED fixes gets one label "FIRST–LAST" instead. A single label is
% laid flat when no vertical spot is free. No leader crosses a line, so each
% label stays on its fix's side of the profile. Call it after the profile, the
% TOC/TOD xlines and xlim. Chart "no limit" values (minimum 0 ft; maximum 40000 ft or
% more, e.g. en-route FL660) are not drawn and do not stretch the axis.
% Input:
%        d = distance of each fix along the route (NM), numeric vector
%        amin = minimum altitude of each fix (ft), same length as d
%        amax = maximum altitude of each fix (ft), same length as d
%        names = fix names, cell array of char, same length as d ('' = no label)
%        onLines = (optional) function handle onLines(h), called with h before the
%             labels are placed, e.g. to add the legend; [] or omitted for none
%        stepped = (optional) logical, true when each minimum holds on the leg
%             ending at its fix (drawn as steps); default false
% Output:
%        h = [minimum line, maximum line], line handles for the legend
%            (DisplayName set)
NL = chart_no_limit();
Y_HEADROOM = 1.15;
MAX_NAMED = 3;
BOX_PAD = 1.25;                        % label length margin
PITCH_PAD = 1.05;                      % spacing of side-by-side labels, in text heights
GAP_FRAC = 0.05;                      % gap between a fix and its label, share of the y range
amin(amin <= NL.alt_min_ft) = NaN;
amax(amax >= NL.alt_max_ft) = NaN;
if nargin < 6
    stepped = false;
end
MIN_STYLE = {'-o', 'Color', [0 0.6 0], 'LineWidth', 1.5, 'DisplayName', 'Altitud mínima'};
if stepped
    [xs, ys, iFix] = leg_steps(d, amin);
    hMin = plot(xs, ys, MIN_STYLE{:}, 'MarkerIndices', iFix);
else
    hMin = plot(d, amin, MIN_STYLE{:});
end
h = [hMin, plot(d, amax, '--s', 'Color', [0.85 0 0], 'LineWidth', 1.5, ...
                'DisplayName', 'Altitud máxima')];
if nargin > 4 && ~isempty(onLines)
    onLines(h);
end
ax = gca;
xlim(ax, xlim(ax));
L = findobj(ax, 'Type', 'line');
ylim(ax, [0, Y_HEADROOM*max([L.YData])]);
xline_labels_to_text(ax);
y = amax;
y(isnan(y)) = amin(isnan(y));
k = find(~isnan(y(:)') & ~cellfun(@isempty, names(:)'));
T = gobjects(size(k));
len = zeros(size(k));
pitch = 0;
for j = 1:numel(k)
    T(j) = text(ax, d(k(j)), y(k(j)), names{k(j)}, 'FontSize', ax.FontSize, 'Rotation', 90, ...
                'Units', 'data', 'HorizontalAlignment', 'center', 'VerticalAlignment', 'middle');
    e = T(j).Extent;
    pitch = max(pitch, PITCH_PAD*e(3));
    len(j) = BOX_PAD*e(4);
end
gap = GAP_FRAC*diff(ylim(ax));
[c, grp] = spread(d(k), pitch/2);
done = false(size(k));
for g = unique(grp)
    inGrp = grp == g;
    m = inGrp;
    xs = d(k(m));
    ys = y(k(m));
    p = pitch;
    if nnz(m) > MAX_NAMED
        [m, c, len, p] = merge_group(T, m, c, len, BOX_PAD, PITCH_PAD);
        xs = c(m);
        ys = interp1(d(k(inGrp)), y(k(inGrp)), xs);
    end
    [box, ok] = place_group(ax, T(~done), xs, ys, y(k(inGrp)), c(m), p, len(m), gap);
    if ~ok && nnz(m) == 1
        T(m).Rotation = 0;
        e = T(m).Extent;
        len(m) = BOX_PAD*e(4);
        p = PITCH_PAD*e(3);
        [box, ok] = place_group(ax, T(~done), xs, ys, y(k(inGrp)), c(m), p, len(m), gap);
    end
    done(inGrp) = true;
    draw_group(ax, T(m), xs, ys, box, p);
end
end

function [m, c, len, p] = merge_group(T, m, c, len, boxPad, pitchPad)
% Keeps the first label of the group, renamed "FIRST–LAST" on one line and
% centred on the group; deletes the rest.
i = find(m);
first = i(1);
T(first).String = [T(first).String, '–', T(i(end)).String];
c(first) = mean(c(i));
e = T(first).Extent;
len(first) = boxPad*e(4);
p = pitchPad*e(3);
delete(T(i(2:end)));
m(i(2:end)) = false;
end

function [c, grp] = spread(x, p)
% Label centres at least p apart, in the order of x: runs of labels that
% would overlap form a group spaced evenly about the mean of its fixes.
c = x(:)';
grp = 1:numel(c);
moved = true;
while moved
    moved = false;
    for i = 2:numel(c)
        if c(i) - c(i-1) < p*(1 - 1e-9)
            m = grp == grp(i-1) | grp == grp(i);
            grp(m) = grp(i-1);
            n = nnz(m);
            c(m) = mean(x(m)) + ((1:n) - (n + 1)/2)*p;
            moved = true;
        end
    end
end
end

function [box, ok] = place_group(ax, self, x, y, yGrp, c, p, len, gap)
% Boxes [x1 x2 y1 y2] (one row per label) for the first free spot of the
% group: labels alternate above / below its fixes (altitudes yGrp), shifted
% sideways and then away from them; the leader of label i starts at x(i), y(i).
MAX_SHIFT = 4;                         % largest sideways shift tried, in label widths
MAX_LEVELS = 10;                       % steps of one gap away from the fixes
EDGE_PAD_PT = 4;                       % clearance from the y axes, in points
pos = getpixelposition(ax);
xPad = EDGE_PAD_PT*get(0, 'ScreenPixelsPerInch')/72*diff(ax.XLim)/pos(3);
xl = ax.XLim + [1 -1]*xPad;
yl = ax.YLim;
[B, X, Y] = obstacles(ax, self);
shifts = [0, reshape([-1; 1]*(0.5:0.5:MAX_SHIFT), 1, [])]*p;
n = numel(c);
alt = mod(0:n - 1, 2)' == 1;
one = true(n, 1);
sides = {alt, ~alt, ~one, one};        % below flags: alternating, then all on one side
cx = {c(:), c(:), mean(c) + ((1:n)' - (n + 1)/2)*p, mean(c) + ((1:n)' - (n + 1)/2)*p};
for lev = 0:MAX_LEVELS
    for s = shifts
        for v = 1:numel(sides)
            below = sides{v};
            top = min(yGrp) - gap*(1 + lev);
            bot = max(yGrp) + gap*(1 + lev);
            y12 = [bot + 0*len(:), bot + len(:)];
            y12(below,:) = [top - len(below)', top + 0*len(below)'];
            box = [cx{v} + s - p/2, cx{v} + s + p/2, y12];
            if any(box(:,1) < xl(1) | box(:,2) > xl(2) | box(:,3) < yl(1) | box(:,4) > yl(2))
                continue;
            end
            if any(arrayfun(@(i) boxes_overlap(B, box(i,:)) || ...
                                 segments_hit_box(X, Y, box(i,:)), 1:numel(c)))
                continue;
            end
            if any(arrayfun(@(i) leader_hits_text(leader(x(i), y(i), box(i,:)), B), 1:numel(c)))
                continue;
            end
            if any(arrayfun(@(i) leader_crosses(leader(x(i), y(i), box(i,:)), X, Y), 1:numel(c)))
                continue;
            end
            ok = true;
            return;
        end
    end
end
ok = false;
top = min(yGrp) - gap;
box = [c(:) - p/2, c(:) + p/2, top - len(:), repmat(top, numel(len), 1)];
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
        plot(ax, s(:,1), s(:,2), '-', 'Color', [0.5 0.5 0.5], 'LineWidth', 0.5, ...
             'HandleVisibility', 'off');
        n = n + 1;
    end
end
end

function s = leader(x, y, b)
% Segment from the fix to the near end of its label box.
yb = b(4);
if b(3) > y
    yb = b(3);
end
s = [x, y; mean(b(1:2)), yb];
end

function [B, X, Y] = obstacles(ax, self)
% Text boxes B (rows [x1 x2 y1 y2]) and NaN-separated polyline X, Y of all
% lines and xlines of the axes, except the labels being placed.
T = findall(ax, 'Type', 'text');
T = T(~ismember(T, self) & ~cellfun(@isempty, {T.String}'));
E = reshape([T.Extent], 4, [])';
B = [E(:,1), E(:,1) + E(:,3), E(:,2), E(:,2) + E(:,4)];
X = [];
Y = [];
for o = findall(ax, 'Type', 'line')'
    X = [X, o.XData, NaN]; %#ok<AGROW>
    Y = [Y, o.YData, NaN]; %#ok<AGROW>
end
for o = findall(ax, 'Type', 'constantline')'
    X = [X, o.Value, o.Value, NaN]; %#ok<AGROW>
    Y = [Y, ax.YLim, NaN]; %#ok<AGROW>
end
end

function hit = boxes_overlap(B, r)
hit = any(B(:,1) < r(2) & B(:,2) > r(1) & B(:,3) < r(4) & B(:,4) > r(3));
end

function hit = leader_hits_text(s, B)
hit = any(arrayfun(@(k) segments_hit_box(s(:,1)', s(:,2)', B(k,:)), 1:size(B, 1)));
end

function hit = leader_crosses(s, X, Y)
% True when the leader s crosses the polyline X, Y away from its fix, which
% lies on its own limit lines; keeps each label on the fix's side of them.
FIX_T = 1e-6;
xa = X(1:end-1);
dx = X(2:end) - xa;
ya = Y(1:end-1);
dy = Y(2:end) - ya;
r = diff(s);
qx = xa - s(1,1);
qy = ya - s(1,2);
den = r(1)*dy - r(2)*dx;
t = (qx.*dy - qy.*dx)./den;
u = (qx*r(2) - qy*r(1))./den;
hit = any(den ~= 0 & t > FIX_T & t <= 1 & u >= 0 & u <= 1);
end

function hit = segments_hit_box(X, Y, r)
% Exact test of the polyline (NaN-separated) against an axis-aligned box.
xa = X(1:end-1);
xb = X(2:end);
ya = Y(1:end-1);
yb = Y(2:end);
k = ~isnan(xa + xb + ya + yb) & max(xa, xb) >= r(1) & min(xa, xb) <= r(2);
xa = xa(k);
xb = xb(k);
ya = ya(k);
yb = yb(k);
t1 = zeros(size(xa));
t2 = ones(size(xa));
s = xb ~= xa;
ta = (r(1) - xa(s))./(xb(s) - xa(s));
tb = (r(2) - xa(s))./(xb(s) - xa(s));
t1(s) = max(0, min(ta, tb));
t2(s) = min(1, max(ta, tb));
y1 = ya + t1.*(yb - ya);
y2 = ya + t2.*(yb - ya);
hit = any(max(y1, y2) >= r(3) & min(y1, y2) <= r(4));
end

function xline_labels_to_text(ax)
% Moves xline labels (TOC/TOD) to horizontal text at the top of the axes so
% that the fix labels can avoid them; a label that would leave the axes goes
% to the other side of its line.
for o = findall(ax, 'Type', 'constantline')'
    if isempty(o.Label)
        continue;
    end
    right = strcmp(o.LabelHorizontalAlignment, 'right');
    al = {'left', 'right'};
    txt = {[o.Label ' '], [' ' o.Label]};
    t = text(ax, o.Value, ax.YLim(2), txt{1 + right}, 'Units', 'data', 'FontWeight', 'bold', ...
             'HorizontalAlignment', al{2 - right}, 'VerticalAlignment', 'top');
    e = t.Extent;
    flip = e(1) < ax.XLim(1) || e(1) + e(3) > ax.XLim(2);
    if flip
        t.String = txt{2 - right};
        t.HorizontalAlignment = al{1 + right};
    end
    o.Label = '';
end
end
