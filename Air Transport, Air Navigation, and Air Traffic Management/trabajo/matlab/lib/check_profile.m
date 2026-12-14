function C = check_profile(tr, F)
% Compares the computed vertical profile with the altitude and IAS limits of
% every fix of the route (SID, en-route, STAR, approach).
% Input:  tr = trace from build_profile (SI); F = fix struct array from
%         load_phase_table (d NM, alt_min, alt_max ft, ias_max kt)
% Output: C = struct array: name, d, h_ft, cas_kt, alt_min, alt_max, ias_max, ok
K = constants();
M2FT = K.M2FT;
M2NM = K.M2NM;
MPS2KTS = K.MPS2KTS;
STOP_TOL_NM = K.M2NM;   % fly_leg may stop up to 1 m short of its stop distance
ALT_TOL_FT = 5;
IAS_TOL_KT = 1;
[r, i] = unique(tr.r*M2NM);
for k = 1:numel(F)
    C(k).name = F(k).name; %#ok<AGROW>
    C(k).d_NM = F(k).d; %#ok<AGROW>
    d = F(k).d;
    if d > r(end) && d - r(end) <= STOP_TOL_NM
        d = r(end);
    end
    C(k).h_ft = interp1(r, tr.h(i)*M2FT, d); %#ok<AGROW>
    C(k).cas_kt = interp1(r, tr.cas(i)*MPS2KTS, d); %#ok<AGROW>
    C(k).alt_min = F(k).alt_min; %#ok<AGROW>
    C(k).alt_max = F(k).alt_max; %#ok<AGROW>
    C(k).ias_max = F(k).ias_max; %#ok<AGROW>
    C(k).ok = (isnan(F(k).alt_min) || C(k).h_ft >= F(k).alt_min - ALT_TOL_FT) && ...
              (isnan(F(k).alt_max) || C(k).h_ft <= F(k).alt_max + ALT_TOL_FT) && ...
              (isnan(F(k).ias_max) || C(k).cas_kt <= F(k).ias_max + IAS_TOL_KT); %#ok<AGROW>
end
end
