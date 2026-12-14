function print_leg_table(legs, chk)
% Prints one line per leg of the profile and the result of the altitude / IAS
% check at the fixes.
% Input:  legs = legs of the profile (see fly_leg); chk = fix check (see check_profile)
% Output: none; prints to the console
fprintf('\n%-5s %-4s %-12s %7s %7s %5s %5s %6s %6s %6s %6s %6s %6s %s\n', ...
    'Tramo','Tipo','Subtipo','h_ini','h_fin','IASi','IASf','TASf','VSmed','Tr%','FPA','dist','fuel','nota');
for s = legs
    fprintf('%-5s %-4s %-12s %7.0f %7.0f %5.0f %5.0f %6.0f %6.0f %6.1f %6.2f %6.1f %6.0f %s\n', ...
        s.tramo, s.tipo, s.subtipo, s.h_ini_ft, s.h_fin_ft, s.cas_ini_kt, s.cas_fin_kt, ...
        s.tas_fin_kt, s.vs_med_fpm, s.Tr_med_pct, s.FPA_deg, s.dist_NM, s.fuel_kg, s.nota);
end
bad = chk(~[chk.ok]);
if isempty(bad)
    fprintf('\nRestricciones de altitud/IAS: todas cumplidas en %d fijos.\n', numel(chk));
else
    fprintf('\nRESTRICCIONES NO CUMPLIDAS:\n');
    for i = 1:numel(bad)
        disp(bad(i));
    end
end
end
