function wp = insert_on_route(wp, d_m, name, desc)
% Inserts a point on the route, d_m metres from its start, with no altitude
% limit and the IAS limit of the fix that ends its leg.
% Input:
%        wp = struct array with lat, lon (deg) and Total_dist (m, route_distances)
%        d_m = distance along the route of the new point (m)
%        name, desc = name and description of the new point
% Output:
%        wp = route with the point on its leg (same path) and distances recomputed
i = find([wp.Total_dist] > d_m, 1);
assert(~isempty(i) && i > 1, 'insert_on_route: %.0f m is not inside the route', d_m);
[~, az] = orto_distazi(wp(i-1).lat, wp(i-1).lon, wp(i).lat, wp(i).lon);
p = wp(i);
[p.lat, p.lon] = orto_reckon(wp(i-1).lat, wp(i-1).lon, d_m - wp(i-1).Total_dist, az);
p.name = name;
p.desc = desc;
p.alt_chart = NaN;
p.alt_max_chart = NaN;
wp = route_distances([wp(1:i-1), p, wp(i:end)]);
end
