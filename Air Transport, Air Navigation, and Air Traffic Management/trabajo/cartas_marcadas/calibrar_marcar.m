function calibrar_marcar()
% Calibra cada carta AIP (lat/lon -> coordenadas de pagina) con su reticula y
% escribe build/<id>.tex (carta original de fondo + ruta en TikZ) y
% build/calibracion.txt. Lo lanza build.sh (que antes renderiza las cartas a
% PNG y extrae las etiquetas con pdftotext). Coordenadas de pagina en bp
% (1/72 in), origen arriba-izquierda, igual que pdftotext -bbox-layout.
here  = fileparts(mfilename('fullpath'));
build = fullfile(here, 'build');
out   = fullfile(here, '..', 'matlab', 'out');
DPI   = 200;
MM    = 25.4/72;                       % bp -> mm

rd  = @(f) readtable(fullfile(out, f), 'VariableNamingRule', 'preserve');
sid = rd('SID-NANDO3R.xlsx');  lle = rd('LLEGADA-AMMOS1B.xlsx');
ils = rd('APR-ILS21.xlsx');    rnp = rd('APR-RNPY21.xlsx');
fru = rd('FRUSTRADA-ILS21.xlsx');
ruta = @(T, nombres, estilo) struct('estilo', estilo, 'nombres', {nombres}, 'll', coords(T, nombres));
% tabla de codificacion: pagina, titulo de la seccion, palabra de la columna izquierda
% que abre cada fila, fijos de la ruta que deben estar en las filas, max. filas, etiqueta
tabla = @(pag, titulo, ancla, T, nmax, etiqueta) struct('pag', pag, 'titulo', titulo, 'ancla', ancla, ...
                    'nombres', {T.Nombre}, 'nmax', nmax, 'etiqueta', etiqueta);
LLBG = '^(RNAV1|RNP)$';

C = {};
% ---------- SID NANDO3R (LEMD SID 7, p.1; A3 apaisada 1191 x 842) ----------
c = struct('id', 'SID_7_NANDO3R', 'pdf', '../cartas/LEMD/SID_7.pdf', 'W', 1191, 'H', 842);
% pdftotext no lee bien estas etiquetas: posiciones medidas a mano (bp).
% meridianos [lon, x arriba, x abajo]; paralelos [lat, y izq, y der]. Las lineas
% de 30' (sin etiqueta) se interpolan y se aceptan solo si se detectan.
c.grid = grid_manual([-6 223.3 204.5; -5 459.8 448.8; -4 696.1 693.1; -3 932.5 937.8], ...
                     [41 277.3 286.0; 40 592.6 601.0], [107 800], [78 1150]);
c.clip   = [78 107 1150 800];
c.tramos = {ruta(sid, sid.Nombre, 'solid')};
c.circ   = fijos(sid);
c.carta  = fijos_carta(sid);
c.etiq   = {{'CA2500', 'CA 2500 ft', 'west', 6, 8}};
c.leyenda = {735, 83, 'west'};
c.tablas = tabla(4, 'NANDO3R:', '^\d{3}$', sid, Inf, 'Usada en el trabajo: SID NANDO3R (filas 001-007)');
% recuadro "NANDO3R, PINAR4R, RBO4R, VTB2R" (~1:500 000, otra escala y origen): se calibra con los
% simbolos de sus fijos; 'aprox' = centro aproximado (bp) de cada simbolo, afinado sobre la imagen.
fi = {'MD047'; 'MD048'; 'MD049'};
c.inset = struct('clip', [601 556 796 780], 'fijos', {fi}, 'aprox', [637.2 704.9; 721.7 603.1; 764.6 634.8], ...
                 'll', cell2mat(cellfun(@(n) posicion_carta(sid, c.carta, n), fi, 'UniformOutput', false)));
C{end+1} = c;

