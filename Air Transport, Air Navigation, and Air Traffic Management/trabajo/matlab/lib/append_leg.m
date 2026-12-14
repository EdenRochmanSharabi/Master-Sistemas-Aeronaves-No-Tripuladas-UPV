function [x, legs, tr] = append_leg(ac, x, legs, tr, L)
% Flies one leg from state x and appends its row and its trace.
% Input:  ac = BADA aircraft; x = state (t, r, h, V, W); legs, tr = legs and
%         trace flown so far ([] at the start); L = leg (see fly_leg)
% Output: x = state at the end of the leg; legs, tr with the leg appended
[x, S, t] = fly_leg(ac, x, L);
if isempty(legs)
    legs = S;
    tr = t;
else
    legs(end+1) = S;
    for fn = fieldnames(tr)'
        tr.(fn{1}) = [tr.(fn{1}), t.(fn{1})];
    end
end
end
