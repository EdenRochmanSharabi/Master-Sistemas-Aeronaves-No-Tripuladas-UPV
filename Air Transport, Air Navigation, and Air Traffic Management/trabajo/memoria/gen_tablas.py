#!/usr/bin/env python3
"""Tablas LaTeX (tablas/*.tex) y macros (tablas/nums.tex) a partir de csv/ (volcado de matlab/out/*.xlsx)."""
import csv, math, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); UNIT_TIE = re.compile(r'(\d) (ft|kt|NM|kg|min)\b')
CSV = os.path.join(HERE, 'csv'); OUT = os.path.join(HERE, 'tablas')
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(HERE, 'descripciones_es.csv'), newline='', encoding='utf-8') as fh:
    ES = [(re.compile(r['patron']), r['reemplazo']) for r in csv.DictReader(fh)]

def es(s):
    """Formato LaTeX de los textos MATLAB (pares de descripciones_es.csv, en orden)."""
    for pat, rep in ES: s = pat.sub(rep, s)
    return s
print(time.strftime('%H:%M:%S') + ' [devlog] gen_tablas.es.load pairs=%d' % len(ES), file=sys.stderr)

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
    s = f'{x:,.{nd}f}'.replace(',', '\\,').replace('.', ',')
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
FLYBY_TXT = ('FIJO$-k$ / FIJO$+k$: puntos auxiliares del viraje de paso, cada 5° desde el punto medio del arco, que lleva '
             'el nombre y los límites del fijo (sección~\\ref{sec:flyby})')

# ---------------------------------------------------------------- en-ruta
e0 = rd('enroute-sinviento'); e1 = rd('enroute-conviento'); ex = rd('enroute-viento-extra')
amax = {r['Altitud máxima (ft)'] for r in e0[1:]}; assert len(amax) == 1, 'Alt máx en-ruta no es única'
rows = [[r['Número'], r['Nombre'], f(r['Latitud (°)'], 4), f(r['Longitud (°)'], 4), i0(r['Altitud mínima (ft)']),
         f(r['Derrota (°)'], 1), f(r['Distancia (NM)'], 2), f(r['Distancia total (NM)'], 2),
         i0(r['Dirección del viento (°)']) + '/' + i0(r['Velocidad del viento (kt)']), i0(r['GS (kt)']),
         i0(r['Tiempo total (s)'])] for r in e0]
write('tab_enr_sinviento', longtable(
    ['N.º', 'Fijo', 'Lat (°)', 'Lon (°)', r'\makecell{Alt mín\\(ft)}', r'\makecell{Derrota\\(°)}', r'\makecell{$d$\\(NM)}', r'\makecell{$D$\\(NM)}',
     r'\makecell{Viento\\(°/kt)}', r'\makecell{GS\\(kt)}', r'\makecell{$t$\\(s)}'],
    'rlrrrrrrrrr', rows,
    'Fase en-ruta NANDO--ZUKKO sin viento (\\texttt{enroute-sinviento.xlsx}). Alt mín: límite inferior del tramo que termina en el fijo (\\texttt{matlab/data/enroute\\_limits.csv}); el máximo es %s~ft (FL660) en todos los tramos; -- en NANDO: sin límite en-ruta, porque no termina ningún tramo en-ruta (sus límites son los de la SID, tabla~\\ref{tab:sid}); fuentes AIP de cada límite en la sección~\\ref{sec:enr-pendiente}; $d$: distancia desde el fijo anterior; $D$: acumulada; viento: previsión LIDO en el fijo~\\cite{simbrief} (dirección de procedencia/intensidad); $t$: tiempo acumulado a TAS %s kt (%s en ZUKKO); ' % (i0(amax.pop()), i0(e0[1]['GS (kt)']), hms(num(e0[-1]['Tiempo total (s)']))) + FLYBY_TXT + '; un punto auxiliar lleva el límite del tramo en que está.',
    'tab:enr0'))

rows = []
for k, (r, x) in enumerate(zip(e1, ex)):
    assert r['Nombre'] == x['Nombre']
    leg = (f(x['Rumbo'], 1), f(r['Derrota (°)'], 1), f(x['GS'], 1)) if k else ('--',) * 3   # primer fijo: sin tramo
    rows.append([r['Número'], r['Nombre'], *leg,
                 f(r['Distancia (NM)'], 2), f(r['Distancia total (NM)'], 2), f(x['Desv_NM'], 2),
                 i0(r['Tiempo total (s)']), i0(x['t_dGS_s'])])
