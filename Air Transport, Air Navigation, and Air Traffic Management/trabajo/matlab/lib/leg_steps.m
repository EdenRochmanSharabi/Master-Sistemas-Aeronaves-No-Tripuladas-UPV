function [x, y, iFix] = leg_steps(d, a)
% Polyline of steps: a(i) from d(i-1) to d(i), the limit of a fix held on
% the leg that ends at it; the first fix is a lone point.
% Input:  d = distances of the fixes; a = limit at each fix
% Output: x, y = NaN-separated polyline; iFix = indices of the fix points (markers)
n = numel(d); x = [d(1), NaN, reshape([d(1:n-1); d(2:n)], 1, [])];
y = [a(1), NaN, reshape([a(2:n); a(2:n)], 1, [])];
iFix = [1, 4:2:numel(x)];
end