% ---------- STAR AMMOS1B (LLBG STAR 21-26, p.1; A4 girada 595 x 842) ----------
c = struct('id', 'LLBG_STAR_AMMOS1B', 'pdf', '../cartas/LLBG/LL_AD_2_LLBG_STAR-21-26-1_V2_en.pdf', 'W', 595.276, 'H', 841.89);
[c.grid, c.clip] = grid_auto(fullfile(build, [c.id '.html']));
c.tramos = {ruta(lle, lle.Nombre, 'solid')};
c.circ   = fijos(lle);
c.carta  = fijos_carta(lle);
c.etiq   = {};
c.leyenda = {95, 809, 'west'};
c.tablas = tabla(2, 'AMMOS1B STAR', LLBG, lle, Inf, 'Usada en el trabajo: STAR AMMOS1B');
C{end+1} = c;

% ---------- ILS 21 (IAC 21-4, p.1; A4 vertical) ----------
c = struct('id', 'LLBG_IAC_ILS21', 'pdf', '../cartas/LLBG/LL_AD_2_LLBG_IAC_21-4_V3_en.pdf', 'W', 595.22, 'H', 842);
[c.grid, c.clip] = grid_auto(fullfile(build, [c.id '.html']));
c.tramos = {ruta(ils, ils.Nombre, 'solid'), ruta(fru, fru.Nombre, 'solid')};
c.circ   = [fijos(ils); {'CA1000'; 'GEMDA'}];
c.carta  = fijos_carta(ils);
c.etiq   = {{'CA1000', 'CA 1000 ft', 'west', 10, 14}};
c.leyenda = {95, 814, 'west'};
c.tablas = [tabla(2, 'ILS RWY 21 (from TADOV)', LLBG, ils, Inf, 'Usada en el trabajo: ILS 21 desde TADOV'), ...
            tabla(2, 'STANDARD MISSED APPROACH', LLBG, fru, 2, 'Usada: frustrada CA + DF GEMDA (HM no)')];
C{end+1} = c;

% ---------- RNP Y 21 (IAC RNPY21, p.1; A4 vertical) ----------
c = struct('id', 'LLBG_IAC_RNPY21', 'pdf', '../cartas/LLBG/LL_AD_2_LLBG_IAC_RNPY21_en.pdf', 'W', 595.276, 'H', 841.89);
[c.grid, c.clip] = grid_auto(fullfile(build, [c.id '.html']));
c.tramos = {ruta(rnp, rnp.Nombre, 'solid')};
c.circ   = fijos(rnp);
c.carta  = fijos_carta(rnp);
c.etiq   = {};
c.leyenda = {95, 821, 'west'};
c.tablas = [tabla(2, 'RNP Y RWY 21 (FROM TADOV)', LLBG, rnp, Inf, 'Usada en el trabajo: RNP Y 21 desde TADOV'), ...
            tabla(2, 'Standard missed approach', LLBG, fru, 2, 'Usada: frustrada CA + DF GEMDA (HM no)')];
c.sin_lineas = true;   % esta carta solo dibuja las lineas de 32N y 35E; el resto son marcas del borde
C{end+1} = c;

