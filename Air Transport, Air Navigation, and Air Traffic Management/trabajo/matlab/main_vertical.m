% MAIN_VERTICAL  Vertical profile LEMD 36R -> LLBG 21 with BADA 3.14 (B738).
% Section 6 of the assignment: SPD/PTH legs of climb, cruise and descent,
% TOC/TOD, cruise speed (MRC) and altitude (BADA hmax), crossover altitude,
% and fuel for two cruise speeds and two cruise altitudes.
% Needs the tables written by main_sid, main_enroute and main_star_app.
clear;
clc;
here = fileparts(mfilename('fullpath'));
root = fullfile(here, '..');
lib  = fullfile(root, 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','bada'), fullfile(lib,'kgbx-lib','geo'), ...
        fullfile(lib,'kgbx-lib','kml'), fullfile(lib,'matlab_utilities'), fullfile(here,'lib','xml2struct_r2026'));
out = fullfile(here, 'out');
C0 = constants();
O = ops_limits();

% --- Aircraft: B737-800, BADA 3.14 ------------------------------------------
OPF = fullfile(lib,'BADA_3.14','bada_314_96b6f733f5b65f32a5e7','B738__.OPF');
ac = LoadAircraftBADA(OPF);
ac.aero.landing.Cd0_gear = bada_gear_cd0(OPF);

% --- Route fixes and limits from the horizontal study ----------------------
% (shared fixes NANDO, ZUKKO, TADOV are kept once, with the limits of the
%  procedure table; ZUKKO also keeps the minimum of its en-route leg, L609)
sid = load_phase_table(fullfile(out,'SID-NANDO3R.xlsx'), 0);
enr = load_phase_table(fullfile(out,'enroute-sinviento.xlsx'), sid(end).d);
arr = load_phase_table(fullfile(out,'LLEGADA-AMMOS1B.xlsx'), enr(end).d);
apr = load_phase_table(fullfile(out,'APR-ILS21.xlsx'), arr(end).d);
fix = [sid, enr(2:end-1), arr, apr(2:end)];
d_total = fix(end).d;
iZ = strcmp({fix.name}, enr(end).name);
fix(iZ).alt_min = max(fix(iZ).alt_min, enr(end).alt_min);
dof = @(n) fix(strcmp({fix.name}, n)).d;        % route distance of a fix (NM)