write('tab_enr_conviento', longtable(
    ['N.º', 'Fijo', 'Rumbo (°)', 'Derrota real (°)', 'GS (kt)', '$d$ (NM)', '$D$ (NM)', 'Desv. (NM)', '$t_{d/\\mathrm{TAS}}$ (s)', '$t_{d/\\mathrm{GS}}$ (s)'],
    'rlrrrrrrrr', rows,
    'Fase en-ruta con viento (\\texttt{enroute-conviento.xlsx}; el rumbo, la desviación y $t_{d/\\mathrm{GS}}$, calculados por \\texttt{route\\_time\\_wind}, figuran en su hoja «Comparación»). Cada tramo parte de la posición real alcanzada al final del anterior; $d$ es la distancia desde esa posición al siguiente fijo planificado y Desv.\\ la distancia entre la posición real al final del tramo y el fijo. $t_{d/\\mathrm{TAS}}$ es el criterio literal del enunciado~\\cite[§3.2]{enunciado} (tiempo volado a rumbo constante); $t_{d/\\mathrm{GS}}$ el criterio alternativo.',
    'tab:enr1'))

D0 = num(e0[-1]['Distancia total (NM)']); T0 = num(e0[-1]['Tiempo total (s)'])
D1 = num(e1[-1]['Distancia total (NM)']); T1 = num(e1[-1]['Tiempo total (s)']); T1g = num(ex[-1]['t_dGS_s'])
gs1 = [num(x['GS']) for x in ex[1:]]
N.update(enrFijos=sum(not aux(r) for r in e0), enrAux=sum(aux(r) for r in e0),enrDist=f(D0, 1), enrTnoW=hms(T0), enrTnoWh=f(T0/3600, 2),
         enrDistW=f(D1, 1), enrTW=hms(T1), enrTWh=f(T1/3600, 2), enrTWg=hms(T1g), enrTWgh=f(T1g/3600, 2),
         enrGSmin=f(min(gs1), 0), enrGSmax=f(max(gs1), 0), enrGSmed=f(D1/(T1g/3600), 0),
         enrDevMax=f(max(num(x['Desv_NM']) for x in ex), 1),
         enrDevMaxFix=max(ex, key=lambda x: num(x['Desv_NM']))['Nombre'],
         enrDevZukko=f(ex[-1]['Desv_NM'], 2), enrDiffW=f((T0-T1)/60, 0), enrDiffWg=f((T0-T1g)/60, 0),
         enrDeltaD=f(D0-D1, 1), enrWcaMax=f(max(abs(num(x['WCA_equiv'])) for x in ex), 1))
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
    print(time.strftime('%H:%M:%S') + ' [devlog] gen_tablas.lox_separation.done legs=%d max_sep_nm=%.2f'
          % (len(out), max(x[1] for x in out)), file=sys.stderr)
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
    'Comparación de los tiempos de la fase en-ruta (valores finales de las tablas \\ref{tab:enr0} y \\ref{tab:enr1}). $\\sum d$ suma las distancias desde la posición real al fijo planificado; $\\sum \\mathrm{GS}\\cdot t$ es lo que el avión recorre sobre el suelo en el tiempo de cada criterio (con $t=d/\\mathrm{GS}$ coincide con $\\sum d$).', 'tab:enrcomp', font=r'\footnotesize'))

# ---------------------------------------------------------------- procedimientos
NO_LIMIT = {'alt_min': 0, 'alt_max': 40000, 'ias_max': 350}   # valores «sin límite» de las tablas Excel
NO_LIMIT_TXT = '-- = sin límite en la carta (en el Excel, 0 ft, 40\\,000 ft o 350 kt)'

def lim(x, kind):
    return '--' if num(x) == NO_LIMIT[kind] else i0(x)

