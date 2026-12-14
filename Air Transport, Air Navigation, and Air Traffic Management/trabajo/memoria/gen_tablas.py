#!/usr/bin/env python3
"""Tablas LaTeX (tablas/*.tex) y macros (tablas/nums.tex) a partir de csv/ (volcado de matlab/out/*.xlsx)."""
import csv, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__)); UNIT_TIE = re.compile(r'(\d) (ft|kt|NM|kg|min)\b')
CSV = os.path.join(HERE, 'csv'); OUT = os.path.join(HERE, 'tablas')
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(HERE, 'descripciones_es.csv'), newline='', encoding='utf-8') as fh:
    ES = [(re.compile(r['patron']), r['reemplazo']) for r in csv.DictReader(fh)]

def es(s):
    """Formato LaTeX de los textos MATLAB (pares de descripciones_es.csv, en orden)."""
    for pat, rep in ES: s = pat.sub(rep, s)
    return s

def rd(name):
    with open(os.path.join(CSV, name + '.csv'), newline='', encoding='utf-8') as f:
        rows = list(csv.reader(f))
    return [dict(zip(rows[0], r)) for r in rows[1:]]

def num(s):
    try: return float(s)
    except (ValueError, TypeError): return float('nan')

def f(x, nd=1):
    x = num(x) if isinstance(x, str) else x
    if x is None or (isinstance(x, float) and math.isnan(x)): return '--'
    s =f'{x:,.{nd}f}'.replace(',', '\\,').replace('.', ',')
    return s.replace('-', '$-$', 1) if s.startswith('-') else s

def i0(x):
    x = num(x) if isinstance(x, str) else x
    return '--' if math.isnan(x) else f(x, 0)

def hms(sec):
    sec = int(round(sec)); return f'{sec//3600}:{(sec%3600)//60:02d}:{sec%60:02d}'

def tex(s):
    s = s.replace('&', r'\&').replace('%', r'\%').replace('_', r'\_').replace('#', r'\#')
    return s.replace('→', r'$\rightarrow$').replace('≤', r'$\le$')

def write(name, body):
    with open(os.path.join(OUT, name + '.tex'), 'w', encoding='utf-8') as fh: fh.write(UNIT_TIE.sub(r'\1~\2', body))

def longtable(cols, align, rows, caption, label, font=r'\footnotesize', sep='2.8pt'):
    n = len(cols); head = ' & '.join(cols) + r'\\'
    s = [r'\par\Needspace{12\baselineskip}\begingroup' + font + r'\setlength{\tabcolsep}{' + sep + '}', r'\begin{longtable}{' + align + '}',
         r'\caption{' + caption + r'}\label{' + label + r'}\\', r'\toprule', head, r'\midrule', r'\endfirsthead',
         r'\multicolumn{%d}{l}{\small\itshape (continuación)}\\' % n, r'\toprule', head, r'\midrule', r'\endhead',
         r'\midrule', r'\multicolumn{%d}{r}{\small\itshape continúa}\\' % n, r'\endfoot',
         r'\bottomrule', r'\endlastfoot']
    s += [' & '.join(r) + r'\\' for r in rows]
    s += [r'\end{longtable}', r'\endgroup']
    return '\n'.join(s) + '\n'

def tabular(cols, align, rows, caption, label, font=r'\footnotesize', pos='htbp'):
    s = [r'\begin{table}[' + pos + ']', r'\centering', font + r'\setlength{\tabcolsep}{3.5pt}',
         r'\caption{' + caption + r'}\label{' + label + r'}',
         r'\begin{tabular}{' + align + '}', r'\toprule', ' & '.join(cols) + r'\\', r'\midrule']
    s += [' & '.join(r) + r'\\' for r in rows]
    s += [r'\bottomrule', r'\end{tabular}', r'\end{table}']
    return '\n'.join(s) + '\n'

N = {}
AUX = re.compile(r'^\w+[-+]\d+$')   # puntos auxiliares de los virajes de paso (is_aux_point.m)
FT_M = 0.3048
def aux(r): return bool(AUX.match(r['Nombre']))
def by(tab, name): return next(r for r in tab if r['Nombre'] == name)
FLYBY_TXT = 'filas agrupadas por viraje de paso (sección~\\ref{sec:flyby})'
PHASES = [('SID', 'SID'), ('ENRUTA', 'En-ruta'), ('LLEGADA', 'AMMOS1B + ILS 21'), ('RNPY21', 'RNP Y 21')]
TURN_AUX = re.compile(r'^(\w+)([-+])(\d+)$'); BEARING = re.compile(r', (\d+)°$')
# r y coordenadas de carta: ya en la tabla de virajes y en el Excel
MIDPOINT = re.compile(r'; viraje de paso de (\d+)° \(r = [\d.]+ NM\), punto medio del arco; fijo de carta: .*$')
CHART_FIX = re.compile(r'fijo de carta: lat ([\d.-]+), lon ([\d.-]+)')

def turn_desc(sign, desc):
    """Descripción LaTeX de un punto de tangencia de un viraje de paso (el fijo va en el nombre)."""
    return '%s del viraje, marc. %s°' % ('Fin' if sign == '+' else 'Inicio', BEARING.search(desc).group(1))

def group_turns(tab, drop=None):
    """Filas de la memoria: de cada viraje de paso quedan el inicio (FIJO-n), el punto medio y el fin (FIJO+n);
    se omiten también las filas cuyo nombre casa con drop. Tras filas omitidas, la d de la fila que queda es la
    diferencia de las D acumuladas de las dos filas que quedan (no la suma de las d redondeadas)."""
    last = {}
    for r in tab:
        m = TURN_AUX.match(r['Nombre'])
        if m: last[m.group(1, 2)] = max(last.get(m.group(1, 2), 0), int(m.group(3)))
    dcol = next(k for k in tab[0] if k.startswith(('Distancia total', 'Distancia restante')))
    out, dropped, skipped, prev = [], [], False, None
    for r in tab:
        m = TURN_AUX.match(r['Nombre'])
        inner = m and int(m.group(3)) < last[m.group(1, 2)]
        if inner or (drop and drop.fullmatch(r['Nombre'])):
            if not inner: dropped.append(r['Nombre'])
            skipped = True
            continue
        if skipped: r = dict(r, **{'Distancia (NM)': abs(num(r[dcol]) - num(prev[dcol]))})
        prev, skipped = r, False
        if m and 'Descripción' in r: r['tex'] = turn_desc(m.group(2), r['Descripción'])
        if dropped:
            r['tex'] = tex(es(r['Descripción'])) + '; omitidos %d aux. %s a %s' % (len(dropped), dropped[0], dropped[-1])
            dropped = []
        out.append(r)
    return out

# ---------------------------------------------------------------- en-ruta
e0 = rd('enroute-sinviento'); e1 = rd('enroute-conviento'); ex = rd('enroute-viento-extra')
amax = {r['Altitud máxima (ft)'] for r in e0[1:]}; assert len(amax) == 1, 'Alt máx en-ruta no es única'
rows = [[r['Número'], r['Nombre'], f(r['Latitud (°)'], 4), f(r['Longitud (°)'], 4), i0(r['Altitud mínima (ft)']),
         f(r['Derrota (°)'], 1), f(r['Distancia (NM)'], 2), f(r['Distancia total (NM)'], 2),
         i0(r['Dirección del viento (°)']) + '/' + i0(r['Velocidad del viento (kt)']), i0(r['GS (kt)']),
         i0(r['Tiempo total (s)'])] for r in group_turns(e0)]