% --- Parameters of the profile ----------------------------------------------
fp = xml2struct(fullfile(root,'simbrief','LEMDLLBG_XML_1793965869.xml'));
P.m_tow = str2double(fp.OFP.weights.est_tow.Text);      % kg, SimBrief estimated TOW
P.elev  = O.lemd_elev_ft;                               % ft, AAL reference of AD 2.21
P.h_start = O.der36r_elev_ft + O.der_screen_height_ft;   % ft, crossing the DER at screen height
P.v2    = round(C0.CVMIN_TO*ac.aero.takeoff.Vstall*sqrt(P.m_tow/ac.mass.m_ref)); % kt, BADA, mass-corrected
P.h_thrred = O.h_thrred_aal_ft;
P.h_acc = O.h_acc_aal_ft;   % ft AAL, LEMD AD 2.21 noise abatement
P.tr_to = 1.0;              % take-off Tr
P.tr_clb = NaN;             % climb Tr is computed (BADA 3.8 Cpow,red, Cred = 0.15)
apd = readtable(fullfile(here,'data','apd_b738.csv'), 'TextType','string');   % EUROCONTROL APD (6)
apdv = @(fase, col) apd.(col)(apd.fase == fase);
P.cas_clb = apdv("climb_fl240", 'ias_kt');
P.M_clb = apdv("mach_climb", 'mach');
P.cas_des = apdv("descent", 'ias_kt');
P.M_des = apdv("initial_descent", 'mach');
assert(apdv("climb_fl150", 'ias_kt') == P.cas_clb, 'main_vertical: one climb IAS assumed');
P.h_cruise = maxCruiseAlt(d_total, ac.envelope.hmax);   % ft, BADA cruise ceiling hmax (6.3.2)
P.hcross_clb = CrossOverAltitude(P.cas_clb, P.M_clb, P.h_cruise);   % ft (6.3.3)
P.hcross_des = CrossOverAltitude(P.cas_des, P.M_des, P.h_cruise);
hcross_mo    = CrossOverAltitude(ac.envelope.Vmo, ac.envelope.Mmo, P.h_cruise);
P.sid = sid;
P.dt = 1;
% Descent schedule: lower envelope of the STAR / ILS limits (main_star_app),
% IAS limit below FL100, approach speeds for category D (data/ops_limits.csv)
% Vat (threshold) and Vapp = Vat + 5 are set in the landing-mass loop below
FINAL_APP_CAT_D = [O.final_app_cat_d_min_kt O.final_app_cat_d_max_kt];
IAS_BELOW_FL100 = O.ias_below_fl100_kt;
lim = @(n, col) fix(strcmp({fix.name}, n)).(col);       % ft / kt, limit of a fix of the phase tables
h_pikog = lim('PIKOG', 'alt_min');                      % NICFRA lower limit (enroute_limits.csv)
h_zukko = lim('ZUKKO', 'alt_max');
h_konfo = lim('KONFO', 'alt_max');
h_konfo_min = lim('KONFO', 'alt_min');
h_ammos = lim('AMMOS', 'alt_max');
h_vetek = lim('VETEK', 'alt_max');
h_bagag = lim('BAGAG', 'alt_max');
h_tadov = lim('TADOV', 'alt_min');
h_tadov_max = lim('TADOV', 'alt_max');
h_betyo = lim('BETYO', 'alt_min');
h_hadas = lim('HADAS', 'alt_min');
h_galga = lim('GALGA', 'alt_min');
h_fap = lim('BG074', 'alt_min');
h_thr = lim('THR21', 'alt_min');
ias_bagag = lim('BAGAG', 'ias_max');
ias_betyo = lim('BETYO', 'ias_max');
ias_hadas = lim('HADAS', 'ias_max');
V1 = IAS_BELOW_FL100;
D = {'PIKOG', h_pikog, P.cas_des, 'descent',  'D4', ...
        sprintf('fin del descenso en ralentí (PIKOG mín. %g ft, NICFRA)', h_pikog); ...
     'ZUKKO', h_zukko, P.cas_des, 'descent',  'D4.3', ...
        sprintf('PTH PIKOG → ZUKKO por la L609 a IAS constante %g kt (ZUKKO máx. %g ft)', ...
                P.cas_des, h_zukko); ...
     'KONFO', h_konfo, V1,        'descent',  'D3', ...
        sprintf('PTH decelerando %g → %g kt hasta KONFO (%g ft, ventana %g-%g ft)', ...
                P.cas_des, V1, h_konfo, h_konfo_min, h_konfo); ...
     'AMMOS', h_ammos, V1,        'descent',  'D2.1', ...
        sprintf('PTH KONFO → AMMOS (máx. %g ft)', h_ammos); ...
     'VETEK', h_vetek, V1,        'descent',  'D2.2', ...
        sprintf('PTH AMMOS → VETEK (%g ft, máximo de la ventana)', h_vetek); ...
     'BAGAG', h_bagag, ias_bagag, 'descent',  'D2.3', ...
        sprintf('tramo plano a %g ft VETEK-BAGAG decelerando %g → %g kt (BAGAG máx. %g kt)', ...
                h_bagag, V1, ias_bagag, ias_bagag); ...
     'TADOV', h_tadov, ias_bagag, 'descent',  'D2.4', ...
        sprintf(['PTH BAGAG-PITAT-DIVLA-TADOV a %g kt hasta TADOV (IAF, %g ft, mínimo de la ' ...
                 'ventana %g-%g ft)'], ias_bagag, h_tadov, h_tadov, h_tadov_max); ...
     'BETYO', h_betyo, ias_betyo, 'descent',  'D2.5', ...
        sprintf('PTH TADOV → BETYO (mín. %g ft, máx. %g kt)', h_betyo, ias_betyo); ...
     'HADAS', h_hadas, ias_hadas, 'approach_gear', 'D2.6', ...
        sprintf('PTH hasta HADAS (%g ft) con flap 15 y tren abajo, decelerando a %g kt (máx. de la carta)', ...
                h_hadas, ias_hadas); ...
     'GALGA', h_galga, ias_hadas, 'approach_gear', 'D2.7', ...
        sprintf('tramo plano a %g ft HADAS-GALGA (IF) con flap 15 y tren abajo', h_galga); ...
     'BG074', h_fap,   NaN,       'approach_gear', 'D2.8', ...
        sprintf(['segmento intermedio a %g ft hasta el FAP con flap 15 y tren abajo, ' ...
                 'deceleración a Vapp = Vat + 5 kt'], h_fap); ...
     'THR21', h_thr,   NaN,       'landing',  'D1', ...
        sprintf('senda ILS 3° hasta el umbral (%g ft), deceleración Vapp → Vat, flap 30', h_thr)};