def proc_table(name, label, caption, distcol, pend=True):
    rows = []
    for r in rd(name):
        slope = r.get('Pendiente mínima (%)', '')
        row = [r['Número'], r['Nombre'], f(r['Latitud (°)'], 4), f(r['Longitud (°)'], 4), lim(r['Altitud mínima (ft)'], 'alt_min'),
               lim(r['Altitud máxima (ft)'], 'alt_max'), lim(r['IAS máxima (kt)'], 'ias_max'), f(r['Derrota (°)'], 1), f(r['Distancia (NM)'], 2), f(r[distcol], 2)]
        if pend: row.append(f(slope, 2) if slope else '--')
        row.append(tex(es(r['Descripción'])))
        rows.append(row)
    cols = ['N.º', 'Fijo', 'Lat (°)', 'Lon (°)', r'\makecell{Alt mín\\(ft)}', r'\makecell{Alt máx\\(ft)}', r'\makecell{IAS máx\\(kt)}',
            r'\makecell{Derrota\\(°)}', r'\makecell{$d$\\(NM)}', r'\makecell{$D$\\(NM)}' if pend else r'\makecell{$D_{\mathrm{rest}}$\\(NM)}']
    al = 'rlrrrrrrrr'
    if pend: cols.append(r'\makecell{Pend.\\(\%)}'); al += 'r'
    cols.append('Descripción (carta)'); al += r'>{\raggedright\arraybackslash}p{%s}' % ('3.9cm' if pend else '4.5cm')
    return longtable(cols, al, rows, caption, label, sep='2.2pt')

def arc_run(table, prefix):
    """('PRIMERO--ÚLTIMO', paso en grados) de los puntos prefijo+n, paso = cambio de derrota entre dos de sus tramos."""
    p = [r for r in rd(table) if re.fullmatch(prefix + r'\d+', r['Nombre'])]
    return p[0]['Nombre'] + '--' + p[-1]['Nombre'], f(abs(num(p[-1]['Derrota (°)']) - num(p[-2]['Derrota (°)'])), 0)
ARC_TXT, ARC_STEP = arc_run('APR-RNPY21', 'ARC'); MAT_TXT, MAT_STEP = arc_run('FRUSTRADA-ILS21', 'MAT')

write('tab_sid', proc_table('SID-NANDO3R', 'tab:sid',
    'SID NANDO3R desde el DER 36R (\\texttt{SID-NANDO3R.xlsx}). Alt mín = máx(límite «a o por encima» de la carta~\\cite[AD~2-LEMD SID~7]{aip_es}, altitud de la pendiente mínima del 5,5\\,\\% desde 1\\,998 ft hasta MD824); IAS máx = límite de la carta o 250 kt por debajo de 10\\,000 ft; ' + NO_LIMIT_TXT + '. Derrota de CA2500: 360° (tramo CA al norte); la de MD047 (' + f(next(r for r in rd('SID-NANDO3R') if r['Nombre'] == 'MD047')['Derrota (°)'], 1) + '°) difiere de los 015,3° de la carta porque el tramo CF se traza como TF desde CA2500. $D$: distancia acumulada desde el DER; Pend.: pendiente mínima del tramo deducida de las altitudes mínimas; ' + FLYBY_TXT + '; en la SID, un punto auxiliar lleva la altitud mínima de la pendiente.',
    'Distancia total (NM)'))
write('tab_llegada', proc_table('LLEGADA-ERREZ1A', 'tab:llegada',
    'Transición ERREZ1A de ZUKKO a TOPPU (\\texttt{LLEGADA-ERREZ1A.xlsx}; carta~\\cite[\\cTRANS]{aip_il}). $D_{\\mathrm{rest}}$: distancia restante hasta THR 21 por la ILS 21. «@9\\,000» en la carta se codifica como mínimo = máximo = 9\\,000 ft; ' + NO_LIMIT_TXT + '; ' + FLYBY_TXT + '.',
    'Distancia restante a THR21 (NM)', pend=False))
write('tab_ils', proc_table('APR-ILS21', 'tab:ils',
    'Aproximación de precisión ILS RWY 21 desde TOPPU (\\texttt{APR-ILS21.xlsx}; carta~\\cite[\\cILS]{aip_il}). ' + NO_LIMIT_TXT + '.', 'Distancia restante a THR21 (NM)', pend=False))
write('tab_rnp', proc_table('APR-RNPY21', 'tab:rnp',
    'Aproximación de no precisión RNP Y RWY 21 desde TOPPU (\\texttt{APR-RNPY21.xlsx}; carta~\\cite[\\cRNP]{aip_il}). ' + ARC_TXT + ' son puntos auxiliares del arco RF BG217--BG216 (centro BG999, radio 2,55 NM, paso ' + ARC_STEP + '°); ' + FLYBY_TXT + '. ' + NO_LIMIT_TXT + '.',
    'Distancia restante a THR21 (NM)', pend=False))