write('tab_enr_sinviento', longtable(
    ['N.º', 'Fijo', 'Lat (°)', 'Lon (°)', r'\makecell{Alt mín\\(ft)}', r'\makecell{Derrota\\(°)}', r'\makecell{$d$\\(NM)}', r'\makecell{$D$\\(NM)}',
     r'\makecell{Viento\\(°/kt)}', r'\makecell{GS\\(kt)}', r'\makecell{$t$\\(s)}'],
    'rlrrrrrrrrr', rows,
    'Fase en-ruta NANDO--ZUKKO sin viento (\\texttt{enroute-sinviento.xlsx}). Alt mín: límite inferior del tramo que termina en el fijo (\\texttt{matlab/data/enroute\\_limits.csv}); máximo %s~ft (FL660) en todos (sección~\\ref{sec:enr-pendiente}); $d$: distancia desde el fijo anterior; $D$: acumulada; viento: previsión LIDO en el fijo~\\cite{simbrief} (dirección de procedencia/intensidad); $t$: tiempo acumulado a TAS %s kt (%s en ZUKKO); ' % (i0(amax.pop()), i0(e0[1]['GS (kt)']), hms(num(e0[-1]['Tiempo total (s)']))) + FLYBY_TXT + '.',
    'tab:enr0'))

rows = []
W_TRK = 'Derrota real desde la posición real (°)'; W_D = 'Distancia desde la posición real (NM)'
W_TOT = 'Distancia total desde las posiciones reales (NM)'
for k, (r, x) in enumerate(zip(e1, ex)):
    assert r['Nombre'] == x['Nombre']
    leg = (f(x['Rumbo'], 1), f(r[W_TRK], 1), f(x['GS'], 1)) if k else ('--',) * 3   # primer fijo: sin tramo
    rows.append([r['Número'], r['Nombre'], *leg,
                 f(r[W_D], 2), f(r[W_TOT], 2), f(x['Desv_NM'], 2),
                 i0(r['Tiempo total (s)']), i0(x['t_dGS_s'])])
write('tab_enr_conviento', longtable(
    ['N.º', 'Fijo', 'Rumbo (°)', 'Derrota real (°)', 'GS (kt)', '$d$ (NM)', '$D$ (NM)', 'Desv. (NM)', '$t_{d/\\mathrm{TAS}}$ (s)', '$t_{d/\\mathrm{GS}}$ (s)'],
    'rlrrrrrrrr', rows,
    'Fase en-ruta con viento (\\texttt{enroute-conviento.xlsx}; rumbo, desviación y $t_{d/\\mathrm{GS}}$ en su hoja «Comparación»). En la hoja «Ruta», latitud y longitud son las del fijo planificado, y derrota y distancias, las medidas desde la posición real, como dicen sus columnas. $d$: desde la posición real al fijo planificado; Desv.: entre la posición real al final del tramo y el fijo.',
    'tab:enr1'))

D0 = num(e0[-1]['Distancia total (NM)']); T0 = num(e0[-1]['Tiempo total (s)'])
D1 = num(e1[-1][W_TOT]); T1 = num(e1[-1]['Tiempo total (s)']); T1g = num(ex[-1]['t_dGS_s'])
gs1 = [num(x['GS']) for x in ex[1:]]
N.update(enrFijos=sum(not aux(r) for r in e0), enrAux=sum(aux(r) for r in e0),enrDist=f(D0, 1), enrTnoW=hms(T0), enrTnoWh=f(T0/3600, 2),
         enrDistW=f(D1, 1), enrTW=hms(T1), enrTWh=f(T1/3600, 2), enrTWg=hms(T1g), enrTWgh=f(T1g/3600, 2),
         enrGSmin=f(min(gs1), 0), enrGSmax=f(max(gs1), 0), enrGSmed=f(D1/(T1g/3600), 0),
         enrDevMax=f(max(num(x['Desv_NM']) for x in ex), 1),
         enrDevMaxFix=max(ex, key=lambda x: num(x['Desv_NM']))['Nombre'],
         enrDevZukko=f(ex[-1]['Desv_NM'], 2), enrDiffW=f((T0-T1)/60, 0), enrDiffWg=f((T0-T1g)/60, 0),
         enrDeltaD=f(num(ex[-1]['D_plan_NM'])-D1, 1), enrDistFF=f(num(ex[-1]['D_plan_NM']), 2), enrDistTwo=f(D0, 2),enrWcaMax=f(max(abs(num(x['WCA_equiv'])) for x in ex), 1))
R_EARTH = 6371000.0; NM_M = 1852.0   # m, mismo radio que orto_reckon
LOX_CHECK_NM = 0.01

def gc_dest(la, lo, d, az):
    la, lo, az = map(math.radians, (la, lo, az)); s = d / R_EARTH
    la2 = math.asin(math.sin(la)*math.cos(s) + math.cos(la)*math.sin(s)*math.cos(az))
    return la2, lo + math.atan2(math.sin(az)*math.sin(s)*math.cos(la), math.cos(s) - math.sin(la)*math.sin(la2))

def rhumb_dest(la, lo, d, az):
    la, lo, az = map(math.radians, (la, lo, az)); s = d / R_EARTH
    la2 = la + s*math.cos(az)
    dpsi = math.log(math.tan(math.pi/4 + la2/2) / math.tan(math.pi/4 + la/2))
    q = (la2 - la) / dpsi if abs(dpsi) > 1e-12 else math.cos(la)
    return la2, lo + s*math.sin(az)/q

def sep_m(a, b):
    h = math.sin((b[0]-a[0])/2)**2 + math.cos(a[0])*math.cos(b[0])*math.sin((b[1]-a[1])/2)**2
    return 2*R_EARTH*math.asin(math.sqrt(h))

def lox_separation(ex):
    """(NM volados, NM entre final ortodrómico y loxodrómico, tramo), de mayor a menor."""
    out = []
    for p, c in zip(ex, ex[1:]):
        d = num(c['GS']) * (num(c['t_dTAS_s']) - num(p['t_dTAS_s'])) / 3600 * NM_M
        a = (num(p['Lat_real']), num(p['Lon_real']), d, num(c['Derrota_real']))
        real = (math.radians(num(c['Lat_real'])), math.radians(num(c['Lon_real'])))
        assert sep_m(gc_dest(*a), real) < LOX_CHECK_NM * NM_M, 'gc_dest no reproduce computeWT en ' + c['Nombre']
        out.append((d / NM_M, sep_m(gc_dest(*a), rhumb_dest(*a)) / NM_M, p['Nombre'] + '--' + c['Nombre']))
    return sorted(out, reverse=True)

lox = lox_separation(ex)
N.update(loxDA=f(lox[0][0], 0), loxA=f(lox[0][1], 1), loxLegA=lox[0][2], loxDB=f(lox[1][0], 0), loxB=f(lox[1][1], 1),
         loxLegB=lox[1][2], loxRestD=f(lox[2][0], 0), loxRest=f(max(x[1] for x in lox[2:]), 1))

D1g = sum(x[0] for x in lox)   # NM sobre el suelo: sum(GS * t_dTAS) por tramo
N.update(enrDistGround=f(D1g, 1), enrDistGroundExtra=f(D1g - D1, 1))
rows = [['Suma de distancias hasta el fijo, $\\sum d$ (NM)', f(D0, 1), f(D1, 1), f(D1, 1)],
        ['Distancia sobre el suelo, $\\sum \\mathrm{GS}\\cdot t$ (NM)', f(D0, 1), f(D1g, 1), f(D1, 1)],
        ['Velocidad usada en el tiempo', 'TAS = 450 kt', 'TAS = 450 kt', 'GS (%s--%s kt)' % (f(min(gs1), 0), f(max(gs1), 0))],
        ['Tiempo NANDO--ZUKKO', hms(T0), hms(T1), hms(T1g)],
        ['Tiempo (h)', f(T0/3600, 2), f(T1/3600, 2), f(T1g/3600, 2)],
        ['Diferencia respecto al caso sin viento (min)', '--', f((T1-T0)/60, 1), f((T1g-T0)/60, 1)]]
write('tab_enr_comp', tabular(['', 'Sin viento', 'Con viento, $t=d/\\mathrm{TAS}$', 'Con viento, $t=d/\\mathrm{GS}$'], 'lrrr', rows,
    'Comparación de los tiempos de la fase en-ruta (valores finales de las tablas \\ref{tab:enr0} y \\ref{tab:enr1}). $\\sum d$ suma las distancias desde la posición real al fijo planificado; $\\sum \\mathrm{GS}\\cdot t$ es lo que el avión recorre sobre el suelo en el tiempo de cada criterio (con $t=d/\\mathrm{GS}$ coincide con $\\sum d$). El caso sin viento incluye el viraje de paso de LASPO; los casos con viento vuelan de fijo a fijo, cuya distancia planificada es ' + f(num(ex[-1]['D_plan_NM']), 2) + '~NM.', 'tab:enrcomp', font=r'\footnotesize'))