des0 = [D(:,1), cellfun(dof, D(:,1), 'UniformOutput', false), D(:,2:end)];

% --- MRC at the mean cruise mass, Vat at the landing mass: two passes ---------
FIRST_PASS_BURN_KG = 2500;   % guess of the fuel burnt up to mid-cruise, refined by the passes
m_cru0 = P.m_tow - FIRST_PASS_BURN_KG;
m_ldg0 = str2double(fp.OFP.weights.est_ldw.Text);      % kg, SimBrief estimate for the first pass
[legs, tr, R, P, C, v_at, v_app, m_cru] = profile_two_passes(ac, P, des0, 'HADAS', 'BG074', m_cru0, m_ldg0);
chk = check_profile(tr, fix);

% --- RNP Y 21 branch: the same profile to TADOV, then the RNP Y table ---------
rnp = load_phase_table(fullfile(out,'APR-RNPY21.xlsx'), arr(end).d);
limY = @(n, col) rnp(strcmp({rnp.name}, n)).(col);     % ft / kt / NM / %, RNP Y table
h_vatat = limY('VATAT', 'alt_min');
h_namim = limY('NAMIM', 'alt_min');
h_bg217 = limY('BG217', 'alt_min');
h_faf_y = limY('BG216', 'alt_min');
ias_namim = limY('NAMIM', 'ias_max');
VPA_DEG = round(atand(-limY('THR21', 'slope_pct')/100), 1);   % the chart prints the VPA to 0.1 deg
h_thr_y = h_faf_y - (limY('THR21', 'd') - limY('BG216', 'd'))*C0.NM2M*C0.M2FT*tand(VPA_DEG);
assert(h_thr_y >= limY('THR21', 'alt_min'), 'main_vertical: VPA from the FAF below the THR21 minimum');
DY = {'VATAT', h_vatat, ias_bagag, 'descent', 'Y2.5', ...
        sprintf('PTH TADOV → VATAT (mín. %g ft) manteniendo %g kt (la carta no fija IAS en VATAT)', ...
                h_vatat, ias_bagag); ...
      'NAMIM', h_namim, ias_namim, 'approach_gear', 'Y2.6', ...
        sprintf('PTH hasta NAMIM (IF, %g ft) con flap 15 y tren abajo, decelerando a %g kt (máx. de la carta)', ...
                h_namim, ias_namim); ...
      'BG217', h_bg217, ias_namim, 'approach_gear', 'Y2.7', ...
        sprintf('PTH NAMIM → BG217 (mín. %g ft) con flap 15 y tren abajo', h_bg217); ...
      'BG216', h_faf_y, NaN,       'approach_gear', 'Y2.8', ...
        sprintf(['arco RF a %g ft BG217 → BG216 (FAF) con flap 15 y tren abajo, ' ...
                 'deceleración a Vapp = Vat + 5 kt'], h_faf_y); ...
      'THR21', h_thr_y, NaN,       'landing',  'Y1', ...
        sprintf(['final LNAV (2D): senda publicada VPA %.1f° desde el FAF a %g ft (CDFA, perfil de ' ...
                 'planificación), cruce del umbral a %.0f ft (mín. %g), deceleración Vapp → Vat, flap 30'], ...
                VPA_DEG, h_faf_y, h_thr_y, limY('THR21', 'alt_min'))};
desY0 = [des0(1:find(strcmp(des0(:,1), 'TADOV')),:); ...
         DY(:,1), cellfun(@(n) limY(n, 'd'), DY(:,1), 'UniformOutput', false), DY(:,2:end)];
[legsY, trY, RY] = profile_two_passes(ac, P, desY0, 'NAMIM', 'BG216', m_cru0, m_ldg0);
chkY = check_profile(trY, rnp);

% --- Outputs ------------------------------------------------------------------
isD = startsWith({legs.tramo}, 'D') & [legs.dist_ini_NM] >= enr(end).d;   % descent legs of the arrival panel
V = struct('phase_titles', {{'Salida (SID NANDO3R)', 'En-ruta (NANDO–ZUKKO)', 'Llegada AMMOS1B + ILS 21'}}, ...
    'zooms', {{'A', 'NANDO', 'LASPO', 2, 9; 'B', 'PLH', 'SIT', 2, 10; ...   % letter, first/last fix, phase, tile
               'C', 'PIKOG', 'ZUKKO', 2, 11; 'D', 'DER36R', 'MD047', 1, 12}}, ...
    'zoom_events', {{[], [], R.r_tod, []}}, ...   % TOD before PIKOG: zoom C
    'xlabel', 'Distancia desde el DER 36R (NM)', ...
    'title', 'Perfil vertical LEMD 36R – LLBG 21 (B738, BADA 3.14)', ...
    'ias_titles', {{'IAS en la salida (SID)', 'IAS en la llegada y la ILS'}}, ...
    'marks', [legs(isD).dist_ini_NM; legs(isD).h_ini_ft]);
