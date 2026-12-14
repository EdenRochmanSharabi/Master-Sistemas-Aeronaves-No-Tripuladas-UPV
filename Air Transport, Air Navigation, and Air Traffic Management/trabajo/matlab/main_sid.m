% MAIN_SID  Departure LEMD RWY 36R, RNAV SID NANDO3R (AIP Espana SID 7, 30-OCT-25).
clear;
clc;
here = fileparts(mfilename('fullpath'));
lib  = fullfile(here, '..', 'Bada-matlab-Fatzip');
addpath(fullfile(here,'lib'), fullfile(lib,'kgbx-lib','geo'), fullfile(lib,'kgbx-lib','kml'), ...
        fullfile(lib,'kgbx-lib','bada'));
out = fullfile(here,'out');

% --- Procedure data, read from the official chart ---------------------------
% name, lat, lon, "at or above" altitude (ft), max IAS (kt), description
CA_ALT_FT = 2500;
CA_HDG_DEG = 360;   % CA leg of the chart; its end point is computed below
P = { ...
 'DER36R', '403157.44N', '0033333.77W', NaN,   NaN, 'Extremo de pista 36R (AD 2 LEMD)'; ...
 'CA2500', NaN,          NaN,           CA_ALT_FT, NaN, ...
    sprintf('CA %03d° hasta %d ft (posición calculada)', CA_HDG_DEG, CA_ALT_FT); ...
 'MD047',  '403537.1N',  '0033217.6W',  3000,  210, 'CF 015.3'; ...
 'MD048',  '404513.2N',  '0032133.3W',  7000,  220, 'TF 040.4'; ...
 'MD049',  '404212.4N',  '0031619.9W',  8000,  NaN, 'TF 127.1'; ...
 'MD824',  '402410.7N',  '0030649.4W',  13000, 240, 'TF 158.0 (pend. mín. 5.5% de la carta hasta aquí; mínima limitada a 13000 ft desde el punto auxiliar anterior)'; ...
 'MD922',  '400758.5N',  '0024825.3W',  13000, NaN, 'TF 138.9'; ...
 'NANDO',  '395919.9N',  '0021028.4W',  13000, NaN, 'TF 106.3, sobrevuelo'};
GRAD = 0.055;   % min climb gradient 5.5% up to MD824 (chart)
C = constants();
O = ops_limits();
FT2M = C.FT2M;
ELEV = O.der36r_elev_ft + O.pdg_origin_above_der_ft;   % origin of the minimum gradient (PANS-OPS)
wp = build_procedure(P);

% --- CA leg: climb on heading CA_HDG_DEG until CA_ALT_FT at the minimum gradient
iDER = strcmp({wp.name}, 'DER36R');
iCA = strcmp({wp.name}, 'CA2500');
dCA = (CA_ALT_FT - ELEV) / GRAD * FT2M;            % metres from DER
[wp(iCA).lat, wp(iCA).lon] = orto_reckon(wp(iDER).lat, wp(iDER).lon, dCA, CA_HDG_DEG);

% --- Fly-by turns, at the IAS/altitude limits of the vertex table ----------
NL = chart_no_limit();
ALT_MAX_DEFAULT = NL.alt_max_ft;
IAS_MAX_DEFAULT = NL.ias_max_kt;
apd = readtable(fullfile(here,'data','apd_b738.csv'), 'TextType','string');
IAS_CLIMB = apd.ias_kt(apd.fase == "climb_fl150");   % kt, where the chart sets none above FL100
ALT_FINAL = O.sid_final_alt_ft;   % caps the gradient altitudes (assignment fig. 14)
w0 = apply_restrictions(route_distances(wp), ELEV, GRAD, 'MD824', ALT_MAX_DEFAULT, IAS_MAX_DEFAULT, ...
                        O.sid_grad_default, ALT_FINAL);
tas = flyby_tas(w0, IAS_CLIMB, IAS_MAX_DEFAULT);
tas(ismember({wp.name}, {'CA2500', 'NANDO'})) = NaN;   % end of the CA leg; NANDO is fly-over
[wp, turns] = add_flyby_turns(wp, tas, [w0.ias_max]);
writetable(turns, fullfile(out,'VIRAJES-SID.xlsx'), 'Sheet', 'Virajes', 'WriteMode', 'replacefile');

wp = route_distances(wp);
dFinal = (ALT_FINAL - ELEV) / GRAD * FT2M;   % m from DER where the gradient reaches ALT_FINAL
wp = insert_on_route(wp, dFinal, sprintf('A%d', ALT_FINAL), ...
    sprintf('Aux.: la pendiente de %.1f%% alcanza %d ft (calculado)', 100*GRAD, ALT_FINAL));
wp = apply_restrictions(wp, ELEV, GRAD, 'MD824', ALT_MAX_DEFAULT, IAS_MAX_DEFAULT, ...
                        O.sid_grad_default, ALT_FINAL);

% --- Outputs ---------------------------------------------------------------
KML_COLOR_SID = 'ffff8000';   % aabbggrr, opaque azure
attr = create_attr();
attr.label = 'NANDO3R';
attr.edgecolor = KML_COLOR_SID;
kmlwrite_polyline(wp, fullfile(out,'SID-NANDO3R.kml'), attr);
export_proc_table(fullfile(out,'SID-NANDO3R'), wp, 'Distancia total (NM)');
plot_vertical_limits(wp, 'SID NANDO3R – altitud mínima e IAS máxima', ...
                     fullfile(out,'SID-NANDO3R-vertical.png'), 'DER36R');
fprintf('SID NANDO3R: %d puntos, %.1f NM\n', numel(wp), wp(end).Total_dist/C.NM2M);
for i=1:numel(wp)
    fprintf('%-7s trk %5.1f  d %5.1f NM  tot %5.1f  alt %5d-%d  IAS<=%d\n', ...
        wp(i).name, wp(i).track, wp(i).dist/C.NM2M, wp(i).Total_dist/C.NM2M, ...
        wp(i).alt_min, wp(i).alt_max, wp(i).ias_max);
end