write('tab_frustrada', proc_table('FRUSTRADA-ILS21', 'tab:frustrada',
    'Aproximación frustrada ILS RWY 21 (\\texttt{FRUSTRADA-ILS21.xlsx}; carta~\\cite[\\cILS]{aip_il}), común a la RNP Y 21. $D$: distancia acumulada desde THR21. CA1000: fin del ascenso en derrota 204°M (verdadera en la columna «Derrota») hasta 1\\,000 ft con el gradiente del 4,5\\,\\%; ' + MAT_TXT + ' y MATEND: puntos auxiliares del viraje a la izquierda a 190 kt, cada ' + MAT_STEP + '°; MATEND $\\rightarrow$ GEMDA: directo al fijo de espera (suposición~17). ' + NO_LIMIT_TXT + '.',
    'Distancia total desde THR21 (NM)'))

PHASES = [('SID', 'SID'), ('ENRUTA', 'En-ruta'), ('LLEGADA', 'Llegada'), ('RNPY21', 'RNP Y 21')]
vir = [(label, t) for key, label in PHASES for t in rd('VIRAJES-' + key)]
rows = [[label, t['fijo'], f(abs(num(t['delta_derrota_deg'])), 1) + (' der.' if num(t['delta_derrota_deg']) > 0 else ' izq.'),
         lim(t['ias_max_kt'], 'ias_max') if t['ias_max_kt'] else '--', i0(t['tas_kt']), f(t['radio_NM'], 2),
         f(t['anticipacion_NM'], 2), t['puntos_aux'], f(t['ahorro_NM'], 2)] for label, t in vir]
write('tab_virajes', tabular(['Fase', 'Fijo', r'$\Delta$ derrota (°)', r'\makecell{IAS máx\\(kt)}', r'\makecell{TAS\\(kt)}',
    r'\makecell{$r$\\(NM)}', r'\makecell{Anticipación\\$r\tan(\Delta/2)$ (NM)}', r'\makecell{Puntos\\aux.}', r'\makecell{Ahorro\\(NM)}'],
    'llrrrrrrr', rows,
    'Virajes de paso modelados (\\texttt{VIRAJES-*.xlsx}). IAS máx: límite de la tabla del fijo (-- = sin límite: se vuela la IAS de ascenso o descenso de la APD; en-ruta, TAS de crucero). TAS a la altitud mínima de la tabla (ISA); $r = \\mathrm{TAS}^2/(g\\tan 25°)$; puntos aux.: FIJO$-k$ y FIJO$+k$, tangentes incluidas; ahorro: $2r\\tan(\\Delta/2) - r\\Delta$ frente al vértice.',
    'tab:virajes'))
legoh = next(t for _, t in vir if t['fijo'] == 'LEGOH')
N.update(fbN=len(vir), fbSaved=f(sum(num(t['ahorro_NM']) for _, t in vir), 1), fbAux=sum(int(t['puntos_aux']) for _, t in vir),
         fbLegohD=f(num(legoh['delta_derrota_deg']), 0), fbLegohR=f(legoh['radio_NM'], 2), fbLegohA=f(legoh['anticipacion_NM'], 2),
         fbLegohTAS=i0(legoh['tas_kt']), fbLegohSaved=f(legoh['ahorro_NM'], 2))

sid = rd('SID-NANDO3R'); arr = rd('LLEGADA-ERREZ1A'); ils = rd('APR-ILS21'); rnp = rd('APR-RNPY21')
mis = {r['Nombre']: r for r in rd('FRUSTRADA-ILS21')}
N.update(misCAtrk=f(mis['CA1000']['Derrota (°)'], 1), misCAdist=f(mis['CA1000']['Distancia (NM)'], 2),
         misTurn=f(num(mis['MATEND']['Distancia total desde THR21 (NM)']) - num(mis['CA1000']['Distancia total desde THR21 (NM)']), 2),
         misDF=f(mis['GEMDA']['Distancia (NM)'], 2))
