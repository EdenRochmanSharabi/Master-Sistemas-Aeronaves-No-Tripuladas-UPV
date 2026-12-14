% TEST_PROFILE  Regression of the whole vertical profile (main_vertical,
% rewrites its outputs in matlab/out): every altitude / IAS limit of the
% route is met, no leg needs more than the maximum thrust, the take-off
% legs keep take-off flaps and the trip fuel stays within 5 % of the
% SimBrief en-route burn of the same flight. The RNP Y 21 branch meets the
% limits of its chart. Speed brakes only below the clean idle at the leg
% altitude: D4.3 alone.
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
% RNP Y 21 branch: its chart limits, thrust, and the same profile up to TADOV
assert(all([chkY.ok]), 'RNP Y limits not met at: %s', strjoin({chkY(~[chkY.ok]).name}, ', '));
assert(all([legsY.Tr_max_pct] <= 100 + TR_TOL_PCT), 'an RNP Y leg needs more than the maximum thrust');
fuelToTadov = @(L) sum([L([L.dist_fin_NM] <= d_tadov + BRANCH_TOL_NM).fuel_kg]);
assert(fuelToTadov(legsY) == fuelToTadov(legs), 'RNP Y profile differs from the ILS one before TADOV');
fprintf('test_profile: RNP Y 21 OK (%d/%d fixes)\n', nnz([chkY.ok]), numel(chkY));
% Speed brakes, every leg: PTH and Tr below the clean idle at its altitude
% (CTdes,high above Hp,des, CTdes,low below). Only D4.3 (PIKOG-ZUKKO) needs them.
e = ac.enginethrust;
for L = {legs, legsY}
    s = L{1};
    hLo = min([s.h_ini_ft], [s.h_fin_ft]);
    hHi = max([s.h_ini_ft], [s.h_fin_ft]);
    above = hLo > e.h_des;
    below = hHi <= e.h_des;
    assert(all(above | below | [s.Tr_min_pct] >= 100*e.Ctcdeshigh), 'leg across Hp,des near idle');
    cleanPct = 100*(e.Ctcdeslow + above*(e.Ctcdeshigh - e.Ctcdeslow));
    brakes = contains({s.nota}, 'aerofrenos');
    assert(isequal(brakes, strcmp({s.tipo}, 'PTH') & [s.Tr_min_pct] < cleanPct), 'speed-brake note off the rule');
    assert(isequal({s(brakes).tramo}, {'D4.3'}), 'speed brakes in: %s', strjoin({s(brakes).tramo}, ', '));
end
fprintf('test_profile: speed brakes only in D4.3 (CTdes,high %.2f %%, CTdes,low %.2f %%)\n', ...
        100*e.Ctcdeshigh, 100*e.Ctcdeslow);