plot_vertical_profile(tr, fix, R, [sid(end).d, enr(end).d], V, ...
    fullfile(out,'VERTICAL-perfil-fases.png'), fullfile(out,'VERTICAL-perfil-completo.png'));
MRC_FIG_IN = [4.8 3.0];
MRC_FONT_PT = 8;   % printed at 0.72 of the A4 text width
f = figure('Visible','off', 'Theme','light', 'Units','inches', 'Position', [0 0 MRC_FIG_IN], ...
           'DefaultAxesFontSize', MRC_FONT_PT);
PER_T = 1000;   % mileage per 1000 kg
plot(C.M, C.mileage*PER_T, 'b-', 'LineWidth', 1.5);
hold on;
grid on;
plot(C.M_mrc, C.mileage(C.M == C.M_mrc)*PER_T, 'rx', C.M_lrc, C.mileage(C.M == C.M_lrc)*PER_T, 'bx', ...
     'MarkerSize', 10, 'LineWidth', 2);
xlabel('Mach');
ylabel('Alcance específico (NM / 1000 kg)');
legend('BADA B738', 'MRC', 'LRC', 'Location', 'southeast');
THIN_SPACE = char(8201);
thousands = @(x) regexprep(sprintf('%.0f', x), '\d(?=(\d{3})+$)', ['$0' THIN_SPACE]);
title(sprintf('Crucero a %s ft, masa %s kg', thousands(P.h_cruise), thousands(m_cru)));
plot_comma_ticks(f);
exportgraphics(f, fullfile(out,'VERTICAL-MRC.png'), 'Resolution', 300, 'BackgroundColor', 'white');
close(f);

fprintf('B738  TOW %.0f kg (SimBrief)  V2 %d kt  hmax %.0f ft  Vmo/Mmo %g/%g\n', ...
    P.m_tow, P.v2, ac.envelope.hmax, ac.envelope.Vmo, ac.envelope.Mmo);
fprintf('Crossover: ascenso %.0f/M%.2f -> %.0f ft | descenso %.0f/M%.2f -> %.0f ft | Vmo/Mmo -> %.0f ft\n', ...
    P.cas_clb, P.M_clb, P.hcross_clb, P.cas_des, P.M_des, P.hcross_des, hcross_mo);
fprintf('MRC a %.0f ft y %.0f kg: M%.3f (%.0f kt IAS, %.0f kt TAS) | LRC: M%.3f (%.0f kt IAS)\n', ...
    P.h_cruise, m_cru, C.M_mrc, C.cas_mrc, C.tas_mrc, C.M_lrc, C.cas_lrc);
fprintf('TOC a %.1f NM | TOD a %.1f NM (%.1f NM antes de ZUKKO, %.1f NM del umbral) | ruta %.1f NM\n', ...
    R.r_toc, R.r_tod, dof('ZUKKO') - R.r_tod, d_total - R.r_tod, d_total);
fprintf(['Combustible: ascenso %.0f + crucero %.0f + descenso %.0f = %.0f kg | ' ...
         'tiempo %.2f h | masa aterrizaje %.0f kg\n'], ...
    R.fuel_climb, R.fuel_cruise, R.fuel_descent, R.fuel_total, R.t_total/C0.S_PER_H, R.m_ldg);
in_final_D = v_app >= FINAL_APP_CAT_D(1) && v_app <= FINAL_APP_CAT_D(2);
fprintf('Vstall(LD) %.1f kt  m_ref %.0f kg  Vat %d kt (masa real)  Vapp %d kt (final cat. D %d-%d: %d)\n', ...
    ac.aero.landing.Vstall, ac.mass.m_ref, v_at, v_app, FINAL_APP_CAT_D, in_final_D);
fprintf('\n%-5s %-4s %-12s %7s %7s %5s %5s %6s %6s %6s %6s %6s %6s %s\n', ...
    'Tramo','Tipo','Subtipo','h_ini','h_fin','IASi','IASf','TASf','VSmed','Tr%','FPA','dist','fuel','nota');
for i = 1:numel(legs)
    s = legs(i);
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

