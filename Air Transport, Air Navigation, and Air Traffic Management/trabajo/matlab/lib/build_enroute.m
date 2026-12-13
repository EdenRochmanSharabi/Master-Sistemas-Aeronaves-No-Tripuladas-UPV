function [wp, turns] = build_enroute(xmlfile, firstFix, lastFix, limitsFile, tasKt)
% En-route points firstFix..lastFix of the SimBrief plan, fly-by turns flown at
% tasKt, distances, and the altitude limits of the leg ending at each point
% (limitsFile; an aux point of a turn is on the leg of the next fix).
% Output: wp struct array (read_enroute_wp fields, alt_min/alt_max ft, track, dist, Total_dist)
wp = read_enroute_wp(xmlfile, firstFix, lastFix);
[wp, turns] = add_flyby_turns(wp, repmat(tasKt, 1, numel(wp)), NaN(1, numel(wp)));
owner = {wp.name}; aux = is_aux_point(owner);
for i = numel(wp)-1:-1:1
    if aux(i), owner{i} = owner{i+1}; end
end
L = readtable(limitsFile, 'TextType', 'string');
[found, k] = ismember(string(owner), L.fijo);
assert(all(found), 'build_enroute: %s lacks fixes: %s', limitsFile, strjoin(owner(~found), ' '));
fprintf(2, '%s [devlog] build_enroute.limits rows=%d points=%d aux=%d with_min=%d\n', ...
        char(datetime('now','Format','HH:mm:ss')), height(L), numel(wp), nnz(aux), sum(~isnan(L.alt_min_ft(k))));
for i = 1:numel(wp)
    wp(i).alt_min = L.alt_min_ft(k(i));
    wp(i).alt_max = L.alt_max_ft(k(i));
    wp(i).time = 0; wp(i).GS = 0; wp(i).Total_dist = 0;
end
wp = route_distances(wp);
end