# ---------------------------------------------------------------- procedimientos
NO_LIMIT = {'alt_min': 0, 'alt_max': 40000, 'ias_max': 350}   # valores «sin límite» de las tablas Excel
NO_LIMIT_TXT = '-- = sin límite en la carta (en el Excel, 0 ft, 40\\,000 ft o 350 kt)'

APP_SLOPE_TXT = ('Pend.: pendiente entre la altitud mínima de la carta del fijo y la del fijo anterior que la tiene, sobre la distancia '
                 'volada (negativa = descenso; -- sin mínimo en la carta).')

def lim(x, kind):
    return '--' if num(x) == NO_LIMIT[kind] else i0(x)

def slope_col(tab): return next(k for k in tab[0] if k.startswith('Pendiente'))

def proc_table(name, label, caption, distcol, drop=None):
    rows = []
    tab = rd(name); scol = slope_col(tab)
    for r in group_turns(tab, drop):
        row = [r['Número'], r['Nombre'], f(r['Latitud (°)'], 4), f(r['Longitud (°)'], 4), lim(r['Altitud mínima (ft)'], 'alt_min'),
               lim(r['Altitud máxima (ft)'], 'alt_max'), lim(r['IAS máxima (kt)'], 'ias_max'), f(r['Derrota (°)'], 1), f(r['Distancia (NM)'], 2), f(r[distcol], 2),
               f(r[scol], 2) if r[scol] else '--']
        row.append(r.get('tex') or tex(es(MIDPOINT.sub(r'; punto medio, $\\Delta$~=~\1°', r['Descripción']))))
        rows.append(row)
    dlabel = r'\makecell{$D_{\mathrm{rest}}$\\(NM)}' if 'restante' in distcol else r'\makecell{$D$\\(NM)}'
    cols = ['N.º', 'Fijo', 'Lat (°)', 'Lon (°)', r'\makecell{Alt mín\\(ft)}', r'\makecell{Alt máx\\(ft)}', r'\makecell{IAS máx\\(kt)}',
            r'\makecell{Derrota\\(°)}', r'\makecell{$d$\\(NM)}', dlabel, r'\makecell{Pend.\\(\%)}', 'Descripción (carta)']
    al = 'rlrrrrrrrrr' + r'>{\raggedright\arraybackslash}p{3.6cm}'
    return longtable(cols, al, rows, caption, label, sep='2.2pt')

def arc_run(table, prefix):
    """('PRIMERO--ÚLTIMO', paso en grados) de los puntos prefijo+n, paso = cambio de derrota entre dos de sus tramos."""
    p = [r for r in rd(table) if re.fullmatch(prefix + r'\d+', r['Nombre'])]
    return p[0]['Nombre'] + '--' + p[-1]['Nombre'], f(abs(num(p[-1]['Derrota (°)']) - num(p[-2]['Derrota (°)'])), 0)
ARC_TXT, ARC_STEP = arc_run('APR-RNPY21', 'ARC'); MAT_TXT, MAT_STEP = arc_run('FRUSTRADA-ILS21', 'MAT')

write('tab_sid', proc_table('SID-NANDO3R', 'tab:sid',
    'SID NANDO3R desde el DER 36R (\\texttt{SID-NANDO3R.xlsx}; carta~\\cite[AD~2-LEMD SID~7]{aip_es}). Alt mín: la mayor entre la de la carta y la de la pendiente mínima desde ' + i0(by(rd('SID-NANDO3R'), 'DER36R')['Altitud mínima (ft)']) + ' ft en el DER, limitada a la altitud final de la SID (sección~\\ref{sec:sid}); IAS máx: carta o 250 kt por debajo de 10\\,000 ft; ' + NO_LIMIT_TXT + '. $D$: distancia acumulada desde el DER; Pend.: pendiente mínima del tramo deducida de las altitudes mínimas; ' + FLYBY_TXT + '.',
    'Distancia total (NM)'))
write('tab_llegada', proc_table('LLEGADA-AMMOS1B', 'tab:llegada',
    'STAR AMMOS1B de ZUKKO a TADOV (\\texttt{LLEGADA-AMMOS1B.xlsx}; carta~\\cite[\\cSTAR]{aip_il}). $D_{\\mathrm{rest}}$: distancia restante hasta THR 21 por la ILS 21 desde TADOV. ' + NO_LIMIT_TXT + '; ' + FLYBY_TXT + '. ' + APP_SLOPE_TXT,
    'Distancia restante a THR21 (NM)'))
write('tab_ils', proc_table('APR-ILS21', 'tab:ils',
    'Aproximación de precisión ILS RWY 21 desde TADOV (\\texttt{APR-ILS21.xlsx}; carta~\\cite[\\cILS]{aip_il}). La fila TADOV repite la última de la tabla~\\ref{tab:llegada}; ' + FLYBY_TXT + '. ' + APP_SLOPE_TXT + ' THR21: senda de planeo de la carta (GP 3°). ' + NO_LIMIT_TXT + '.', 'Distancia restante a THR21 (NM)'))
write('tab_rnp', proc_table('APR-RNPY21', 'tab:rnp',
    'Aproximación de no precisión RNP Y RWY 21 desde TADOV (\\texttt{APR-RNPY21.xlsx}; carta~\\cite[\\cRNP]{aip_il}). ' + ARC_TXT + ' son puntos auxiliares del arco RF BG217--BG216 (centro BG999, radio 2,55 NM, paso ' + ARC_STEP + '°, con su marcación desde BG999); ' + FLYBY_TXT + '. ' + APP_SLOPE_TXT + ' THR21: VPA de la carta (3,0°). ' + NO_LIMIT_TXT + '.',
    'Distancia restante a THR21 (NM)'))
MIS = {r['Nombre']: r for r in rd('FRUSTRADA-ILS21')}
MIS_CAPTION = ('Aproximación frustrada ILS RWY 21 (\\texttt{FRUSTRADA-ILS21.xlsx}; carta~\\cite[\\cILS]{aip_il}), común a la RNP Y 21. '
    'Límites de IAS de la codificación ILS, sin velocidad en el CA; por la RNP~Y, $-$190~kt desde el MAPt (texto). '
    '$D$: distancia acumulada desde THR21. Los auxiliares ' + MAT_TXT + ' del viraje (cada ' + MAT_STEP + '°) solo figuran en el Excel; '
    'la $d$ de MATEND es la longitud del arco desde CA1000. GEMDA: «@5\\,000» de la carta. '
    'Pend.: pendiente mínima del tramo deducida de las altitudes mínimas. ' + NO_LIMIT_TXT + '.')
write('tab_frustrada', proc_table('FRUSTRADA-ILS21', 'tab:frustrada',
    MIS_CAPTION, 'Distancia total desde THR21 (NM)', drop=re.compile(r'MAT\d+')))

vir =[(label, t) for key, label in PHASES for t in rd('VIRAJES-' + key)]
rows = [[label, t['Fijo'], f(abs(num(t['Cambio de derrota (°)'])), 1) + (' der.' if num(t['Cambio de derrota (°)']) > 0 else ' izq.'),
         lim(t['IAS máxima (kt)'], 'ias_max'), i0(t['TAS (kt)']), f(t['Radio (NM)'], 2),
         f(t['Anticipación (NM)'], 2), t['Puntos auxiliares'], f(t['Ahorro (NM)'], 2)] for label, t in vir]
