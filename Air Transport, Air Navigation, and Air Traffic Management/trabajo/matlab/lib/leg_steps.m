function [x, y, iFix] = leg_steps(d, a, fromFix)
% Polyline of steps: a(i) from d(i-1) to d(i), the limit of a fix held on
% the leg that ends at it; the first fix is a lone point. With fromFix = true
% a(i) is held on the leg that starts at it (from d(i) to d(i+1)) and the
% last fix is the lone point.
% Input:  d = distances of the fixes; a = limit at each fix; fromFix (default false)
% Output: x, y = NaN-separated polyline; iFix = indices of the fix points (markers)
n = numel(d);
if nargin > 2 && fromFix
    x = [reshape([d(1:n-1); d(2:n)], 1, []), NaN, d(n)];
    y = [reshape([a(1:n-1); a(1:n-1)], 1, []), NaN, a(n)];
    iFix = [1:2:2*n-3, 2*n];
    return;
end
x = [d(1), NaN, reshape([d(1:n-1); d(2:n)], 1, [])];
y = [a(1), NaN, reshape([a(2:n); a(2:n)], 1, [])];
iFix = [1, 4:2:numel(x)];
end
