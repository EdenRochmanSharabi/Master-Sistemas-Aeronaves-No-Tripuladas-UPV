function wp = chart_slopes(wp, finalPathDeg)
% Slope of each leg between consecutive chart minimum altitudes of an arrival
% or approach; the last leg (final) takes the chart glide path / VPA instead.
% Input:
%        wp = struct array with alt_chart (ft, NaN = no minimum) and
%             Total_dist (m, flown or remaining to the threshold)
%        finalPathDeg = chart descent angle of the final approach (deg)
% Output:
%        wp = with slope (%, negative = descent) on the fix ending each leg;
%             points with no chart minimum keep NaN
C = constants();
iFix = find(~isnan([wp.alt_chart]));
for k = 2:numel(iFix)
    a = wp(iFix(k-1));
    b = wp(iFix(k));
    wp(iFix(k)).slope = (b.alt_chart - a.alt_chart) / (abs(b.Total_dist - a.Total_dist)*C.M2FT) * 100;
end
wp(end).slope = -100*tand(finalPathDeg);
end