N.update(sidDist=f(sid[-1]['Distancia total (NM)'], 1), sidN=sum(not aux(r) for r in sid), sidCA=f(by(sid, 'CA2500')['Distancia (NM)'], 2),
         sidMDVIIIIIIValt=i0(by(sid, 'MD824')['Altitud mínima (ft)']), sidMDOIVVIIalt=i0(by(sid, 'MD047')['Altitud mínima (ft)']),
         sidMDOIVVIIIalt=i0(by(sid, 'MD048')['Altitud mínima (ft)']), sidMDOIVIXalt=i0(by(sid, 'MD049')['Altitud mínima (ft)']),
         sidMDVIIIIIIVD=f(by(sid, 'MD824')['Distancia total (NM)'], 1),
         arrDist=f(num(arr[0]['Distancia restante a THR21 (NM)']) - num(arr[-1]['Distancia restante a THR21 (NM)']), 1),
         arrTotal=f(arr[0]['Distancia restante a THR21 (NM)'], 1), arrToppuRest=f(arr[-1]['Distancia restante a THR21 (NM)'], 1),
         misDist=f(rd('FRUSTRADA-ILS21')[-1]['Distancia total desde THR21 (NM)'], 1),
         ilsN=len(ils), rnpN=len(rnp), rnpDist=f(rnp[0]['Distancia restante a THR21 (NM)'], 1),
         rnpArc=f(num(by(rnp, 'BG217')['Distancia restante a THR21 (NM)']) - num(by(rnp, 'BG216')['Distancia restante a THR21 (NM)']), 2),
         rnpArcN=sum(1 for r in rnp if re.fullmatch(r'ARC\d+', r['Nombre'])), rnpArcRun=ARC_TXT, rnpArcStep=ARC_STEP,
         misTurnRun=MAT_TXT, misTurnStep=MAT_STEP,
         rnpGintuLeg=f(by(rnp, 'GINTU')['Distancia (NM)'], 1), ilsGalgaLeg=f(by(ils, 'GALGA')['Distancia (NM)'], 1),
         ilsFapLeg=f(by(ils, 'BG074')['Distancia (NM)'], 2), ilsFinal=f(by(ils, 'THR21')['Distancia (NM)'], 2), rnpFinal=f(rnp[-1]['Distancia (NM)'], 2),
         ilsGPdeg=f(math.degrees(math.atan((num(by(ils, 'BG074')['Altitud mínima (ft)']) - num(by(ils, 'THR21')['Altitud mínima (ft)'])) * FT_M
                                           / (num(by(ils, 'THR21')['Distancia (NM)']) * NM_M))), 2))
route = sid + e0[1:] + arr[1:] + ils[1:]   # los fijos de enlace (NANDO, ZUKKO, TOPPU) una sola vez
N.update(routeFixes=sum(not aux(r) for r in route), routeAux=sum(aux(r) for r in route), routePts=len(route))

# ---------------------------------------------------------------- vertical
tr = rd('VERTICAL-tramos')
rows = [[tex(r['tramo']), r['tipo'], tex(es(r['subtipo'])), tex(es(r['conocidas'])), tex(es(r['incognitas'])), tex(es(r['config'])),
         tex(es(r['descripcion']))] for r in tr]
write('tab_vert_def', longtable(['Tramo', 'Tipo', 'Subtipo', 'Conocidas', 'Incógnitas', 'Config.', 'Descripción'],
    'll' + ''.join(r'>{\raggedright\arraybackslash}p{%s}' % w for w in ('1.9cm', '2.9cm', '2.2cm', '1.9cm', '5.0cm')), rows,
    'Definición de los tramos del perfil vertical (\\texttt{VERTICAL-tramos.xlsx}): tipo (SPD/PTH), segundo grado de libertad (subtipo), variables conocidas e incógnitas y configuración aerodinámica BADA~\\cite{bada_manual}.',
    'tab:vdef'))

rows = []; notes = {}
for r in tr:
    nota = r['nota'].strip(); mark = ''
    if nota:
        notes.setdefault(nota, len(notes) + 1); mark = r'$^{%s}$' % ('abc'[notes[nota]-1])
    rows.append([tex(r['tramo']) + mark, i0(r['h_fin_ft']), i0(r['cas_fin_kt']), i0(r['tas_fin_kt']), f(r['M_fin'], 3),
                 i0(r['vs_med_fpm']), f(r['FPA_deg'], 2), f(r['Tr_med_pct'], 1), f(r['dist_NM'], 1), f(r['t_min'], 1), i0(r['fuel_kg']), i0(r['masa_fin_kg'])])