write('tab_virajes', tabular(['Fase', 'Fijo', r'$\Delta$ derrota (°)', r'\makecell{IAS máx\\(kt)}', r'\makecell{TAS\\(kt)}',
    r'\makecell{$r$\\(NM)}', r'\makecell{Anticipación\\$r\tan(\Delta/2)$ (NM)}', r'\makecell{Puntos\\aux.}', r'\makecell{Ahorro\\(NM)}'],
    'llrrrrrrr', rows,
    'Virajes de paso modelados (\\texttt{VIRAJES-*.xlsx}). IAS máx: límite de la tabla del fijo (-- = sin límite: se vuela la IAS de ascenso o descenso de la APD; en-ruta, TAS de crucero). TAS a la altitud mínima de la tabla (ISA); $r = \\mathrm{TAS}^2/(g\\tan\\phi)$, con la inclinación lateral $\\phi$ de la sección~\\ref{sec:flyby}; puntos aux.: FIJO$-k$ y FIJO$+k$, tangentes incluidas; ahorro: $2r\\tan(\\Delta/2) - r\\Delta$ frente al vértice. HADAS, de la ILS, figura en \\texttt{VIRAJES-LLEGADA.xlsx}.',
    'tab:virajes'))
fby = [t for _, t in vir]
big = max(fby, key=lambda t: abs(num(t['Cambio de derrota (°)'])))
turn = lambda name: next(t for t in fby if t['Fijo'] == name)
N.update(fbN=len(fby), fbSaved=f(sum(num(t['Ahorro (NM)']) for t in fby), 1), fbAux=sum(int(t['Puntos auxiliares']) for t in fby),
         fbBigFix=big['Fijo'], fbBigD=f(abs(num(big['Cambio de derrota (°)'])), 0), fbBigR=f(big['Radio (NM)'], 2),
         fbBigA=f(big['Anticipación (NM)'], 2), fbBigTAS=i0(big['TAS (kt)']), fbBigSaved=f(big['Ahorro (NM)'], 2),
         fbVatatD=f(abs(num(turn('VATAT')['Cambio de derrota (°)'])), 0), fbVatatIAS=i0(turn('VATAT')['IAS máxima (kt)']),
         fbHadasD=f(abs(num(turn('HADAS')['Cambio de derrota (°)'])), 0), fbHadasIAS=i0(turn('HADAS')['IAS máxima (kt)']))

sid = rd('SID-NANDO3R'); arr = rd('LLEGADA-AMMOS1B'); ils = rd('APR-ILS21'); rnp = rd('APR-RNPY21')

def chart_ll(r):
    """Posición de carta del fijo (radianes): la de su descripción si se ha sustituido por un viraje de paso."""
    m = CHART_FIX.search(r['Descripción'])
    la, lo = (m.group(1), m.group(2)) if m else (r['Latitud (°)'], r['Longitud (°)'])
    return math.radians(num(la)), math.radians(num(lo))

def vertex_nm(tab, names):
    """Distancias (NM) entre las posiciones de carta de los fijos consecutivos de names (sin virajes de paso)."""
    p = [chart_ll(by(tab, n)) for n in names]
    return [sep_m(a, b) / NM_M for a, b in zip(p, p[1:])]

AMMOS1B = [r['Nombre'] for r in arr if not aux(r)]
AMMOS1A = [n for n in AMMOS1B if n not in ('BAGAG', 'PITAT')]   # STAR 21-26: la AMMOS1A va de VETEK a DIVLA
ILS_FIXES = [r['Nombre'] for r in ils if not aux(r)]
RNP_STRAIGHT = ['TADOV', 'VATAT', 'NAMIM', 'BG217']   # tramos rectos antes del arco RF
vtx = lambda L: '; '.join(f(x, 2) for x in L)
N.update(arrVtx=vtx(vertex_nm(arr, AMMOS1B)), ilsVtx=vtx(vertex_nm(ils, ILS_FIXES)),
         rnpVtx=vtx(vertex_nm(rnp, RNP_STRAIGHT)), ammosIALen=f(sum(vertex_nm(arr, AMMOS1A)), 1),
         ammosIBLen=f(sum(vertex_nm(arr, AMMOS1B)), 1))
mis = MIS
N.update(misCAtrk=f(mis['CA1000']['Derrota (°)'], 1), misCAdist=f(mis['CA1000']['Distancia (NM)'], 2),
         misTurn=f(num(mis['MATEND']['Distancia total desde THR21 (NM)']) - num(mis['CA1000']['Distancia total desde THR21 (NM)']), 2),
         misDF=f(mis['GEMDA']['Distancia (NM)'], 2))
MIS_CA_TRUE_CHART_DEG = 208.9   # CA de la frustrada, «204 (208.9)»: IAC-21ILS-4 e IAC 21RNPY-3, pág. 2
ca_off_nm = num(mis['CA1000']['Distancia (NM)']) * abs(math.sin(math.radians(MIS_CA_TRUE_CHART_DEG - num(mis['CA1000']['Derrota (°)']))))
N.update(misCAtrkChart=f(MIS_CA_TRUE_CHART_DEG, 1), misCAoffM=i0(ca_off_nm * NM_M), misCAoff=f(ca_off_nm, 2))
N.update(sidDist=f(sid[-1]['Distancia total (NM)'], 1), sidN=sum(not aux(r) for r in sid), sidCA=f(by(sid, 'CA2500')['Distancia (NM)'], 2),
         sidMDVIIIIIIValt=i0(by(sid, 'MD824')['Altitud mínima (ft)']), sidMDOIVVIIalt=i0(by(sid, 'MD047')['Altitud mínima (ft)']),
         sidMDOIVVIIIalt=i0(by(sid, 'MD048')['Altitud mínima (ft)']), sidMDOIVIXalt=i0(by(sid, 'MD049')['Altitud mínima (ft)']),
         sidMDVIIIIIIVD=f(by(sid, 'MD824')['Distancia total (NM)'], 1), sidDERmin=i0(by(sid, 'DER36R')['Altitud mínima (ft)']),
         sidMDIXXIIalt=i0(by(sid, 'MD922')['Altitud mínima (ft)']), sidNANDOalt=i0(by(sid, 'NANDO')['Altitud mínima (ft)']),
         arrDist=f(num(arr[0]['Distancia restante a THR21 (NM)']) - num(arr[-1]['Distancia restante a THR21 (NM)']), 1),
         arrTotal=f(arr[0]['Distancia restante a THR21 (NM)'], 1), arrTadovRest=f(arr[-1]['Distancia restante a THR21 (NM)'], 1),
         misDist=f(rd('FRUSTRADA-ILS21')[-1]['Distancia total desde THR21 (NM)'], 1),
         ilsN=len(ils), rnpN=len(rnp), rnpDist=f(rnp[0]['Distancia restante a THR21 (NM)'], 1),
         rnpArc=f(num(by(rnp, 'BG217')['Distancia restante a THR21 (NM)']) - num(by(rnp, 'BG216')['Distancia restante a THR21 (NM)']), 2),
         rnpArcN=sum(1 for r in rnp if re.fullmatch(r'ARC\d+', r['Nombre'])), rnpArcRun=ARC_TXT, rnpArcStep=ARC_STEP,
         misTurnRun=MAT_TXT, misTurnStep=MAT_STEP,
         ilsFapLeg=f(by(ils, 'BG074')['Distancia (NM)'], 2), ilsFinal=f(by(ils, 'THR21')['Distancia (NM)'], 2), rnpFinal=f(rnp[-1]['Distancia (NM)'], 2),
         ilsGPdeg=f(math.degrees(math.atan((num(by(ils, 'BG074')['Altitud mínima (ft)']) - num(by(ils, 'THR21')['Altitud mínima (ft)'])) * FT_M
                                           / (num(by(ils, 'THR21')['Distancia (NM)']) * NM_M))), 2))
cap = next(r for r in sid if re.fullmatch(r'A\d+', r['Nombre']))   # donde la pendiente alcanza la altitud final
N.update(sidCap=i0(cap['Altitud mínima (ft)']), sidCapD=f(cap['Distancia total (NM)'], 1), sidCapName=cap['Nombre'])
MIS_D = 'Distancia total desde THR21 (NM)'; MIS_SLOPE = slope_col(rd('FRUSTRADA-ILS21'))
thr_ft = num(mis['THR21']['Altitud mínima (ft)']); gemda_ft = num(mis['GEMDA']['Distancia total desde THR21 (NM)']) * NM_M / FT_M
N.update(misGemdaGrad=i0(thr_ft + num(mis['CA1000'][MIS_SLOPE]) / 100 * gemda_ft),
         misGemdaAvg=f(100 * (num(mis['GEMDA']['Altitud mínima (ft)']) - thr_ft) / gemda_ft, 1),
         misDFslope=f(mis['GEMDA'][MIS_SLOPE], 1))
