% TEST_PROFILE  Regression of the whole vertical profile (main_vertical,
% rewrites its outputs in matlab/out): every altitude / IAS limit of the
% route is met, no leg needs more than the maximum thrust, the take-off
% legs keep take-off flaps and the trip fuel stays within 5 % of the
% SimBrief en-route burn of the same flight.
% Run: matlab -batch "cd matlab; test_profile"  (after main_sid, main_enroute, main_star_app)
main_vertical;
SIMBRIEF_TOL_FRAC = 0.05;   % tolerance, BADA vs SimBrief (scenario parameter)
TR_TOL_PCT = 1e-6;
assert(all([chk.ok]), 'limits not met at: %s', strjoin({chk(~[chk.ok]).name}, ', '));
assert(all([legs.Tr_max_pct] <= 100 + TR_TOL_PCT), 'a leg needs more than the maximum thrust');
cfg = containers.Map({legs.tramo}, {legs.config});
assert(strcmp(cfg('C1'), 'despegue') && strcmp(cfg('C2'), 'despegue'), ...
       'C1-C2: take-off flaps (LEMD AD 2.21)');
burn_sb = str2double(fp.OFP.fuel.enroute_burn.Text);
assert(abs(R.fuel_total - burn_sb) <= SIMBRIEF_TOL_FRAC*burn_sb, ...
       'fuel %.0f kg vs SimBrief %.0f kg', R.fuel_total, burn_sb);
fprintf('test_profile: OK (%d/%d fixes, fuel %.0f kg, SimBrief %.0f kg)\n', ...
        nnz([chk.ok]), numel(chk), R.fuel_total, burn_sb);