foot = ' '.join(r'$^{%s}$\,%s.' % ('abc'[v-1], tex(es(k))) for k, v in notes.items())
write('tab_vert_num', longtable(['Tramo', '$h_f$ (ft)', r'\makecell{IAS$_f$\\(kt)}', r'\makecell{TAS$_f$\\(kt)}', '$M_f$', 'VS (fpm)', 'FPA (°)', '$T_r$ (\\%)', '$d$ (NM)', '$t$ (min)', 'Comb. (kg)', '$m_f$ (kg)'],
    r'lrrr@{\hspace{4\tabcolsep}}rrrrrrrr', rows,
    'Parámetros de cada tramo (\\texttt{VERTICAL-tramos.xlsx}): altitud, IAS, TAS y Mach al final del tramo (los valores iniciales son los finales del tramo anterior; C1 parte de %s~ft, %s~kt IAS y %s~kt TAS), velocidad vertical media, ángulo de trayectoria medio, empuje relativo medio $T_r=T/T_{\\max}$, distancia, duración, combustible y masa final. ' % (i0(tr[0]['h_ini_ft']), i0(tr[0]['cas_ini_kt']), i0(tr[0]['tas_ini_kt'])) + foot,
    'tab:vnum'))

def leg(n): return next(r for r in tr if r['tramo'] == n)
clb = [r for r in tr if r['tramo'].startswith('C')]; cru = [r for r in tr if r['tramo'].startswith('K')]
des = [r for r in tr if r['tramo'].startswith('D')]   # como build_profile: K3 (vuelo nivelado) es crucero
toc = num(clb[-1]['dist_fin_NM']); tod = num(cru[-1]['dist_fin_NM'])
fuel = lambda L: sum(num(r['fuel_kg']) for r in L); tmin = lambda L: sum(num(r['t_min']) for r in L)
N.update(vTOC=f(toc, 1), vTOD=f(tod, 1), vNlegs=len(tr), vNclb=len(clb), vNcru=len(cru), vNdes=len(des),
         vFuelClb=i0(fuel(clb)), vFuelCru=i0(fuel(cru)), vFuelDes=i0(fuel(des)), vFuelTot=i0(fuel(tr)),
         vTime=hms(tmin(tr)*60), vTimeh=f(tmin(tr)/60, 2), vTclb=f(tmin(clb), 1), vTdes=f(tmin(des), 1),
         vMldg=i0(tr[-1]['masa_fin_kg']), vMtoc=i0(clb[-1]['masa_fin_kg']), vMtod=i0(cru[-1]['masa_fin_kg']),
         vMcruMed=i0((num(clb[-1]['masa_fin_kg']) + num(cru[-1]['masa_fin_kg']))/2),
         vHcru=i0(leg('K2')['h_fin_ft']), vMcru=f(leg('K2')['M_fin'], 3), vIAScru=i0(leg('K2')['cas_fin_kt']), vTAScru=i0(leg('K2')['tas_fin_kt']),
         vHcrossClb=i0(leg('C4')['h_fin_ft']), vHcrossDes=i0(leg('D4.1')['h_fin_ft']),
         vVIIpIIO=i0(leg('C1')['cas_ini_kt']), vVref=i0(leg('D1')['cas_fin_kt']), vVfap=i0(leg('D2.6')['cas_fin_kt']),
         vTrKIIini=f(leg('K2')['Tr_max_pct'], 1), vTrKIIfin=f(leg('K2')['Tr_min_pct'], 1), vTrCII=f(leg('C2')['Tr_med_pct'], 1),
         vTrCIVmax=f(leg('C4')['Tr_max_pct'], 1), vTrIdle=f(leg('D4.1')['Tr_med_pct'], 2),
         vTrDIII=f(leg('D3')['Tr_med_pct'], 1), vTrDIIIV=f(leg('D2.4')['Tr_med_pct'], 1), vTrDIVIII=f(leg('D4.3')['Tr_med_pct'], 1),
         vTrDIIi=f(leg('D2.1')['Tr_med_pct'], 1), vFPADIIi=f(leg('D2.1')['FPA_deg'], 2),
         vVSCI=i0(leg('C1')['vs_med_fpm']), vVSDIVI=i0(leg('D4.1')['vs_med_fpm']), vVSDIVII=i0(leg('D4.2')['vs_med_fpm']), vFPADIVII=f(leg('D4.2')['FPA_deg'], 2),
         vFPADI=f(leg('D1')['FPA_deg'], 2), vFPADIII=f(leg('D3')['FPA_deg'], 2), vFPADIIIII=f(leg('D2.3')['FPA_deg'], 2), vFPADIVIII=f(leg('D4.3')['FPA_deg'], 2), vDIVIIIlen=f(leg('D4.3')['dist_NM'], 1),
         vMDVIIIIIIVh=i0(leg('C3.4')['h_fin_ft']), vMDOIVVIIIh=i0(leg('C3.2')['h_fin_ft']), vCruiseLen=f(num(leg('K2')['dist_NM']), 1),
         vDIVIlen=f(leg('D4.1')['dist_NM'], 1), vDIVIIlen=f(leg('D4.2')['dist_NM'], 1), vKIlen=f(leg('K1')['dist_NM'], 1), vKIIIlen=f(leg('K3')['dist_NM'], 1),
         vCItop=i0(leg('C1')['h_fin_ft']), vCIItop=i0(leg('C2')['h_fin_ft']), vCIIIVh=i0(leg('C3.5')['h_fin_ft']),
         vDIIIlen=f(leg('D3')['dist_NM'], 1), vDIIIIlen=f(leg('D2.2')['dist_NM'], 1),
         vSlopeDIIIII=f(100*math.tan(math.radians(-num(leg('D2.3')['FPA_deg']))), 1),
         vTotalD=f(tr[-1]['dist_fin_NM'], 1),vDesLen=f(num(tr[-1]['dist_fin_NM']) - tod, 1))