RNP_SLOPE = slope_col(rnp); ILS_SLOPE = slope_col(ils)
N.update(rnpFinalDeg=f(math.degrees(math.atan((num(by(rnp, 'BG216')['Altitud mínima (ft)']) - num(rnp[-1]['Altitud mínima (ft)'])) * FT_M
                                             / (num(rnp[-1]['Distancia (NM)']) * NM_M))), 2),
         ilsFinalSlope=f(-num(by(ils, 'THR21')[ILS_SLOPE]), 2), rnpFinalSlope=f(-num(rnp[-1][RNP_SLOPE]), 2))
steep = min((r for r in rnp[:-1] if r[RNP_SLOPE]), key=lambda r: num(r[RNP_SLOPE]))
N.update(rnpMaxDesc=f(-num(steep[RNP_SLOPE]), 2), rnpMaxDescFix=steep['Nombre'])
route = sid + e0[1:] + arr[1:] + ils[1:]   # los fijos de enlace (NANDO, ZUKKO, TADOV) una sola vez
N.update(routeFixes=sum(not aux(r) for r in route), routeAux=sum(aux(r) for r in route), routePts=len(route))

def turn_at(a, b):
    """Cambio de derrota (°) entre el tramo que llega a la fila a y el que sale hacia la fila b."""
    return f(abs((num(b['Derrota (°)']) - num(a['Derrota (°)']) + 180) % 360 - 180), 1)
N.update(jNando=turn_at(sid[-1], e0[1]), jZukko=turn_at(e0[-1], arr[1]), jTadov=turn_at(arr[-1], ils[1]),
         jTadovRnp=turn_at(arr[-1], rnp[1]))

# ---------------------------------------------------------------- vertical
tr = rd('VERTICAL-tramos')
rows = [[tex(r['Tramo']), r['Tipo'], tex(es(r['Subtipo'])), tex(es(r['Variables conocidas'])), tex(es(r['Incógnitas'])),
         tex(es(r['Configuración'])), tex(es(r['Descripción']))] for r in tr]
write('tab_vert_def', longtable(['Tramo', 'Tipo', 'Subtipo', 'Conocidas', 'Incógnitas', 'Config.', 'Descripción'],
    'll' + ''.join(r'>{\raggedright\arraybackslash}p{%s}' % w for w in ('1.9cm', '2.9cm', '2.2cm', '1.9cm', '5.0cm')), rows,
    'Definición de los tramos del perfil vertical (\\texttt{VERTICAL-tramos.xlsx}): tipo (SPD/PTH), segundo grado de libertad (subtipo), variables conocidas e incógnitas y configuración aerodinámica BADA~\\cite{bada_manual}.',
    'tab:vdef'))

IDLE = 'Tr de ralentí de la configuración (%)'
NOTE_MARKS = (r'\dagger', r'\ddagger', r'\S')   # no letters: leg names end in a, b
VNUM_COLS = ['Tramo', '$h_f$ (ft)', r'\makecell{IAS$_f$\\(kt)}', r'\makecell{TAS$_f$\\(kt)}', '$M_f$', 'VS (fpm)', 'FPA (°)', '$T_r$ (\\%)',
             r'\makecell{$T_{r,\mathrm{ral}}$\\(\%)}', '$d$ (NM)', '$t$ (min)', 'Comb. (kg)', '$m_f$ (kg)']
VNUM_ALIGN = r'lrrr@{\hspace{4\tabcolsep}}rrrrrrrrr'

NOTE_NUMBER = {}   # shared by every table: one mark, one meaning

def vnum_rows(legs):
    """Filas de la tabla de parámetros por tramo y pie con las notas de los tramos marcados."""
    rows = []; notes = {}
    for r in legs:
        nota = r['Nota'].strip(); mark = ''
        if nota:
            notes[nota] = NOTE_NUMBER.setdefault(nota, len(NOTE_NUMBER) + 1); mark = r'$^{%s}$' % NOTE_MARKS[notes[nota]-1]
        rows.append([tex(r['Tramo']) + mark, i0(r['Altitud final (ft)']), i0(r['IAS final (kt)']), i0(r['TAS final (kt)']), f(r['Mach final'], 3),
                     i0(r['Velocidad vertical media (ft/min)']), f(r['Ángulo de trayectoria (°)'], 2), f(r['Tr medio (%)'], 1), f(r[IDLE], 1),
                     f(r['Distancia (NM)'], 1), f(r['Tiempo (min)'], 1), i0(r['Combustible (kg)']), i0(r['Masa final (kg)'])])
    return rows, ' '.join(r'$^{%s}$\,%s.' % (NOTE_MARKS[v-1], tex(es(k))) for k, v in notes.items())

rows, foot = vnum_rows(tr)
write('tab_vert_num', longtable(VNUM_COLS, VNUM_ALIGN, rows,
    'Parámetros de cada tramo (\\texttt{VERTICAL-tramos.xlsx}): altitud, IAS, TAS y Mach al final del tramo (los valores iniciales son los finales del tramo anterior; C1 parte de %s~ft, %s~kt IAS y %s~kt TAS), velocidad vertical media, ángulo de trayectoria medio, empuje relativo medio $T_r=T/T_{\\max}$ (en los PTH, el requerido), empuje de descenso BADA (ralentí) de la configuración $T_{r,\\mathrm{ral}}$ (C$_{Tdes,high}$ por encima de $h_{des}$; debajo, C$_{Tdes,low}$ en limpio y con flaps de despegue, C$_{Tdes,app}$ en aproximación y C$_{Tdes,ld}$ en aterrizaje; tabla~\\ref{tab:bada}), distancia, duración, combustible y masa final. ' % (i0(tr[0]['Altitud inicial (ft)']), i0(tr[0]['IAS inicial (kt)']), i0(tr[0]['TAS inicial (kt)'])) + foot,
    'tab:vnum'))

