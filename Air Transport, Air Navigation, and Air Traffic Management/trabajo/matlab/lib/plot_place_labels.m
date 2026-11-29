function plot_place_labels(ax, names, fx, fy, xl, yl, fontPt, blocked, route)
% Horizontal fix labels on a map, on a white box next to each fix and clear
% of the other labels, the fixes, the blocked boxes and the route line. Runs of CLUSTER_MIN+ consecutive close
% fixes get two rows of labels (place_cluster); every other fix takes the
% nearest free spot around it, in route order (8 directions, growing distance).
% Input: ax; names (cell); fx, fy = fix positions (data units); xl, yl = visible
%        x / y range; fontPt = label size; blocked = rows [x ymin w h] and
%        route = polyline [x y] to keep clear (both optional)
ROUTE_STEP_FRAC = 0.003;
if nargin < 8, blocked = zeros(0, 4); end
if nargin == 9, blocked = [blocked; route_points(route, ROUTE_STEP_FRAC * diff(xl))]; end
OFF_FRAC = 0.012; MARKER_FRAC = 0.008; PAD_FRAC = 0.002; RINGS = [1 1.5 2 2.5 3 4]; LEADER_RING = 2;
CLUSTER_OFF = 1.2; CLUSTER_MIN = 3;
span = diff(xl); off = OFF_FRAC * span; half = MARKER_FRAC * span; pad = PAD_FRAC * span;
up = 1 - 2*strcmp(ax.YDir, 'reverse');      % +1 when larger y is higher on the page
dirs = [0 up; 0 -up; 1 0; -1 0; 1 up; -1 up; 1 -up; -1 -up];   % above / below first: keeps labels off an east-west route
cand = kron(RINGS', dirs); ring = kron(RINGS', ones(size(dirs,1), 1));
ha = {'right','center','left'}; va = {'top','middle','bottom'};
placed = [fx(:)-half, fy(:)-half, 2*half*ones(numel(fx),2); blocked];
grp = cumsum([1; hypot(diff(fx(:)), diff(fy(:))) > CLUSTER_OFF*off]);
inCluster = false(numel(names), 1);
for g = unique(grp)'
  m = find(grp == g);
  if numel(m) < CLUSTER_MIN, continue; end
  placed = place_cluster(ax, names, fx, fy, m, placed, off, pad, xl, up, fontPt);
  inCluster(m) = true;
end
for i = find(~inCluster)'
  ok = false;
  for c = 1:size(cand,1)
    dx = cand(c,1); dy = cand(c,2);
    t = text(ax, fx(i) + dx*off, fy(i) + dy*off, names{i}, 'FontSize', fontPt, 'HorizontalAlignment', ha{2 + sign(dx)}, ...
      'VerticalAlignment', va{2 + sign(dy)*up}, 'BackgroundColor', [1 1 1 0.75], 'Margin', 0.5, 'Clipping', 'on');
    e = lower_box(t) + [-pad -pad 2*pad 2*pad];
    clash = any(e(1) < placed(:,1)+placed(:,3) & placed(:,1) < e(1)+e(3) & e(2) < placed(:,2)+placed(:,4) & placed(:,2) < e(2)+e(4));
    if ~clash && e(1) > xl(1) && e(1)+e(3) < xl(2) && e(2) > yl(1) && e(2)+e(4) < yl(2)
      placed(end+1,:) = e; ok = true; %#ok<AGROW>
      if ring(c) >= LEADER_RING, plot(ax, [fx(i) fx(i)+dx*off], [fy(i) fy(i)+dy*off], '-', 'Color', [0.3 0.3 0.3], 'LineWidth', 0.5, 'HandleVisibility', 'off'); end
      break
    end
    delete(t);
  end
  fprintf(2, '%s [devlog] plot_place_labels.label name=%s placed=%d cand=%d\n', datestr(now,'HH:MM:SS'), names{i}, ok, c);
end
end

function P = route_points(xy, step)
% Points every step along the polyline, as zero-size boxes [x y 0 0].
P = zeros(0, 4);
for i = 1:size(xy, 1) - 1
  n = max(1, ceil(hypot(xy(i+1,1) - xy(i,1), xy(i+1,2) - xy(i,2)) / step));
  s = (0:n-1)' / n;
  P = [P; xy(i,1) + s*(xy(i+1,1) - xy(i,1)), xy(i,2) + s*(xy(i+1,2) - xy(i,2)), zeros(n, 2)]; %#ok<AGROW>
end
end

function e = lower_box(t)
% Text extent as [x ymin w h] whatever the y direction of the axes.
e = t.Extent;
if strcmp(t.Parent.YDir, 'reverse'), e(2) = e(2) - e(4); end
end

function placed = place_cluster(ax, names, fx, fy, m, placed, off, pad, xl, up, fontPt)
% Labels alternate above / below the cluster in route order, evenly spread on
% one row per side, with leaders that never cross (as plot_fix_limits).
ROW_OFF = 3; PITCH_PAD = 1.1;
rowY = [max(fy(m)) + ROW_OFF*off, min(fy(m)) - ROW_OFF*off];   % [above, below] on the page
if up < 0, rowY = [min(fy(m)) - ROW_OFF*off, max(fy(m)) + ROW_OFF*off]; end
va = {'bottom', 'top'};
for s = 1:2
  r = m(s:2:end); n = numel(r);
  T = arrayfun(@(i) text(ax, fx(i), rowY(s), names{i}, 'FontSize', fontPt, 'HorizontalAlignment', 'center', ...
    'VerticalAlignment', va{s}, 'BackgroundColor', [1 1 1 0.75], 'Margin', 0.5, 'Clipping', 'on'), r);
  E = reshape([T.Extent], 4, [])'; p = PITCH_PAD * max(E(:,3));
  x = mean(fx(r)) + ((1:n) - (n + 1)/2) * p;
  x = x + max(0, xl(1) + p/2 - x(1)) - max(0, x(end) + p/2 - xl(2));
  for k = 1:n
    T(k).Position(1) = x(k);
    plot(ax, [fx(r(k)) x(k)], [fy(r(k)) rowY(s)], '-', 'Color', [0.3 0.3 0.3], 'LineWidth', 0.5, 'HandleVisibility', 'off');
    placed(end+1,:) = lower_box(T(k)) + [-pad -pad 2*pad 2*pad]; %#ok<AGROW>
  end
  fprintf(2, '%s [devlog] plot_place_labels.cluster side=%d names=%s\n', datestr(now,'HH:MM:SS'), s, strjoin(names(r), ','));
end
end
