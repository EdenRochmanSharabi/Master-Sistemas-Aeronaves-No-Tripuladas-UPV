function T = flyby_profile_check(files, chk)
% Fly-by turns of the tables (VIRAJES-*.xlsx, flown at the TAS of the table
% limits) redone at the TAS of the BADA profile at the fix: radius r·(TAS/TAS0)^2
% and change of the path length, -(r - r0)·(2 tan(Δ/2) - Δ).
% Input:  files = VIRAJES-*.xlsx paths; chk = check_profile output (name, h_ft, cas_kt)
% Output: T = struct array, one element per turn (Spanish field names are set at export)
C = constants();
KTS2MPS = C.KTS2MPS;
FT2M = C.FT2M;
T = struct('fijo', {}, 'tas_tabla_kt', {}, 'h_perfil_ft', {}, 'cas_perfil_kt', {}, ...
           'tas_perfil_kt', {}, 'radio_tabla_NM', {}, 'radio_perfil_NM', {}, ...
           'cambio_distancia_NM', {});
for k = 1:numel(files)
    V = readtable(files{k}, 'VariableNamingRule', 'preserve', 'TextType', 'string');
    for i = 1:height(V)
        c = chk(strcmp({chk.name}, V.Fijo(i)));
        tas = cas2tas(c.cas_kt*KTS2MPS, c.h_ft*FT2M) / KTS2MPS;
        r0 = V.('Radio (NM)')(i);
        r = r0 * (tas / V.('TAS (kt)')(i))^2;
        dlt = abs(V.('Cambio de derrota (°)')(i));
        T(end+1) = struct('fijo', char(V.Fijo(i)), 'tas_tabla_kt', V.('TAS (kt)')(i), ...
            'h_perfil_ft', c.h_ft, 'cas_perfil_kt', c.cas_kt, 'tas_perfil_kt', tas, ...
            'radio_tabla_NM', r0, 'radio_perfil_NM', r, ...
            'cambio_distancia_NM', -(r - r0) * (2*tand(dlt/2) - deg2rad(dlt))); %#ok<AGROW>
    end
end
end