% --- Fuel study: 2 cruise speeds x 2 cruise altitudes --------------------------
H_CRUISE_LOW_FT = 31000;   % second cruise altitude of the fuel study
cases = {P.h_cruise, 'MRC'; P.h_cruise, 'LRC'; H_CRUISE_LOW_FT, 'MRC'; H_CRUISE_LOW_FT, 'LRC'};
T = struct([]);
for i = 1:size(cases,1)
    Q = P;
    Q.h_cruise = cases{i,1};
    Q.hcross_clb = CrossOverAltitude(Q.cas_clb, Q.M_clb, Q.h_cruise);
    Q.hcross_des = CrossOverAltitude(Q.cas_des, Q.M_des, Q.h_cruise);
    Ci = cruise_speeds(ac, Q.h_cruise, m_cru);
    if strcmp(cases{i,2}, 'MRC')
        Q.M_cruise = Ci.M_mrc;
    else
        Q.M_cruise = Ci.M_lrc;
    end
    [~, ~, Ri] = build_profile(ac, Q);
    T(i).h_crucero_ft = Q.h_cruise;
    T(i).velocidad = cases{i,2};
    T(i).Mach = Q.M_cruise;
    T(i).TOC_NM = Ri.r_toc;
    T(i).TOD_NM = Ri.r_tod;
    T(i).crucero_NM = Ri.r_tod - Ri.r_toc;
    T(i).fuel_ascenso_kg = Ri.fuel_climb;
    T(i).fuel_crucero_kg = Ri.fuel_cruise;
    T(i).fuel_descenso_kg = Ri.fuel_descent;
    T(i).fuel_total_kg = Ri.fuel_total;
    T(i).tiempo_h = Ri.t_total/C0.S_PER_H;
end
turnsProf = flyby_profile_check(fullfile(out, {'VIRAJES-SID.xlsx', 'VIRAJES-LLEGADA.xlsx'}), chk);
export_vertical_tables(out, legs, chk, T, turnsProf);
fprintf('\nConsumo por velocidad y altitud de crucero:\n');
disp(struct2table(T));

% --- RNP Y 21 branch: outputs and comparison with the ILS from TADOV ----------
BRANCH_TOL_NM = 0.01;   % a leg may start up to 1 m short of its fix (fly_leg)
d_tadov = dof('TADOV');
legsIlsT = legs([legs.dist_ini_NM] >= d_tadov - BRANCH_TOL_NM);
legsYT = legsY([legsY.dist_ini_NM] >= d_tadov - BRANCH_TOL_NM);
export_vertical_tables(out, legsYT, chkY, [], [], 'VERTICAL-RNPY21');
plot_branch_profile(trY, rnp, [legsYT.dist_ini_NM; legsYT.h_ini_ft], d_tadov, ...
    'RNP Y 21 desde TADOV: perfil BADA y límites de la carta', fullfile(out, 'VERTICAL-RNPY21-perfil.png'));
fprintf('\nRNP Y 21 desde TADOV:\n%-5s %-20s %7s %7s %5s %5s %6s %6s %6s %s\n', ...
    'Tramo', 'Config.', 'h_ini', 'h_fin', 'IASi', 'IASf', 'Tr%', 'Trmin%', 'dist', 'nota');
for s = legsYT
    fprintf('%-5s %-20s %7.0f %7.0f %5.0f %5.0f %6.1f %6.1f %6.2f %s\n', s.tramo, s.config, ...
        s.h_ini_ft, s.h_fin_ft, s.cas_ini_kt, s.cas_fin_kt, s.Tr_med_pct, s.Tr_min_pct, s.dist_NM, s.nota);
end
fprintf('\n%-6s %7s %13s %6s %6s %s\n', 'Fijo', 'h', '[mín-máx]', 'IAS', 'máx.', 'cumple');
for c = chkY
    fprintf('%-6s %7.0f [%5g-%5g] %6.1f %6g %d\n', c.name, c.h_ft, c.alt_min, c.alt_max, c.cas_kt, c.ias_max, c.ok);
end
fprintf('RNP Y 21: restricciones cumplidas en %d/%d fijos\n', nnz([chkY.ok]), numel(chkY));
fprintf(['TADOV → THR21: ILS 21 %.1f NM, %.1f min, %.0f kg | RNP Y 21 %.1f NM, %.1f min, %.0f kg ' ...
         '(viaje total %.0f / %.0f kg)\n'], ...
    d_total - d_tadov, sum([legsIlsT.t_min]), sum([legsIlsT.fuel_kg]), ...
    rnp(end).d - d_tadov, sum([legsYT.t_min]), sum([legsYT.fuel_kg]), R.fuel_total, RY.fuel_total);