def leg(n): return next(r for r in tr if r['Tramo'] == n)
clb = [r for r in tr if r['Tramo'].startswith('C')]; cru = [r for r in tr if r['Tramo'].startswith('K')]
des = [r for r in tr if r['Tramo'].startswith('D')]   # como build_profile: K3 (vuelo nivelado) es crucero
toc = num(clb[-1]['Distancia final (NM)']); tod = num(cru[-1]['Distancia final (NM)'])
fuel = lambda L: sum(num(r['Combustible (kg)']) for r in L); tmin = lambda L: sum(num(r['Tiempo (min)']) for r in L)
N.update(vTOC=f(toc, 1), vTOD=f(tod, 1), vNlegs=len(tr), vNclb=len(clb), vNcru=len(cru), vNdes=len(des),
         vFuelClb=i0(fuel(clb)), vFuelCru=i0(fuel(cru)), vFuelDes=i0(fuel(des)), vFuelTot=i0(fuel(tr)),
         vTime=hms(tmin(tr)*60), vTimeh=f(tmin(tr)/60, 2), vTclb=f(tmin(clb), 1), vTdes=f(tmin(des), 1),
         vMldg=i0(tr[-1]['Masa final (kg)']), vMtoc=i0(clb[-1]['Masa final (kg)']), vMtod=i0(cru[-1]['Masa final (kg)']),
         vMcruMed=i0((num(clb[-1]['Masa final (kg)']) + num(cru[-1]['Masa final (kg)']))/2),
         vHcru=i0(leg('K2')['Altitud final (ft)']), vMcru=f(leg('K2')['Mach final'], 3), vIAScru=i0(leg('K2')['IAS final (kt)']), vTAScru=i0(leg('K2')['TAS final (kt)']),
         vHcrossClb=i0(leg('C4')['Altitud final (ft)']), vHcrossDes=i0(leg('D4.1')['Altitud final (ft)']),
         vVIIpIIO=i0(leg('C1')['IAS inicial (kt)']), vVref=i0(leg('D1')['IAS final (kt)']), vVfap=i0(leg('D2.8')['IAS final (kt)']),
         vTrKIIini=f(leg('K2')['Tr máximo (%)'], 1), vTrKIIfin=f(leg('K2')['Tr mínimo (%)'], 1), vTrCII=f(leg('C2')['Tr medio (%)'], 1),
         vTrCIVmax=f(leg('C4')['Tr máximo (%)'], 1), vTrIdle=f(leg('D4.1')['Tr medio (%)'], 2),
         vTrDIII=f(leg('D3')['Tr medio (%)'], 1), vTrDIVIII=f(leg('D4.3')['Tr medio (%)'], 1),
         vVSCI=i0(leg('C1')['Velocidad vertical media (ft/min)']), vVSDIVI=i0(leg('D4.1')['Velocidad vertical media (ft/min)']), vVSDIVII=i0(leg('D4.2')['Velocidad vertical media (ft/min)']), vFPADIVII=f(leg('D4.2')['Ángulo de trayectoria (°)'], 2),
         vFPADI=f(leg('D1')['Ángulo de trayectoria (°)'], 2), vFPADIII=f(leg('D3')['Ángulo de trayectoria (°)'], 2), vFPADIVIII=f(leg('D4.3')['Ángulo de trayectoria (°)'], 2), vDIVIIIlen=f(leg('D4.3')['Distancia (NM)'], 1),
         vMDVIIIIIIVh=i0(leg('C3.4')['Altitud final (ft)']), vMDOIVVIIIh=i0(leg('C3.2')['Altitud final (ft)']), vCruiseLen=f(num(leg('K2')['Distancia (NM)']), 1),
         vDIVIlen=f(leg('D4.1')['Distancia (NM)'], 1), vDIVIIlen=f(leg('D4.2')['Distancia (NM)'], 1), vKIlen=f(leg('K1')['Distancia (NM)'], 1), vKIIIlen=f(leg('K3')['Distancia (NM)'], 1),
         vCIbot=i0(leg('C1')['Altitud inicial (ft)']), vCItop=i0(leg('C1')['Altitud final (ft)']), vCIItop=i0(leg('C2')['Altitud final (ft)']), vCIIIVh=i0(leg('C3.5')['Altitud final (ft)']),
         vDIIIlen=f(leg('D3')['Distancia (NM)'], 1),
         vTotalD=f(tr[-1]['Distancia final (NM)'], 1),vDesLen=f(num(tr[-1]['Distancia final (NM)']) - tod, 1))
FPA = 'Ángulo de trayectoria (°)'; TRM = 'Tr medio (%)'; DIST = 'Distancia (NM)'
slope = lambda r: f(100*math.tan(math.radians(-num(r[FPA]))), 1)
N.update(vFPAAmmos=f(leg('D2.1')[FPA], 2), vTrAmmos=f(leg('D2.1')[TRM], 1), vFPAVetek=f(leg('D2.2')[FPA], 2), vTrVetek=f(leg('D2.2')[TRM], 1),
         vTrBagag=f(leg('D2.3')[TRM], 1), vLenBagag=f(leg('D2.3')[DIST], 1), vFPATadov=f(leg('D2.4')[FPA], 2), vTrTadov=f(leg('D2.4')[TRM], 1),
         vSlopeTadov=slope(leg('D2.4')), vLenTadov=f(leg('D2.4')[DIST], 1), vFPABetyo=f(leg('D2.5')[FPA], 2), vTrBetyo=f(leg('D2.5')[TRM], 1),
         vSlopeBetyo=slope(leg('D2.5')), vSlopeFlap=slope(leg('D2.6')),
         vTrGalga=f(leg('D2.7')[TRM], 1), vLenGalga=f(leg('D2.7')[DIST], 1), vTrFap=f(leg('D2.8')[TRM], 1), vLenFap=f(leg('D2.8')[DIST], 1))
TRMIN = 'Tr mínimo (%)'
N.update(vIdleHigh=f(leg('D4.3')[IDLE], 2), vTrDIVIIImin=f(leg('D4.3')[TRMIN], 2),
         vDIVIIIdef=f(num(leg('D4.3')[IDLE]) - num(leg('D4.3')[TRMIN]), 2))
N.update(vIdleLow=f(leg('D2.4')[IDLE], 2),vIdleApp=f(leg('D2.6')[IDLE], 2), vIdleLd=f(leg('D1')[IDLE], 2),
         vTrDI=f(leg('D1')[TRM], 1), vDIdef=f(num(leg('D1')[IDLE]) - num(leg('D1')[TRM]), 1),
         vNbelow=sum(1 for r in tr if r['Nota'].strip()), vBelow=', '.join(r['Tramo'] for r in tr if r['Nota'].strip()))

# rama RNP Y 21 desde TADOV
ty = rd('VERTICAL-RNPY21-tramos')
def legY(n): return next(r for r in ty if r['Tramo'] == n)
rows, foot = vnum_rows(ty)
write('tab_rnp_vnum', longtable(VNUM_COLS, VNUM_ALIGN, rows,
    'Parámetros de los tramos de la rama RNP~Y desde TADOV (\\texttt{VERTICAL-RNPY21-tramos.xlsx}), con las mismas columnas que la tabla~\\ref{tab:vnum}; el perfil hasta TADOV es el de esa tabla (Y2.5 parte de %s~ft y %s~kt IAS). ' % (i0(ty[0]['Altitud inicial (ft)']), i0(ty[0]['IAS inicial (kt)'])) + foot,
    'tab:rnpvnum'))
tadov_d = num(ty[0]['Distancia inicial (NM)']); BRANCH_TOL_NM = 0.01   # como main_vertical
ilsT = [r for r in tr if num(r['Distancia inicial (NM)']) >= tadov_d - BRANCH_TOL_NM]
fuelY = fuel(tr) - fuel(ilsT) + fuel(ty); tY = tmin(tr) - tmin(ilsT) + tmin(ty)
dsum = lambda L: sum(num(r[DIST]) for r in L)
rows = [['Distancia TADOV--THR21 (NM)', f(dsum(ilsT), 1), f(dsum(ty), 1)],
        ['Tramos', '%s a %s' % (ilsT[0]['Tramo'], ilsT[-1]['Tramo']), '%s a %s' % (ty[0]['Tramo'], ty[-1]['Tramo'])],
        ['Tiempo TADOV--THR21 (min)', f(tmin(ilsT), 1), f(tmin(ty), 1)],
        ['Combustible TADOV--THR21 (kg)', i0(fuel(ilsT)), i0(fuel(ty))],
        ['Combustible DER--THR21 (kg)', i0(fuel(tr)), i0(fuelY)],
        ['Tiempo DER--THR21', hms(tmin(tr)*60), hms(tY*60)],
        ['Masa de aterrizaje (kg)', i0(tr[-1]['Masa final (kg)']), i0(ty[-1]['Masa final (kg)'])]]
write('tab_ramas', tabular(['', 'ILS 21', 'RNP Y 21'], 'lrr', rows,
    'Comparación de las dos ramas de aproximación desde TADOV (\\texttt{VERTICAL-tramos.xlsx} y \\texttt{VERTICAL-RNPY21-tramos.xlsx}); hasta TADOV el perfil es el mismo.',
    'tab:ramas', pos='!htbp'))
