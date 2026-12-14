function wp_viento = route_time_wind(wp, tas)
% Wind case: flies each leg at constant heading (= desired course) and
% calls computeWT. Every leg starts from the point reached at the end of
% the previous one, not from the planned fix. The wind used on a leg is
% the forecast of the planned fix where the leg starts.
% Input:  wp = planned route (lat/lon/wind/wdir), tas in kt
% Output: wp_viento = copy of wp with wind_leg/wdir_leg (wind used on the
%         leg arriving at the fix), tas, head, gs/GS, track, dist (m, from
%         the real start point), time (s) and lat_real/lon_real/dev_m
C = constants();
NM2m = C.NM2M;
wp_viento = wp;
pos = [wp(1).lat, wp(1).lon];
wp_viento(1).time = 0;
wp_viento(1).tas = tas;
wp_viento(1).gs = tas;
wp_viento(1).GS = tas;
wp_viento(1).lat_real = pos(1);
wp_viento(1).lon_real = pos(2);
wp_viento(1).dev_m = 0;
wp_viento(1).time_gs = 0;
wp_viento(1).wind_leg = NaN;
wp_viento(1).wdir_leg = NaN;
for i = 2:numel(wp)
    [d, az] = orto_distazi(pos(1), pos(2), wp(i).lat, wp(i).lon);
    [GS, trk, latD, lonD] = computeWT(pos(1), pos(2), wp(i).lat, wp(i).lon, ...
                                      wp(i-1).wind, wp(i-1).wdir, tas);
    wp_viento(i).wind_leg = wp(i-1).wind;
    wp_viento(i).wdir_leg = wp(i-1).wdir;
    wp_viento(i).tas = tas;
    wp_viento(i).head = az;
    wp_viento(i).gs = GS;
    wp_viento(i).GS = GS;
    wp_viento(i).track = trk;
    wp_viento(i).dist = d;
    wp_viento(i).time    = wp_viento(i-1).time    + d / NM2m / tas * C.S_PER_H;  % time flown
    wp_viento(i).time_gs = wp_viento(i-1).time_gs + d / NM2m / GS  * C.S_PER_H;  % d / GS
    wp_viento(i).Total_dist = wp_viento(i-1).Total_dist + d;
    pos = [latD, lonD];
    wp_viento(i).lat_real = latD;
    wp_viento(i).lon_real = lonD;
    wp_viento(i).dev_m = orto_distazi(latD, lonD, wp(i).lat, wp(i).lon);
end
end