% ---------- calibrar y escribir ----------
fid = fopen(fullfile(build, 'calibracion.txt'), 'w');
pr = @(varargin) arrayfun(@(f) fprintf(f, varargin{:}), [1 fid], 'UniformOutput', false);
for k = 1:numel(C)
    c = C{k};
    pr('\n=== %s ===\n', c.id);
    img = imread(fullfile(build, [c.id '-1.png']));
    dk  = 1 - double(max(img, [], 3))/255;     % "oscuridad gris": lineas negras/grises, no colores
    assert(abs(size(img,2)/c.W - DPI/72) < 0.01, 'tamano de pagina inesperado en %s', c.id);
    pxpt = size(img, 2)/c.W;
    G = c.grid;
    for i = 1:numel(G)
        G(i) = detectar_linea(dk, pxpt, G(i));
        nota = tern(G(i).ok, '', '-> DESCARTADA');
        if ~G(i).ok && isfield(c, 'sin_lineas')          % reticula sin lineas: recta entre las dos etiquetas
            G(i) = linea_etiquetas(G(i)); nota = '-> recta entre etiquetas del marco';
        end
        pr('  linea %s %8.4f: %3d puntos, rms %.2f bp %s\n', G(i).tipo, G(i).val, G(i).n, G(i).rms, nota);
    end
    G = G([G.ok]);
    D = G([G.n] > 0);
    d = [arrayfun(@(L) evalpol(L, L.s0) - L.p0, D), arrayfun(@(L) evalpol(L, L.s1) - L.p1, D)];
    pr('  linea detectada - centro de etiqueta: media %+.2f bp, std %.2f bp, max %.2f bp (n=%d)\n', mean(d), std(d), max(abs(d)), numel(d));
    [P, nM, nP] = intersecciones(G);
    if size(P,1) < 4, pr('  NO CALIBRABLE: solo %d intersecciones\n', size(P,1)); continue; end
    M = ajustar_modelo(P, nM, nP);
    pr('  %d meridianos x %d paralelos -> %d intersecciones; modelo %s\n', nM, nP, size(P,1), M.desc);
    pr('  RMS ajuste %.2f bp = %.2f mm (max %.2f mm); RMS leave-one-out %.2f mm\n', M.rms, M.rms*MM, M.max*MM, M.loo*MM);
    MI = [];
    if isfield(c, 'inset')
        [MI, res] = calibrar_inset(dk, pxpt, c.inset);
        pr('  recuadro: semejanza con %d fijos (%s), residuo por fijo [mm]: %s\n', numel(c.inset.fijos), strjoin(c.inset.fijos', ','), mat2str(res*MM, 2));
    end
    T = marcar_tablas(c, build);
    cellfun(@(s) pr('  tabla %s\n', s), [T.log], 'UniformOutput', false);
    escribir_tex(fullfile(build, [c.id '.tex']), c, M, MI, T);
end
fclose(fid);
end

% ======================= reticula =======================
function G = grid_manual(mer, par, yr, xr)
% Meridianos y paralelos etiquetados + candidatos intermedios/extrapolados (30').
G = struct('tipo', {}, 'val', {}, 'p0', {}, 'p1', {}, 's0', {}, 's1', {}, 'pol', {}, 'sm', {}, 'sh', {}, 'n', {}, 'rms', {}, 'ok', {});
G = [G, candidatos(mer, 'v', yr, xr)];
G = [G, candidatos(par, 'h', xr, yr)];
end

function L = candidatos(tab, tipo, sr, lim)
tab = sortrows(tab, 1);
d = diff(tab);                                   % paso entre lineas etiquetadas
ext = [tab(1,:) - d(1,:)/2; tab(end,:) + d(end,:)/2];
mid = (tab(1:end-1,:) + tab(2:end,:))/2;
tab = sortrows([tab; mid; ext], 1);
L = struct('tipo', {}, 'val', {}, 'p0', {}, 'p1', {}, 's0', {}, 's1', {}, 'pol', {}, 'sm', {}, 'sh', {}, 'n', {}, 'rms', {}, 'ok', {});
for i = 1:size(tab, 1)
    if min(tab(i,2:3)) < lim(1)+5 || max(tab(i,2:3)) > lim(2)-5, continue; end
    L(end+1) = struct('tipo', tipo, 'val', tab(i,1), 'p0', tab(i,2), 'p1', tab(i,3), 's0', sr(1)+4, 's1', sr(2)-4, ...
                      'pol', [], 'sm', 0, 'sh', 1, 'n', 0, 'rms', NaN, 'ok', false); %#ok<AGROW>
end
end

function [G, clip] = grid_auto(html)
% Etiquetas "dd°mm'" de pdftotext -bbox-layout emparejadas por valor: dos en
% la misma vertical -> linea 'v' (x = f(y)); dos en la misma horizontal -> 'h'.
txt = fileread(html, 'Encoding', 'UTF-8');
t = regexp(txt, '<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(\d{2})°(\d{2})(?:&apos;)?[NSEW]?</word>', 'tokens');
w = cellfun(@(q) str2double(q), t, 'UniformOutput', false); w = vertcat(w{:});   % xMin yMin xMax yMax deg min
val = w(:,5) + w(:,6)/60;  cx = (w(:,1)+w(:,3))/2;  cy = (w(:,2)+w(:,4))/2;
G = struct('tipo', {}, 'val', {}, 'p0', {}, 'p1', {}, 's0', {}, 's1', {}, 'pol', {}, 'sm', {}, 'sh', {}, 'n', {}, 'rms', {}, 'ok', {});
izq = []; der = []; arr = []; aba = [];
for v = unique(val)'
    idx = find(val == v);
    for a = idx'
        for b = idx'
            if abs(cx(a)-cx(b)) < 20 && cy(b)-cy(a) > 100           % a arriba, b abajo
                G(end+1) = struct('tipo', 'v', 'val', v, 'p0', cx(a), 'p1', cx(b), 's0', w(a,4)+3, 's1', w(b,2)-3, ...
                                  'pol', [], 'sm', 0, 'sh', 1, 'n', 0, 'rms', NaN, 'ok', false); %#ok<AGROW>
                arr(end+1) = w(a,4); aba(end+1) = w(b,2); %#ok<AGROW>
            elseif abs(cy(a)-cy(b)) < 20 && cx(b)-cx(a) > 100       % a izquierda, b derecha
                G(end+1) = struct('tipo', 'h', 'val', v, 'p0', cy(a), 'p1', cy(b), 's0', w(a,3)+3, 's1', w(b,1)-3, ...
                                  'pol', [], 'sm', 0, 'sh', 1, 'n', 0, 'rms', NaN, 'ok', false); %#ok<AGROW>
                izq(end+1) = w(a,3); der(end+1) = w(b,1); %#ok<AGROW>
            end
        end
    end
end
% el marco del mapa queda entre las etiquetas de los dos lados
clip = [max(izq)+2, max(arr)+2, min(der)-2, min(aba)-2];
end

% ======================= deteccion de lineas =======================
function L = detectar_linea(dk, pxpt, L)
% Linea 'v': x = f(y) (s = y); 'h': y = f(x) (s = x). La linea se muestrea por
% segmentos de SEG bp: se promedia el perfil transversal de todas las filas
% del segmento, alineadas sobre la posicion estimada, y se toma el maximo.
% Una linea fina y tenue se acumula; el relieve y los textos que la cruzan no.
% Dos pasadas: ventana ancha sobre la estimacion lineal, estrecha sobre el ajuste.
SEG = 20;
s = ((L.s0:SEG:L.s1-SEG) + SEG/2)';
for pasada = 1:2
    win = tern(pasada == 1, 10, 3);
    v = nan(size(s));
    for k = 1:numel(s)
        ss = (s(k)-SEG/2 : 1/pxpt : s(k)+SEG/2)';
        if pasada == 1, est = L.p0 + (L.p1-L.p0)*(ss-L.s0)/(L.s1-L.s0); else, est = evalpol(L, ss); end
        v(k) = pico_alineado(dk, pxpt, L.tipo, ss, est, win);
    end
    ok = ~isnan(v);
    if nnz(ok) < 6, L.ok = false; L.n = nnz(ok); return; end
    L = ajuste_robusto(L, s(ok), v(ok));
end
L.ok = L.n >= max(6, 0.4*numel(s)) && L.rms < 0.7;
end

function v = pico_alineado(dk, pxpt, tipo, ss, est, win)
nw = ceil(win*pxpt); off = -nw:nw; pf = zeros(1, numel(off)); cnt = 0; e = round(est*pxpt);
for k = 1:numel(ss)
    c = ceil(ss(k)*pxpt); idx = e(k) + off;
    if tipo == 'v'
        if c < 1 || c > size(dk,1) || idx(1) < 1 || idx(end) > size(dk,2), continue; end
        pf = pf + dk(c, idx);
    else
        if c < 1 || c > size(dk,2) || idx(1) < 1 || idx(end) > size(dk,1), continue; end
        pf = pf + dk(idx, c)';
    end
    cnt = cnt + 1;
end
if cnt < 5, v = NaN; return; end
pf = pf/cnt;
d = 3;   % respuesta de linea fina: resta el fondo a +-3 px (anula rellenos grises planos)
pf = [zeros(1,d), pf(1+d:end-d) - max(pf(1:end-2*d), pf(1+2*d:end)), zeros(1,d)];
[m, j] = max(pf);
if m < 0.05 || j <= d || j >= numel(pf)-d, v = NaN; return; end
den = pf(j-1) - 2*pf(j) + pf(j+1);                       % interpolacion parabolica
d = tern(den < -1e-6, max(-1, min(1, 0.5*(pf(j-1)-pf(j+1))/den)), 0);
v = (mean(e) - 0.5 + off(j) + d)/pxpt;
end

function L = ajuste_robusto(L, s, v)
L.sm = (L.s0+L.s1)/2; L.sh = (L.s1-L.s0)/2;
t = (s-L.sm)/L.sh;  keep = true(size(t));
for it = 1:6
    p = polyfit(t(keep), v(keep), 2);
    r = v - polyval(p, t);
    thr = max(3*1.4826*median(abs(r(keep))), 0.3);
    keep = abs(r) < thr;
end
L.pol = p; L.n = nnz(keep); L.rms = sqrt(mean(r(keep).^2));
end

function v = evalpol(L, s), v = polyval(L.pol, (s-L.sm)/L.sh); end

function L = linea_etiquetas(L)
L.sm = (L.s0+L.s1)/2; L.sh = (L.s1-L.s0)/2;
L.pol = [0, (L.p1-L.p0)/2, (L.p0+L.p1)/2];
L.n = 0; L.rms = NaN; L.ok = true;
end

function [P, nM, nP] = intersecciones(G)
V = G([G.tipo] == 'v'); Hh = G([G.tipo] == 'h');
nM = numel(V); nP = numel(Hh); P = [];
for i = 1:numel(V)
    for j = 1:numel(Hh)
        x = Hh(j).sm; y = V(i).sm;
        for it = 1:30, y = evalpol(Hh(j), x); x = evalpol(V(i), y); end
        if x < Hh(j).s0-5 || x > Hh(j).s1+5 || y < V(i).s0-5 || y > V(i).s1+5, continue; end
        P(end+1,:) = [V(i).val, Hh(j).val, x, y]; %#ok<AGROW>  (valor linea v, valor linea h, x, y)
    end
end
end

% ======================= modelo lat/lon -> pagina =======================
function M = ajustar_modelo(P, nM, nP)
% P = [val_v, val_h, x, y]. La linea 'v' es un meridiano (lon) salvo en las
% cartas giradas (STAR), donde es un paralelo: se decide por el valor.
eslon = @(v) v < 0 | v > 33.3;   % lon: W (negativa) o 33,5-36 E; lat: 31-33 o 39-42
if ~eslon(P(1,1)), lat = P(:,1); lon = P(:,2); dlat = min(nM-1,2); dlon = min(nP-1,2);
else,                     lon = P(:,1); lat = P(:,2); dlon = min(nM-1,2); dlat = min(nP-1,2); end
M.lon0 = mean(lon); M.lat0 = mean(lat);
[I, J] = meshgrid(0:dlon, 0:dlat); sel = (I+J) <= 2;
M.I = I(sel)'; M.J = J(sel)';
M.desc = sprintf('%d terminos (lon^i lat^j, i<=%d, j<=%d, i+j<=2)', numel(M.I), dlon, dlat);
A = diseno(M, lat, lon);
M.ax = A\P(:,3); M.ay = A\P(:,4);
r = [A*M.ax - P(:,3), A*M.ay - P(:,4)];
M.rms = sqrt(mean(sum(r.^2, 2))); M.max = max(sqrt(sum(r.^2, 2)));
n = size(P,1); e = zeros(n,1);
for k = 1:n
    m = true(n,1); m(k) = false;
    e(k) = norm([A(k,:)*(A(m,:)\P(m,3)) - P(k,3), A(k,:)*(A(m,:)\P(m,4)) - P(k,4)]);
end
M.loo = sqrt(mean(e.^2));
end

function A = diseno(M, lat, lon)
A = zeros(numel(lat), numel(M.I));
for k = 1:numel(M.I), A(:,k) = (lon-M.lon0).^M.I(k) .* (lat-M.lat0).^M.J(k); end
end

function xy = proyectar(M, ll)      % ll = [lat lon] -> [x y] (bp, origen arriba-izq)
A = diseno(M, ll(:,1), ll(:,2));
xy = [A*M.ax, A*M.ay];
end

% ======================= ruta =======================
function ll = coords(T, nombres)
[tf, i] = ismember(nombres, T.Nombre);
assert(all(tf), 'fijo no encontrado: %s', strjoin(nombres(~tf), ','));
ll = [T.('Latitud (°)')(i), T.('Longitud (°)')(i)];
end

function n = fijos(T)
% Fijos de la tabla sin los puntos auxiliares de viraje y arco (descripcion 'Aux.').
n = T.Nombre(~startsWith(T.('Descripción'), 'Aux.'));
end

function m = fijos_carta(T)
% En los virajes de paso la tabla lleva el punto medio del arco; la posicion del fijo
% publicado va en la descripcion ('fijo de carta: lat X, lon Y'): el circulo va ahi.
m = containers.Map();
for i = 1:height(T)
    t = regexp(T.('Descripción'){i}, 'fijo de carta: lat ([-\d.]+), lon ([-\d.]+)', 'tokens', 'once');
    if ~isempty(t), m(T.Nombre{i}) = str2double(t); end
end
end

% ======================= recuadro de detalle =======================
function ll = posicion_carta(T, carta, nombre)
% Posicion del simbolo publicado: la de 'fijo de carta' si existe, la de la tabla si no.
if isKey(carta, nombre), ll = carta(nombre); else, ll = coords(T, {nombre}); end
end

function [M, res] = calibrar_inset(dk, pxpt, ins)
% El recuadro no tiene reticula: semejanza (traslacion, giro, escala; 4 parametros)
% lat/lon -> pagina ajustada a los centros de los simbolos de sus fijos (6 ecuaciones con 3 fijos).
xy = cell2mat(arrayfun(@(i) centro_simbolo(dk, pxpt, ins.aprox(i,:)), (1:size(ins.aprox,1))', 'UniformOutput', false));
lat0 = mean(ins.ll(:,1)); lon0 = mean(ins.ll(:,2)); k = cosd(lat0);
u = (ins.ll(:,2)-lon0)*k; w = -(ins.ll(:,1)-lat0);          % este, sur (y de pagina crece hacia abajo)
n = size(u,1); Z = zeros(n,1); O = ones(n,1);
q = [O Z u w; Z O w -u] \ [xy(:,1); xy(:,2)];                % [tx ty p q]: x = tx+p*u+q*w, y = ty-q*u+p*w
M = struct('lon0', lon0, 'lat0', lat0, 'I', [0 1 0], 'J', [0 0 1], 'ax', [q(1); q(3)*k; -q(4)], 'ay', [q(2); -q(4)*k; -q(3)]);
res = sqrt(sum((proyectar(M, ins.ll) - xy).^2, 2));
end

function xy = centro_simbolo(dk, pxpt, xy0)
% Centro del simbolo de fijo (circulo fino de radio ~3,6 bp): maximo de la oscuridad media
% sobre el anillo, buscado en +-5 bp alrededor de xy0 y en radios de 3,0 a 4,2 bp.
[dx, dy, R] = ndgrid(-5:0.1:5, -5:0.1:5, 3.0:0.2:4.2);
a = linspace(0, 2*pi, 49); a(end) = [];
s = zeros(size(dx));
for t = a
    X = (xy0(1) + dx + R*cos(t))*pxpt + 0.5; Y = (xy0(2) + dy + R*sin(t))*pxpt + 0.5;
    s = s + interp2(dk, X, Y, 'linear', 0);
end
[~, j] = max(s(:));
xy = [xy0(1) + dx(j), xy0(2) + dy(j)];
end

% ======================= TikZ =======================
function escribir_tex(file, c, M, MI, T)
f = fopen(file, 'w');
fprintf(f, '%% Generado por calibrar_marcar.m: %s con la ruta calculada encima.\n', c.id);
fprintf(f, '\\documentclass{article}\n\\usepackage[paperwidth=%.3fbp,paperheight=%.3fbp,margin=0pt]{geometry}\n', c.W, c.H);
fprintf(f, '\\usepackage{graphicx,tikz}\n\\pagestyle{empty}\n\\begin{document}\\noindent\n');
fprintf(f, '\\begin{tikzpicture}[remember picture,overlay,x=1bp,y=1bp]\n');
fprintf(f, '\\node[anchor=south west,inner sep=0pt] at (current page.south west) {\\includegraphics[page=1]{%s}};\n', c.pdf);
dibujar(f, c, M, c.clip);
if ~isempty(MI), ci = c; ci.etiq = {}; dibujar(f, ci, MI, c.inset.clip); end   % el recuadro lleva su propia rotulacion
fprintf(f, '\\node[red,font=\\sffamily\\fontsize{6}{7}\\selectfont,anchor=%s,inner sep=2pt,draw=red,line width=0.3pt,fill=white] at ([shift={(%.2f,%.2f)}]current page.south west) {Ruta marcada por el alumno -- trabajo TNyCA -- la l\\''inea roja es la ruta calculada};\n', ...
        c.leyenda{3}, c.leyenda{1}, c.H - c.leyenda{2});
fprintf(f, '\\end{tikzpicture}\n');
for p = T, escribir_tabla(f, c.pdf, p); end
fprintf(f, '\\end{document}\n');
fclose(f);
end

function escribir_tabla(f, pdf, p)
% Pagina de la tabla de codificacion con su propio tamano y las filas usadas en amarillo.
fprintf(f, '\\newpage\\paperwidth=%.3fbp\\paperheight=%.3fbp\\pdfpagewidth=\\paperwidth\\pdfpageheight=\\paperheight\\noindent\n', p.W, p.H);
fprintf(f, '\\begin{tikzpicture}[remember picture,overlay,x=1bp,y=1bp]\n');
fprintf(f, '\\node[anchor=south west,inner sep=0pt] at (current page.south west) {\\includegraphics[page=%d]{%s}};\n', p.pag, pdf);
fprintf(f, '\\begin{scope}[shift={(current page.south west)}]\n');
for k = 1:size(p.cajas, 1)
    b = p.cajas(k,:);
    fprintf(f, '\\fill[yellow,fill opacity=0.35] (%.2f,%.2f) rectangle (%.2f,%.2f);\n', b(1), p.H-b(2), b(3), p.H-b(4));
end
for e = p.etiq
    e = e{1};
    fprintf(f, '\\node[red,font=\\sffamily\\fontsize{6}{7}\\selectfont,anchor=east,inner sep=1.5pt,draw=red,line width=0.3pt,fill=white] at (%.2f,%.2f) {%s};\n', e{1}, p.H-e{2}, e{3});
end
fprintf(f, '\\end{scope}\n\\end{tikzpicture}\n');
end

function dibujar(f, c, M, clip)
fprintf(f, '\\begin{scope}[shift={(current page.south west)}]\n');
fprintf(f, '\\clip (%.2f,%.2f) rectangle (%.2f,%.2f);\n', clip(1), c.H-clip(2), clip(3), c.H-clip(4));
todos = struct('nombre', {}, 'xy', {});
for t = c.tramos
    t = t{1}; xy = proyectar(M, t.ll); xy(:,2) = c.H - xy(:,2);
    fprintf(f, '\\draw[red,line width=1.2pt,line join=round,%s] %s;\n', t.estilo, ...
            strjoin(arrayfun(@(i) sprintf('(%.2f,%.2f)', xy(i,1), xy(i,2)), 1:size(xy,1), 'UniformOutput', false), ' -- '));
    for i = 1:numel(t.nombres), todos(end+1) = struct('nombre', t.nombres{i}, 'xy', xy(i,:)); end %#ok<AGROW>
    if numel(t.nombres) == 2, todos(end+1) = struct('nombre', [t.nombres{1} '-' t.nombres{2}], 'xy', mean(xy)); end %#ok<AGROW>
end
for n = c.circ'
    p = todos(strcmp({todos.nombre}, n{1})); p = p(1);
    if isKey(c.carta, n{1}), q = proyectar(M, c.carta(n{1})); p.xy = [q(1), c.H - q(2)]; end
    fprintf(f, '\\draw[red,line width=0.8pt] (%.2f,%.2f) circle (3bp);\n', p.xy);
end
for e = c.etiq
    e = e{1}; p = todos(strcmp({todos.nombre}, e{1})); p = p(1);
    fprintf(f, '\\node[red,font=\\sffamily\\fontsize{5}{6}\\selectfont,anchor=%s,inner sep=1pt,fill=white,fill opacity=0.7,text opacity=1] at (%.2f,%.2f) {%s};\n', ...
            e{3}, p.xy(1)+e{4}, p.xy(2)-e{5}, e{2});
end
fprintf(f, '\\end{scope}\n');
end

function r = tern(c, a, b), if c, r = a; else, r = b; end, end
