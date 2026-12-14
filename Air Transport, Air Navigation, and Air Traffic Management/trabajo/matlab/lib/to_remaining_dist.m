function wp = to_remaining_dist(wp)
% Converts Total_dist from "distance flown" to "distance remaining to the
% last fix" (threshold). Needed for arrival/approach tables.
% Input:
%        wp = struct array with Total_dist (m, distance flown from the first fix)
% Output:
%        wp = same struct array with Total_dist (m) = distance remaining to the
%             last fix (0 at the last fix)
tot = wp(end).Total_dist;
for i = 1:numel(wp)
    wp(i).Total_dist = tot - wp(i).Total_dist;
end
end
