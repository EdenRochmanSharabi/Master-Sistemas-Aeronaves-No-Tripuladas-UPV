function print_rnp_branch(legsIls, legsRnp, chkRnp, d_branch, fuel_trip)
% Prints the RNP Y 21 legs from TADOV, the check at its fixes and the
% comparison with the ILS 21 from TADOV.
% Input:  legsIls, legsRnp = legs from TADOV of the ILS and RNP Y profiles (see
%         fly_leg); chkRnp = RNP Y fix check (see check_profile); d_branch =
%         [ILS RNP] distance TADOV -> THR21 (NM); fuel_trip = [ILS RNP] trip fuel (kg)
% Output: none; prints to the console
fprintf('\nRNP Y 21 desde TADOV:\n%-5s %-20s %7s %7s %5s %5s %6s %6s %6s %s\n', ...
    'Tramo', 'Config.', 'h_ini', 'h_fin', 'IASi', 'IASf', 'Tr%', 'Trmin%', 'dist', 'nota');
for s = legsRnp
    fprintf('%-5s %-20s %7.0f %7.0f %5.0f %5.0f %6.1f %6.1f %6.2f %s\n', s.tramo, s.config, ...
        s.h_ini_ft, s.h_fin_ft, s.cas_ini_kt, s.cas_fin_kt, s.Tr_med_pct, s.Tr_min_pct, s.dist_NM, s.nota);
end
fprintf('\n%-6s %7s %13s %6s %6s %s\n', 'Fijo', 'h', '[mín-máx]', 'IAS', 'máx.', 'cumple');
for c = chkRnp
    fprintf('%-6s %7.0f [%5g-%5g] %6.1f %6g %d\n', c.name, c.h_ft, c.alt_min, c.alt_max, c.cas_kt, c.ias_max, c.ok);
end
fprintf('RNP Y 21: restricciones cumplidas en %d/%d fijos\n', nnz([chkRnp.ok]), numel(chkRnp));
fprintf(['TADOV → THR21: ILS 21 %.1f NM, %.1f min, %.0f kg | RNP Y 21 %.1f NM, %.1f min, %.0f kg ' ...
         '(viaje total %.0f / %.0f kg)\n'], ...
    d_branch(1), sum([legsIls.t_min]), sum([legsIls.fuel_kg]), ...
    d_branch(2), sum([legsRnp.t_min]), sum([legsRnp.fuel_kg]), fuel_trip(1), fuel_trip(2));
end