co = rd('VERTICAL-consumo')
rows = [[i0(r['h_crucero_ft']), r['velocidad'], f(r['Mach'], 3), f(r['TOC_NM'], 1), f(r['TOD_NM'], 1), f(r['crucero_NM'], 1),
         f(r['fuel_ascenso_kg'], 1), f(r['fuel_crucero_kg'], 1), f(r['fuel_descenso_kg'], 1), f(r['fuel_total_kg'], 1), f(r['tiempo_h'], 2)] for r in co]
write('tab_consumo', tabular(['$h$ (ft)', 'Vel.', 'Mach', 'TOC (NM)', 'TOD (NM)', 'Crucero (NM)', 'Asc. (kg)', 'Cru. (kg)', 'Des. (kg)', 'Total (kg)', '$t$ (h)'],
    'rlrrrrrrrrr', rows,
    'Consumo y tiempo de vuelo (DER 36R a THR 21) para dos altitudes y dos velocidades de crucero (\\texttt{VERTICAL-consumo.xlsx}), misma masa de referencia de crucero.',
    'tab:consumo', pos='H'))
c = {(i0(r['h_crucero_ft']), r['velocidad']): r for r in co}
h1 = i0(co[0]['h_crucero_ft']); h2 = i0(co[2]['h_crucero_ft'])
N.update(cHI=h1, cHII=h2, cMRCI=i0(c[(h1,'MRC')]['fuel_total_kg']), cLRCI=i0(c[(h1,'LRC')]['fuel_total_kg']),
         cMRCII=i0(c[(h2,'MRC')]['fuel_total_kg']), cLRCII=i0(c[(h2,'LRC')]['fuel_total_kg']),
         cMachLRCI=f(c[(h1,'LRC')]['Mach'], 3), cMachMRCII=f(c[(h2,'MRC')]['Mach'], 3), cMachLRCII=f(c[(h2,'LRC')]['Mach'], 3),
         cTMRCI=f(c[(h1,'MRC')]['tiempo_h'], 2), cTLRCI=f(c[(h1,'LRC')]['tiempo_h'], 2), cTMRCII=f(c[(h2,'MRC')]['tiempo_h'], 2), cTLRCII=f(c[(h2,'LRC')]['tiempo_h'], 2),
         cDiffLRCI=i0(num(c[(h1,'LRC')]['fuel_total_kg']) - num(c[(h1,'MRC')]['fuel_total_kg'])),
         cDiffH=i0(num(c[(h2,'MRC')]['fuel_total_kg']) - num(c[(h1,'MRC')]['fuel_total_kg'])),
         cDiffTLRCI=f((num(c[(h1,'MRC')]['tiempo_h']) - num(c[(h1,'LRC')]['tiempo_h']))*60, 0),
         cTOCII=f(c[(h2,'MRC')]['TOC_NM'], 1))

