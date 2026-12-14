function P = marcar_tablas(c, build)
% Filas usadas de las tablas de codificacion de la carta c (c.tablas), una
% entrada de P por pagina: tamano, cajas [x0 y0 x1 y1] (bp, origen arriba-izq),
% etiquetas y texto de comprobacion. Las filas salen de las rayas horizontales
% de la tabla (render de la pagina) y de la columna izquierda (pdftotext).
html = fileread(fullfile(build, [c.id '-todas.html']), 'Encoding', 'UTF-8');
paginas = regexp(html, '<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', 'tokens');
P = struct('pag', {}, 'W', {}, 'H', {}, 'cajas', {}, 'etiq', {}, 'log', {});
marcados = {};
for pag = unique([c.tablas.pag])
    pg = paginas{pag};
    W = str2double(pg{1}); H = str2double(pg{2});
    L = lineas(pg{3});
    img = imread(fullfile(build, sprintf('%s-%d.png', c.id, pag)));
    R = rayas(1 - double(max(img, [], 3))/255, size(img, 2)/W);
    p = struct('pag', pag, 'W', W, 'H', H, 'cajas', zeros(0, 4), 'etiq', {{}}, 'log', {{}});
    for s = c.tablas([c.tablas.pag] == pag)
        [cajas, textos, yt] = filas_seccion(L, R, s);
        for i = 1:numel(textos)
            ok = any(ismember(textos{i}, s.nombres)) || (any(strcmp(textos{i}, 'CA')) && any(startsWith(s.nombres, 'CA')));
            assert(ok, 'fila marcada que no esta en la ruta (%s, p.%d): %s', c.id, pag, strjoin(textos{i}, ' '));
            marcados = [marcados, textos{i}]; %#ok<AGROW>
            p.log{end+1} = sprintf('p.%d "%s": %s', pag, s.titulo, strjoin(textos{i}, ' '));
        end
        p.cajas = [p.cajas; cajas];
        p.etiq{end+1} = {max(cajas(:,3)), yt, s.etiqueta};
    end
    P(end+1) = p; %#ok<AGROW>
end
fijos = unique(vertcat(c.tablas.nombres));
fijos = fijos(~cellfun(@isempty, regexp(fijos, '^([A-Z]{5}|[A-Z]{2}\d{3}|THR\d\d)$', 'once')));
falta = setdiff(fijos, marcados);
assert(isempty(falta), 'fijos de la ruta sin fila marcada en %s: %s', c.id, strjoin(falta, ','));
end

function L = lineas(pg)
% Lineas de texto de la pagina: texto, palabras y caja de cada palabra (bp).
t = regexp(pg, '<line[^>]*>(.*?)</line>', 'tokens');
L = struct('texto', {}, 'w', {}, 'b', {});
for k = 1:numel(t)
    q = regexp(t{k}{1}, '<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', 'tokens');
    w = cellfun(@(x) entidades(x{5}), q, 'UniformOutput', false);
    b = cell2mat(cellfun(@(x) str2double(x(1:4)), q', 'UniformOutput', false));
    L(end+1) = struct('texto', strjoin(w, ' '), 'w', {w}, 'b', b); %#ok<AGROW>
end
end

function s = entidades(s)
s = strrep(strrep(strrep(strrep(strrep(s, '&apos;', ''''), '&quot;', '"'), '&lt;', '<'), '&gt;', '>'), '&amp;', '&');
end

function R = rayas(dk, pxpt)
% Rayas horizontales de tabla: filas de pixeles con un tramo oscuro continuo de
% al menos la mitad del ancho de pagina. R = [y x0 x1] en bp.
MIN_FRAC = 0.5;
oscuro = dk > 0.4;
y = []; x = zeros(0, 2);
for r = find(mean(oscuro, 2) > MIN_FRAC)'
    d = diff([0 oscuro(r,:) 0]); s = find(d == 1); e = find(d == -1) - 1;
    [n, k] = max(e - s + 1);
    if n < MIN_FRAC*size(dk, 2), continue; end
    y(end+1) = r; x(end+1,:) = [s(k) e(k)]; %#ok<AGROW>
end
g = cumsum([1, diff(y) > 1]);                       % pixeles contiguos = una raya
R = [accumarray(g', y', [], @mean), accumarray(g', x(:,1), [], @min), accumarray(g', x(:,2), [], @max)];
R = (R - 0.5)/pxpt;
end

function [cajas, textos, yt] = filas_seccion(L, R, s)
% Filas de la seccion s: desde la primera fila (palabra de la columna izquierda,
% s.ancla) bajo el titulo, mientras las filas sigan contiguas (comparten raya).
X_ANCLA = 70;                                        % bp: columna izquierda de la tabla
it = find(contains(lower({L.texto}), lower(s.titulo)));
assert(numel(it) == 1, 'titulo "%s": %d coincidencias', s.titulo, numel(it));
yt = mean(L(it).b(1, [2 4]));
w = [L.w]'; b = vertcat(L.b);
yc = (b(:,2) + b(:,4))/2;
ancla = find(~cellfun(@isempty, regexp(w, s.ancla, 'once')) & b(:,1) < X_ANCLA & yc > yt);
[~, o] = sort(yc(ancla)); ancla = ancla(o);
cajas = zeros(0, 4); textos = {};
for a = ancla'
    i0 = find(R(:,1) < yc(a), 1, 'last'); i1 = find(R(:,1) > yc(a), 1);
    if ~isempty(cajas) && abs(R(i0,1) - cajas(end,4)) > 0.5, break; end
    cajas(end+1,:) = [max(R([i0 i1],2)), R(i0,1), min(R([i0 i1],3)), R(i1,1)]; %#ok<AGROW>
    textos{end+1} = w(yc > R(i0,1) & yc < R(i1,1))'; %#ok<AGROW>
    if numel(textos) == s.nmax, break; end
end
assert(~isempty(cajas), 'seccion "%s" sin filas', s.titulo);
end