cy = rd('VERTICAL-RNPY21-comprobacion')
fy = lambda n: next(r for r in cy if r['Fijo'] == n)
N.update(yN=len(ty), yLegs=', '.join(r['Tramo'] for r in ty), yDist=f(dsum(ty), 1), yTime=f(tmin(ty), 1), yFuel=i0(fuel(ty)),
         ilsTDist=f(dsum(ilsT), 1), ilsTTime=f(tmin(ilsT), 1), ilsTFuel=i0(fuel(ilsT)), yFuelTot=i0(fuelY), yTimeTot=hms(tY*60),
         yDiffFuel=i0(fuel(ilsT) - fuel(ty)), yMldg=i0(ty[-1]['Masa final (kg)']),
         yFPAVatat=f(legY('Y2.5')[FPA], 2), yTrVatat=f(legY('Y2.5')[TRM], 1), yIASVatat=i0(legY('Y2.5')['IAS final (kt)']),
         yIASVatatIn=i0(legY('Y2.5')['IAS inicial (kt)']), yFPAFlap=f(legY('Y2.6')[FPA], 2), yTrFlap=f(legY('Y2.6')[TRM], 1), yFPABg=f(legY('Y2.7')[FPA], 2), yTrBg=f(legY('Y2.7')[TRM], 1),
         yTrArc=f(legY('Y2.8')[TRM], 1), yArcLen=f(legY('Y2.8')[DIST], 2), yArcFrom=i0(legY('Y2.8')['IAS inicial (kt)']),
         yFPAFin=f(legY('Y1')[FPA], 1), yTrFin=f(legY('Y1')[TRM], 1), yThrH=i0(legY('Y1')['Altitud final (ft)']),
         yThrMin=i0(fy('THR21')['Altitud mínima (ft)']), yFafH=i0(legY('Y1')['Altitud inicial (ft)']),
         yNbelow=sum(1 for r in ty if r['Nota'].strip()), yBelow=', '.join(r['Tramo'] for r in ty if r['Nota'].strip()),
         yChkN=len(cy), yChkOK=sum(1 for r in cy if r['Cumple'] == 'Sí'))

BELOW_IDLE_MEASURE = {   # KeyError if a new leg falls below idle: it needs its own measure
    'D4.3': r'Uso ligero de aerofrenos. Sobre $h_{des}$ el ralentí limpio es C$_{Tdes,high}$ (' + N['vIdleHigh'] + r'\,\%) y $T_r$ baja hasta ' + N['vTrDIVIIImin'] + r'\,\%, ' + N['vDIVIIIdef'] + r' puntos menos. PIKOG (FL205, límite inferior de NICFRA) es un mínimo y ZUKKO ($-$13\,000) un máximo: el gradiente no se puede suavizar sin incumplir uno de los dos.',
    'D2.6': r'Ninguna. BETYO y HADAS son mínimos de la carta y el tramo, el más pronunciado del descenso, decelera de la VFE de flap~15 a la IAS máxima de HADAS. $T_r$ queda por encima del ralentí limpio; C$_{Tdes,app}$ es el empuje con que BADA calibra una senda de 3°~\cite[§6.4.6]{bada_manual}, no un ralentí.',
    'D1': r'Ninguna: la senda ILS de 3° es fija y en la final estabilizada no se usan aerofrenos. C$_{Tdes,ld}$ es el empuje con que BADA calibra una senda de 3°~\cite[§6.4.6]{bada_manual}, no un ralentí; la diferencia está dentro de ese calibrado.',
    'Y2.6': r'Ninguna, como en D2.6: VATAT y NAMIM son mínimos de la carta y entre ellos se decelera de la VFE de flap~15 a la IAS máxima de NAMIM.',
    'Y2.7': r'Ninguna: senda NAMIM--BG217 entre dos mínimos de la carta, con flap~15 y tren arriba; $T_r$ por encima del ralentí limpio.',
    'Y2.8': r'Ninguna: tramo nivelado del arco RF en que se baja el tren y se decelera hasta $V_{app}$; C$_{Tdes,app}$ no es un ralentí (D2.6).',
    'Y1': r'Ninguna, como en D1: senda de la carta (VPA) hasta el umbral.'}
CLEAN_CONFIGS = ('crucero', 'descenso', 'flap 5')   # their ralentí column is the clean idle at the altitude
clean_idle = lambda r: num(r[IDLE]) if r['Configuración'] in CLEAN_CONFIGS else num(leg('D2.4')[IDLE])
brakes = [r['Tramo'] for r in tr + ty if 'aerofrenos' in r['Nota']]
assert brakes == [r['Tramo'] for r in tr + ty if r['Tipo'] == 'PTH' and num(r[TRMIN]) < clean_idle(r)], 'speed-brake note off the rule'
assert brakes == ['D4.3'],'speed brakes in %s: texts on D4.3 (tab_ralenti, sec:aerofrenos)' % brakes
rows = [[tex(r['Tramo']), tex(es(r['Configuración'])), f(r[TRM], 1), f(r[IDLE], 1), BELOW_IDLE_MEASURE[r['Tramo']]]
        for r in tr + ty if r['Nota'].strip()]
write('tab_ralenti', tabular(['Tramo', 'Config.', r'\makecell{$T_r$ req.\\(\%)}', r'\makecell{Ralentí\\(\%)}', 'Medida y justificación'],
    r'llrr>{\raggedright\arraybackslash}p{9.6cm}', rows,
    'Tramos PTH con $T_r$ requerido por debajo del empuje de descenso BADA de su configuración (C$_{Tdes,low}$ o C$_{Tdes,high}$ en limpio y con flap 5, C$_{Tdes,app}$ con flap 15, con o sin tren, C$_{Tdes,ld}$ con flap 30). ' + r'Criterio de aerofrenos (sección~\ref{sec:aerofrenos}): $T_r$ por debajo del ralentí limpio a la altitud del tramo, C$_{Tdes,high}$ = ' + N['vIdleHigh'] + r'\,\% sobre $h_{des}$ y C$_{Tdes,low}$ = ' + N['vIdleLow'] + r'\,\% debajo; solo D4.3 lo cumple y necesita un uso ligero de aerofrenos. ' +'Tramos D de la ILS (\\texttt{VERTICAL-tramos.xlsx}, tabla~\\ref{tab:vnum}) e Y de la RNP~Y (\\texttt{VERTICAL-RNPY21-tramos.xlsx}, tabla~\\ref{tab:rnpvnum}).',
    'tab:ralenti', pos='!htbp'))
fl = leg('D2.6')
N.update(vFlapIAS=i0(leg('D2.5')['IAS final (kt)']), vTrDIIV=f(fl['Tr medio (%)'], 1), vLenDIIV=f(fl['Distancia (NM)'], 1),
         vFPADIIV=f(fl['Ángulo de trayectoria (°)'], 2), vLenBetyo=f(leg('D2.5')[DIST], 1),
         vFlapXVDist=f(num(tr[-1]['Distancia final (NM)']) - num(fl['Distancia inicial (NM)']), 1),
         vApBada=re.search(r'Vmin,CR \+ \d+ = (\d+) kt \(mínima limpia BADA\)', leg('D2.4')['Descripción']).group(1),
         vClean=next(m.group(1) for r in clb for m in [re.search(r'Vmin,CR \+ \d+ = (\d+) kt', r['Descripción'])] if m))

tp = rd('VERTICAL-virajes')
big = max(tp, key=lambda t: abs(num(t['Radio con el perfil (NM)']) - num(t['Radio de la tabla (NM)'])))
N.update(fbProfFix=big['Fijo'], fbProfH=i0(big['Altitud del perfil (ft)']), fbProfTAS=i0(big['TAS del perfil (kt)']),
         fbProfTASzero=i0(big['TAS de la tabla (kt)']), fbProfR=f(big['Radio con el perfil (NM)'], 2), fbProfRzero=f(big['Radio de la tabla (NM)'], 2),
         fbProfD=f(sum(num(t['Cambio de la distancia volada (NM)']) for t in tp), 2),
         fbProfDmax=f(max(abs(num(t['Cambio de la distancia volada (NM)'])) for t in tp), 2), fbProfN=len(tp))

co = rd('VERTICAL-consumo')
rows = [[i0(r['Altitud de crucero (ft)']), r['Velocidad de crucero'], f(r['Mach de crucero'], 3), f(r['TOC (NM)'], 1), f(r['TOD (NM)'], 1), f(r['Distancia de crucero (NM)'], 1),
         f(r['Combustible de ascenso (kg)'], 1), f(r['Combustible de crucero (kg)'], 1), f(r['Combustible de descenso (kg)'], 1), f(r['Combustible total (kg)'], 1), f(r['Tiempo (h)'], 2)] for r in co]