ck = rd('VERTICAL-comprobacion')
def has_limit(r): return any(r[k] != '' for k in ('alt_min', 'alt_max', 'ias_max'))
rows = [[r['name'], f(r['d_NM'], 1), i0(r['h_ft']), i0(r['cas_kt']), lim(r['alt_min'], 'alt_min'), lim(r['alt_max'], 'alt_max'),
         lim(r['ias_max'], 'ias_max'), ('sí' if r['ok'] == '1' else r'\textbf{NO}') if has_limit(r) else '--'] for r in ck]
write('tab_comprobacion', longtable(['Fijo', '$D$ (NM)', '$h$ perfil (ft)', 'IAS perfil (kt)', 'Alt mín (ft)', 'Alt máx (ft)', 'IAS máx (kt)', 'Cumple'],
    'lrrrrrrc', rows,
    'Comprobación del perfil vertical en los fijos de la ruta (\\texttt{VERTICAL-comprobacion.xlsx}): altitud e IAS interpoladas del perfil frente a los límites del estudio horizontal. ' + NO_LIMIT_TXT + '; en el en-ruta, -- en IAS máx = sin límite de IAS. Límites del en-ruta: sección~\\ref{sec:enr-pendiente}.',
    'tab:chk'))
def fix(n): return next(r for r in ck if r['name'] == n)
nolim, fails = [r['name'] for r in ck if not has_limit(r)], [r['name'] for r in ck if r['ok'] != '1']
N.update(chkN=len(ck), chkOK=sum(1 for r in ck if r['ok'] == '1'), chkNfail=len(fails), chkFail=', '.join(fails),
         chkNlim=len(ck) - len(nolim), chkOKlim=sum(1 for r in ck if r['ok'] == '1' and has_limit(r)), chkNnolim=len(nolim),
         chkPIKOGmin=i0(fix('PIKOG')['alt_min']), vTODpikog=f(num(fix('PIKOG')['d_NM']) - tod, 1),
         chkZukkoH=i0(fix('ZUKKO')['h_ft']), chkZukkoIAS=i0(fix('ZUKKO')['cas_kt']),
         chkMDVIIIIIIV=i0(fix('MD824')['h_ft']), chkMDVIIIIIIVmin=i0(fix('MD824')['alt_min']),
         chkNANDO=i0(fix('NANDO')['h_ft']), chkFENXE=i0(fix('FENXE')['h_ft']), chkMABUX=i0(fix('MABUX')['h_ft']),
         chkFENXEmin=i0(fix('FENXE')['alt_min']), chkORVUSmin=i0(fix('ORVUS')['alt_min']),chkPIKOG=i0(fix('PIKOG')['h_ft']),
         vTODzukko=f(num(fix('ZUKKO')['d_NM']) - tod, 1), vTOCnando=f(toc - num(fix('NANDO')['d_NM']), 0))

sb = rd('simbrief')[0]
N.update(sbBurn=i0(sb['enroute_burn']), sbTOW=i0(sb['est_tow']), sbLDW=i0(sb['est_ldw']), sbTime=hms(num(sb['est_time_enroute'])),
         sbTimeh=f(num(sb['est_time_enroute'])/3600, 2), sbAirac=sb['airac'], sbDist=i0(sb['route_distance']), sbCI=sb['costindex'],
         sbSteps=sb['stepclimb_string'].replace('/', '/\\allowbreak '), sbDiffFuel=i0(fuel(tr) - num(sb['enroute_burn'])),
         sbDiffFuelPct=f(100*(fuel(tr) - num(sb['enroute_burn']))/num(sb['enroute_burn']), 1),
         sbDiffTmin=f(tmin(tr) - num(sb['est_time_enroute'])/60, 0),
         sbDiffLDW=i0(num(tr[-1]['masa_fin_kg']) - num(sb['est_ldw'])), sbMZFW=i0(sb['max_zfw']), sbMTOW=i0(sb['max_tow']),
         sbPax=sb['passengers'], sbMach=f(sb['cruise_mach'], 2), sbTAS=sb['cruise_tas'], sbRoute=tex(sb['route']))

with open(os.path.join(OUT, 'nums.tex'), 'w', encoding='utf-8') as fh:
    for k, v in N.items():
        fh.write(r'\newcommand{\%s}{%s}' % (k, v) + '\n')
print('tablas:', sorted(os.listdir(OUT)))
