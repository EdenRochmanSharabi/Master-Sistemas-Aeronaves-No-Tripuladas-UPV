function wp = apply_restrictions(wp, elev_ft, grad, lastGradFix, altMaxDefault, iasMaxDefault, ...
                                 gradAfter, altCap)
% Computes minimum/maximum altitude and IAS limits at every fix.
%  - alt_min = max(chart "at or above" limit, minimum-gradient altitude).
%    The gradient (fraction, e.g. 0.055) is applied from the first fix up to
%    lastGradFix; after it gradAfter (e.g. the default 0.033 of the
%    assignment, 0 = minimum held) climbs from the minimum at lastGradFix.
%    The gradient altitude never exceeds altCap, the final altitude of the
%    procedure (assignment fig. 14, ALT5A).
%  - alt_max = altMaxDefault when the chart gives none.
%  - ias_max = chart limit if any, else the IAS limit below FL100
%    (data/ops_limits.csv) when below FL100, else default.
% Input:  wp (with Total_dist in m and alt_chart/ias_chart), elev_ft = start
%         elevation (ft), grad, lastGradFix = name of the last fix with
%         gradient, altMaxDefault (ft), iasMaxDefault (kt), gradAfter
%         (fraction, optional, default 0), altCap (ft, optional, default Inf)
% Output: wp with alt_min, alt_max, ias_min, ias_max, slope
C = constants();
m2ft = C.M2FT;
O = ops_limits();
if nargin < 7
    gradAfter = 0;
end
if nargin < 8
    altCap = Inf;
end
iLast = find(strcmp({wp.name}, lastGradFix), 1);
raw = NaN;
for i = 1:numel(wp)
    if i <= iLast
        gradAlt = elev_ft + grad * wp(i).Total_dist * m2ft;
    else
        gradAlt = rawLast + gradAfter * (wp(i).Total_dist - wp(iLast).Total_dist) * m2ft;
    end
    gradAlt = min(gradAlt, altCap);
    c = wp(i).alt_chart;
    if isnan(c)
        c = 0;
    end
    rawPrev = raw;
    raw = max([gradAlt, c]);   % unrounded: slope of short legs free of 1 ft rounding
    if i == iLast
        rawLast = raw;
    end
    wp(i).alt_min = round(raw);
    wp(i).alt_max = altMaxDefault;
    if ~isnan(wp(i).alt_max_chart)
        wp(i).alt_max = wp(i).alt_max_chart;
    end
    wp(i).ias_min = 0;
    if ~isnan(wp(i).ias_chart)
        wp(i).ias_max = wp(i).ias_chart;
    elseif wp(i).alt_min < O.fl100_ft
        wp(i).ias_max = O.ias_below_fl100_kt;
    else
        wp(i).ias_max = iasMaxDefault;
    end
    if i > 1 && wp(i).dist > 0
        wp(i).slope = (raw - rawPrev) / (wp(i).dist*m2ft) * 100;
    end
end
end