write('tab_consumo', tabular(['$h$ (ft)', 'Vel.', 'Mach', 'TOC (NM)', 'TOD (NM)', 'Crucero (NM)', 'Asc. (kg)', 'Cru. (kg)', 'Des. (kg)', 'Total (kg)', '$t$ (h)'],
    'rlrrrrrrrrr', rows,
    'Consumo y tiempo de vuelo (DER 36R a THR 21) para dos altitudes y dos velocidades de crucero (\\texttt{VERTICAL-consumo.xlsx}), misma masa de referencia de crucero.',
    'tab:consumo', pos='H'))
c = {(i0(r['Altitud de crucero (ft)']), r['Velocidad de crucero']): r for r in co}
h1 = i0(co[0]['Altitud de crucero (ft)']); h2 = i0(co[2]['Altitud de crucero (ft)'])
N.update(cHI=h1, cHII=h2, cMRCI=i0(c[(h1,'MRC')]['Combustible total (kg)']), cLRCI=i0(c[(h1,'LRC')]['Combustible total (kg)']),
         cMRCII=i0(c[(h2,'MRC')]['Combustible total (kg)']), cLRCII=i0(c[(h2,'LRC')]['Combustible total (kg)']),
         cMachLRCI=f(c[(h1,'LRC')]['Mach de crucero'], 3), cMachMRCII=f(c[(h2,'MRC')]['Mach de crucero'], 3), cMachLRCII=f(c[(h2,'LRC')]['Mach de crucero'], 3),
         cTMRCI=f(c[(h1,'MRC')]['Tiempo (h)'], 2), cTLRCI=f(c[(h1,'LRC')]['Tiempo (h)'], 2), cTMRCII=f(c[(h2,'MRC')]['Tiempo (h)'], 2), cTLRCII=f(c[(h2,'LRC')]['Tiempo (h)'], 2),
         cDiffLRCI=i0(num(c[(h1,'LRC')]['Combustible total (kg)']) - num(c[(h1,'MRC')]['Combustible total (kg)'])),
         cDiffH=i0(num(c[(h2,'MRC')]['Combustible total (kg)']) - num(c[(h1,'MRC')]['Combustible total (kg)'])),
         cDiffTLRCI=f((num(c[(h1,'MRC')]['Tiempo (h)']) - num(c[(h1,'LRC')]['Tiempo (h)']))*60, 0),
         cTOCII=f(c[(h2,'MRC')]['TOC (NM)'], 1))

ck = rd('VERTICAL-comprobacion')
LIM_COLS = {'alt_min': 'Altitud mínima (ft)', 'alt_max': 'Altitud máxima (ft)', 'ias_max': 'IAS máxima (kt)'}
def has_limit(r): return any(num(r[c]) != NO_LIMIT[k] for k, c in LIM_COLS.items())
OK = 'Sí'
CHK_COLS = ['Fijo', '$D$ (NM)', '$h$ perfil (ft)', 'IAS perfil (kt)', 'Alt mín (ft)', 'Alt máx (ft)', 'IAS máx (kt)', 'Cumple']
def chk_rows(tab):
    return [[r['Fijo'], f(r['Distancia desde el DER (NM)'], 1), i0(r['Altitud del perfil (ft)']), i0(r['IAS del perfil (kt)']), lim(r['Altitud mínima (ft)'], 'alt_min'), lim(r['Altitud máxima (ft)'], 'alt_max'),
             lim(r['IAS máxima (kt)'], 'ias_max'), ('sí' if r['Cumple'] == OK else r'\textbf{NO}') if has_limit(r) else '--'] for r in tab]
write('tab_comprobacion', longtable(CHK_COLS, 'lrrrrrrc', chk_rows(ck),
    'Comprobación del perfil vertical en los fijos de la ruta (\\texttt{VERTICAL-comprobacion.xlsx}): altitud e IAS interpoladas del perfil frente a los límites del estudio horizontal. ' + NO_LIMIT_TXT + '; en el en-ruta, -- en IAS máx = sin límite de IAS. Límites del en-ruta: sección~\\ref{sec:enr-pendiente}.',
    'tab:chk'))
write('tab_rnp_chk', tabular(CHK_COLS, 'lrrrrrrc', chk_rows(cy),
    'Comprobación de la rama RNP~Y desde TADOV (\\texttt{VERTICAL-RNPY21-comprobacion.xlsx}), como en la tabla~\\ref{tab:chk}; los puntos ' + ARC_TXT + ' del arco RF llevan los límites del arco. ' + NO_LIMIT_TXT + '.',
    'tab:rnpchk', pos='!htbp'))
def fix(n): return next(r for r in ck if r['Fijo'] == n)
nolim, fails = [r['Fijo'] for r in ck if not has_limit(r)], [r['Fijo'] for r in ck if r['Cumple'] != OK]
N.update(chkN=len(ck), chkOK=sum(1 for r in ck if r['Cumple'] == OK), chkNfail=len(fails), chkFail=', '.join(fails),
         chkNlim=len(ck) - len(nolim), chkOKlim=sum(1 for r in ck if r['Cumple'] == OK and has_limit(r)), chkNnolim=len(nolim),
         chkPIKOGmin=i0(fix('PIKOG')['Altitud mínima (ft)']), vTODpikog=f(num(fix('PIKOG')['Distancia desde el DER (NM)']) - tod, 1),
         chkZukkoH=i0(fix('ZUKKO')['Altitud del perfil (ft)']), chkZukkoIAS=i0(fix('ZUKKO')['IAS del perfil (kt)']),
         chkMDVIIIIIIV=i0(fix('MD824')['Altitud del perfil (ft)']), chkMDVIIIIIIVmin=i0(fix('MD824')['Altitud mínima (ft)']),
         chkNANDO=i0(fix('NANDO')['Altitud del perfil (ft)']), chkFENXE=i0(fix('FENXE')['Altitud del perfil (ft)']), chkMABUX=i0(fix('MABUX')['Altitud del perfil (ft)']),
         chkFENXEmin=i0(fix('FENXE')['Altitud mínima (ft)']), chkORVUSmin=i0(fix('ORVUS')['Altitud mínima (ft)']),chkPIKOG=i0(fix('PIKOG')['Altitud del perfil (ft)']),
         chkAcap=i0(fix(cap['Nombre'])['Altitud del perfil (ft)']), chkCAh=i0(fix('CA2500')['Altitud del perfil (ft)']),
         vTODzukko=f(num(fix('ZUKKO')['Distancia desde el DER (NM)']) - tod, 1), vTOCnando=f(toc - num(fix('NANDO')['Distancia desde el DER (NM)']), 0))

sb = rd('simbrief')[0]
N.update(sbBurn=i0(sb['enroute_burn']), sbTOW=i0(sb['est_tow']), sbLDW=i0(sb['est_ldw']), sbTime=hms(num(sb['est_time_enroute'])),
         sbTimeh=f(num(sb['est_time_enroute'])/3600, 2), sbAirac=sb['airac'], sbDist=i0(sb['route_distance']), sbCI=sb['costindex'],
         sbSteps=sb['stepclimb_string'].replace('/', '/\\allowbreak '), sbDiffFuel=i0(fuel(tr) - num(sb['enroute_burn'])),
         sbDiffFuelPct=f(100*(fuel(tr) - num(sb['enroute_burn']))/num(sb['enroute_burn']), 1),
         sbDiffTmin=f(tmin(tr) - num(sb['est_time_enroute'])/60, 0),
         sbDiffLDW=i0(num(tr[-1]['Masa final (kg)']) - num(sb['est_ldw'])), sbMZFW=i0(sb['max_zfw']), sbMTOW=i0(sb['max_tow']),
         sbPax=sb['passengers'], sbMach=f(sb['cruise_mach'], 2), sbTAS=sb['cruise_tas'], sbRoute=tex(sb['route']))

with open(os.path.join(OUT, 'nums.tex'), 'w', encoding='utf-8') as fh:
    for k, v in N.items():
        fh.write(r'\newcommand{\%s}{%s}' % (k, v) + '\n')
print('tablas:', sorted(os.listdir(OUT)))
