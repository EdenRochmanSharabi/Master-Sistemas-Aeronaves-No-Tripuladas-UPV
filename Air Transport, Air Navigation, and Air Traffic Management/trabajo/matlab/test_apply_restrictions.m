% TEST_APPLY_RESTRICTIONS  Minimum altitude = max(chart, gradient altitude)
% up to the last gradient fix, then held or climbing at the gradient that
% follows it (3.3 % default of the assignment); maximum altitude = chart or the
% default; IAS = chart, else the FL100 limit of data/ops_limits.csv below
% FL100, else the default; slope of each leg from the minima.
% Run: matlab -batch "cd matlab; test_apply_restrictions"
addpath(fullfile(fileparts(mfilename('fullpath')), 'lib'));
C = constants();
O = ops_limits();
ELEV = 2000;
GRAD = 0.05;
ALT_MAX_DEF = 40000;
IAS_MAX_DEF = 350;
TOL = 1e-9;
NM = C.NM2M;
% name, Total_dist (m), dist (m), alt_chart, alt_max_chart, ias_chart
D = {'A', 0,     0,    NaN,   NaN,   NaN; ...
     'B', 10*NM, 10*NM, NaN,  NaN,   210; ...    % gradient wins: 2000 + 0.05*10 NM
     'C', 20*NM, 10*NM, 9000, NaN,   NaN; ...    % chart wins over the gradient
     'D', 60*NM, 40*NM, NaN,  13000, NaN; ...    % last gradient fix: above FL100
     'E', 80*NM, 20*NM, NaN,  NaN,   NaN};       % after it: minimum held
wp = cell2struct(D, {'name', 'Total_dist', 'dist', 'alt_chart', 'alt_max_chart', 'ias_chart'}, 2)';
wp = apply_restrictions(wp, ELEV, GRAD, 'D', ALT_MAX_DEF, IAS_MAX_DEF);
gradAlt = @(m) ELEV + GRAD*m*C.M2FT;
assert(wp(1).alt_min == ELEV, 'first fix at the start elevation');
assert(wp(2).alt_min == round(gradAlt(10*NM)), 'B: gradient altitude, got %d', wp(2).alt_min);
assert(wp(3).alt_min == 9000, 'C: chart minimum above the gradient, got %d', wp(3).alt_min);
assert(wp(4).alt_min == round(gradAlt(60*NM)), 'D: gradient altitude, got %d', wp(4).alt_min);
assert(wp(5).alt_min == wp(4).alt_min && abs(wp(5).slope) < TOL, ...
       'E: minimum held after the last gradient fix');
assert(abs(wp(2).slope - GRAD*100) < 1e-6, 'B: slope %.4f %%, expected %g %%', wp(2).slope, GRAD*100);
assert(wp(4).alt_max == 13000 && wp(2).alt_max == ALT_MAX_DEF, 'chart maximum or the default');
assert(wp(2).ias_max == 210, 'chart IAS wins');
assert(wp(1).ias_max == O.ias_below_fl100_kt && wp(3).ias_max == O.ias_below_fl100_kt, ...
       'FL100 IAS limit below FL100');
assert(wp(4).alt_min >= O.fl100_ft && wp(4).ias_max == IAS_MAX_DEF, 'no IAS limit at or above FL100');
GRAD_AFTER = 0.033;   % default gradient of the assignment (§4) after the last gradient fix
w3 = apply_restrictions(cell2struct(D, {'name', 'Total_dist', 'dist', 'alt_chart', ...
                                        'alt_max_chart', 'ias_chart'}, 2)', ...
                        ELEV, GRAD, 'D', ALT_MAX_DEF, IAS_MAX_DEF, GRAD_AFTER);
assert(w3(5).alt_min == round(gradAlt(60*NM) + GRAD_AFTER*20*NM*C.M2FT), ...
       'E: gradAfter from the minimum at D, got %d', w3(5).alt_min);
assert(abs(w3(5).slope - GRAD_AFTER*100) < 1e-6, 'E: slope %.4f %%, expected %g %%', w3(5).slope, GRAD_AFTER*100);
assert(isequal([w3(1:4).alt_min], [wp(1:4).alt_min]), 'gradAfter must not change the fixes up to D');
ALT_CAP = 12000;   % final altitude of the procedure: between C (9000) and D's gradient altitude
w4 = apply_restrictions(cell2struct(D, {'name', 'Total_dist', 'dist', 'alt_chart', ...
                                        'alt_max_chart', 'ias_chart'}, 2)', ...
                        ELEV, GRAD, 'D', ALT_MAX_DEF, IAS_MAX_DEF, GRAD_AFTER, ALT_CAP);
assert(isequal([w4(1:3).alt_min], [wp(1:3).alt_min]), 'altCap must not change fixes below it');
assert(w4(4).alt_min == ALT_CAP && w4(5).alt_min == ALT_CAP, 'D, E: gradient altitude capped, got %d, %d', ...
       w4(4).alt_min, w4(5).alt_min);
assert(abs(w4(5).slope) < TOL, 'E: level at the cap');
fprintf('test_apply_restrictions: OK (B %d ft, D %d ft, IAS below FL100 %d kt)\n', ...
        wp(2).alt_min, wp(4).alt_min, O.ias_below_fl100_kt);
