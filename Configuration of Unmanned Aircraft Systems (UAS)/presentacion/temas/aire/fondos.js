/* Tema «aire» (carta aeronáutica): atributos y capas en temas/aire/LEEME.md */
const M = MOTIVOS, W = M.lienzo.ancho, H = M.lienzo.alto, MITAD = 2;

const numV = k => parseFloat(VALORES[k].v.replace(',', '.').replace('−', '-'));
const nums = t => t.trim().split(/\s+/).map(Number);
const sen = Math.sin;
const pt = (k, x, y, dec) => (k ? 'L' : 'M') + x.toFixed(dec) + ',' + y.toFixed(dec);

function cruces({ svg, el }) {
  const r = M.reticula, g = el('g', { stroke: 'var(--rej)', 'stroke-opacity': r.op }, svg);
  for (let x = r.paso; x < W; x += r.paso) for (let y = r.paso; y < H; y += r.paso)
    el('path', { d: `M${x - r.cruz},${y}H${x + r.cruz}M${x},${y - r.cruz}V${y + r.cruz}` }, g);
}

function escalaAlterna(largo, pon) {
  const m = M.marco;
  for (let a = m.margen, k = 0; a < largo - m.margen; a += m.paso, k++)
    if (k % MITAD === 0) pon(a, Math.min(m.paso, largo - m.margen - a));
}

function marcoCarta({ svg, el }) {
  const m = M.marco;
  el('rect', { x: m.margen, y: m.margen, width: W - MITAD * m.margen, height: H - MITAD * m.margen, fill: 'none', stroke: 'var(--rej)', 'stroke-opacity': m.op }, svg);
  const g = el('g', { fill: 'var(--rej)', 'fill-opacity': m.op }, svg);
  escalaAlterna(W, (x, w) => [m.margen, H - m.margen - m.alto].forEach(y => el('rect', { x, y, width: w, height: m.alto }, g)));
  escalaAlterna(H, (y, h) => [m.margen, W - m.margen - m.alto].forEach(x => el('rect', { x, y, width: m.alto, height: h }, g)));
}

function onda(y0, amp, fase) {
  const c = M.corriente;
  let d = '';
  for (let k = 0; k <= c.pasos; k++) {
    const x = -c.sobra + (W + MITAD * c.sobra) * k / c.pasos;
    d += pt(k, x, y0 + amp * sen(MITAD * Math.PI * x / c.onda + fase), 1);
  }
  return d;
}

function corrientesAire({ s, svg, el }) {
  const [y0, alto, n] = nums(s.dataset.corrientes), c = M.corriente;
  const g = el('g', { fill: 'none', stroke: 'var(--rej)', 'stroke-opacity': c.op, 'stroke-width': c.trazo, 'stroke-linecap': 'round' }, svg);
  for (let j = 0; j < n; j++)
    el('path', { d: onda(y0 + alto * j / Math.max(1, n - 1), alto / n * (c.amp_base + c.amp_var * sen(j * c.amp_frec)), j * c.fase) }, g);
}

function naca(m, p, t, x) {
  const e = M.naca, poli = e.coef.reduce((acc, a, i) => acc + a * x ** (i + 1), e.a0 * Math.sqrt(x));
  const yc = x < p ? m / (p * p) * (MITAD * p * x - x * x) : m / ((1 - p) ** MITAD) * (1 - MITAD * p + MITAD * p * x - x * x);
  return [yc, e.factor * t * poli];
}

function lineaAlrededor(y0, m, p, t) {
  const f = M.perfil, n = M.corriente.pasos;
  let d = '';
  for (let k = 0; k <= n; k++) {
    const x = f.x0 + f.dx * k / n, [yc, yt] = naca(m, p, t, Math.min(1, Math.max(0, x)));
    const campana = Math.exp(-(((x - f.campana_x) / f.campana_ancho) ** MITAD));
    const y = y0 + Math.sign(y0 || -1) * (yt + f.holgura) * campana * Math.exp(-Math.abs(y0) * f.campana_caida) + yc * campana;
    d += pt(k, x, -y, MITAD * MITAD);
  }
  return d;
}

function contornoNaca(m, p, t) {
  const n = M.perfil.puntos;
  let sup = '', inf = '';
  for (let k = 0; k <= n; k++) {
    const x = (1 - Math.cos(Math.PI * k / n)) / MITAD, [yc, yt] = naca(m, p, t, x);
    sup += pt(k, x, -(yc + yt), MITAD * MITAD);
    inf = pt(1, x, -(yc - yt), MITAD * MITAD) + inf;
  }
  return sup + inf + 'Z';
}

function perfilAire({ s, svg, el }) {
  const [px, py, c, giro] = nums(s.dataset.perfil), f = M.perfil;
  const m = numV('CurvaturaPerfilAla'), p = numV('PosicionCurvaturaPerfilAla'), t = numV('EspesorPerfil');
  const g = el('g', { transform: `translate(${px} ${py}) rotate(${giro || 0}) scale(${c})` }, svg);
  const lineas = el('g', { fill: 'none', stroke: 'var(--rej)', 'stroke-opacity': M.corriente.op, 'stroke-width': M.corriente.trazo / c, 'stroke-linecap': 'round' }, g);
  for (let j = 0; j < f.lineas; j++) el('path', { d: lineaAlrededor((j - (f.lineas - 1) / MITAD) * f.sep, m, p, t) }, lineas);
  el('path', { d: contornoNaca(m, p, t), fill: 'var(--papelfill)', stroke: 'var(--rej)', 'stroke-opacity': f.op, 'stroke-width': f.trazo / c }, g);
  el('path', { d: 'M0,0H1', stroke: 'var(--rej)', 'stroke-opacity': f.op / MITAD, 'stroke-width': 1 / c, 'stroke-dasharray': f.raya.map(v => v / c).join(' ') }, g);
}

function bordeIso(b, k, cerrado) {
  const iso = M.isolineas;
  let d = '';
  for (let x = 0; x <= W; x += iso.paso) d += pt(x, x, iso.ondas.reduce((y, [a, l, f]) => y + a * sen(x / l + f * k), b), 1);
  return cerrado ? d + `L${W},${H}L0,${H}Z` : d;
}

function isolineasAire({ s, svg, el }) {
  const iso = M.isolineas, g = el('g', { transform: `translate(0 ${+s.dataset.isolineas || 0})` }, svg);
  iso.capas.forEach((b, k) => {
    el('path', { d: bordeIso(iso.base + b, k, true), fill: `var(--iso${k + 1})`, stroke: 'var(--rej)', 'stroke-opacity': iso.op_borde, 'stroke-width': iso.trazo }, g);
    iso.interiores.forEach(o => el('path', { d: bordeIso(iso.base + b + o, k, false), fill: 'none', stroke: 'var(--rej)', 'stroke-opacity': iso.op_interior, 'stroke-dasharray': '2 5' }, g));
  });
}

function sendaAire({ s, svg, el }) {
  const [sx, sy, largo] = nums(s.dataset.senda), e = M.senda;
  const g = el('g', { opacity: e.op, 'font-family': 'Dosis', 'font-weight': e.rotulo_peso, 'font-size': e.rotulo_tam, fill: 'var(--rej)' }, svg);
  const alto = largo * Math.tan(e.grados * Math.PI / M.grados_media_vuelta) * e.exageracion, escala = alto / numV('Techo');
  el('path', { d: `M${sx - largo},${sy}H${sx + e.suelo_extra}`, stroke: 'var(--rej)', 'stroke-width': e.trazo_suelo }, g);
  el('path', { d: `M${sx},${sy}L${sx - largo},${sy - alto}`, stroke: 'var(--acento)', 'stroke-width': e.trazo_senda, 'stroke-dasharray': '10 7' }, g);
  ['NivelBajo', 'NivelMedio', 'NivelAlto', 'Techo'].forEach(k => {
    const h = numV(k) * escala;
    el('path', { d: `M${sx - largo},${sy - h}h${largo * e.raya_nivel}`, stroke: 'var(--rej)', 'stroke-dasharray': '3 6' }, g);
    el('text', { x: sx - largo - e.rotulo_dx, y: sy - h + e.rotulo_dy, 'text-anchor': 'end' }, g, VALORES[k].v + ' m');
  });
}

function barbaAire(el, g, x, y, dir, kt) {
  const b = M.barba, s = el('g', { transform: `translate(${x} ${y}) rotate(${dir})` }, g);
  el('path', { d: `M0,0V${-b.largo}` }, s);
  el('circle', { r: b.punto, fill: 'var(--rej)' }, s);
  let yy = -b.largo, resto = Math.round(kt / b.nudos_media) * b.nudos_media;
  for (; resto >= b.nudos_banderola; resto -= b.nudos_banderola, yy += b.sep * b.banderola)
    el('path', { d: `M0,${yy}l${b.pluma},${-b.sep / MITAD}L0,${yy + b.sep}Z`, fill: 'var(--rej)' }, s);
  for (; resto >= b.nudos_pluma; resto -= b.nudos_pluma, yy += b.sep) el('path', { d: `M0,${yy}l${b.pluma},${-b.sep}` }, s);
  if (resto >= b.nudos_media) el('path', { d: `M0,${yy + b.sep / MITAD}l${b.pluma / MITAD},${-b.sep / MITAD}` }, s);
}

function barbasAire({ s, svg, el }) {
  const b = M.barba, kt = numV('RafagaVc') / b.ms_por_kt;
  const g = el('g', { fill: 'none', stroke: 'var(--rej)', 'stroke-width': b.trazo, 'stroke-linecap': 'round', opacity: b.op }, svg);
  s.dataset.barbas.split(';').forEach(t => { const [x, y, dir] = nums(t); barbaAire(el, g, x, y, dir, kt); });
}

function rosaAire({ s, svg, el }) {
  const [cx, cy, r] = nums(s.dataset.rosa), o = M.rosa, [an, ancho, cola] = o.aguja;
  const g = el('g', { fill: 'none', stroke: 'var(--rej)', 'stroke-opacity': o.op }, svg);
  el('circle', { cx, cy, r }, g);
  el('circle', { cx, cy, r: r * o.interior, 'stroke-dasharray': '3 6' }, g);
  for (let a = 0; a < M.grados_media_vuelta * MITAD; a += o.paso_grados) {
    const L = a % (o.paso_grados * 9) === 0 ? o.marca_norte : (a % (o.paso_grados * 3) === 0 ? o.marca_30 : o.marca);
    const ra = a * Math.PI / M.grados_media_vuelta, dx = sen(ra), dy = -Math.cos(ra);
    el('line', { x1: cx + dx * r, y1: cy + dy * r, x2: cx + dx * (r - L), y2: cy + dy * (r - L) }, g);
  }
  el('path', { d: `M${cx},${cy - r * an}L${cx + ancho},${cy}L${cx},${cy + r * cola}L${cx - ancho},${cy}Z` }, g);
  el('text', { x: cx, y: cy - r - o.rotulo_dy, 'text-anchor': 'middle', 'font-family': 'Dosis', 'font-size': o.rotulo_tam, 'font-weight': M.senda.rotulo_peso, fill: 'var(--rej)', 'fill-opacity': o.op * MITAD }, svg, 'N');
}

function simboloBrisa(el) {
  if (document.getElementById('brisa')) return;
  const sym = el('symbol', { id: 'brisa', viewBox: PLANTA.viewBox, overflow: 'visible' }, document.getElementById('simbolos'));
  el('g', { fill: 'currentColor' }, sym).innerHTML = PLANTA.silueta;
}

function brisaAire({ s, svg, el }) {
  simboloBrisa(el);
  const [x, y, k, r] = nums(s.dataset.brisa), [, , w, h] = nums(PLANTA.viewBox);
  const g = el('g', { transform: `translate(${x} ${y}) rotate(${r || 0}) scale(${k}) translate(${-w / MITAD} ${-h / MITAD})` }, svg);
  el('use', { href: '#brisa', width: w, height: h, class: 'brisause' }, g);
  PLANTA.luces.forEach(l => el('circle', { cx: l.x, cy: l.y, r: l.r * M.brisa.radio_luz, fill: l.color, opacity: M.brisa.op_luz, class: 'luz' }, g));
}

function fondosAire(c) {
  const d = c.s.dataset, f = (d.fondo || '').split(',');
  if (f.includes('carta')) { cruces(c); marcoCarta(c); }
  if (d.corrientes) corrientesAire(c);
  if (d.perfil) perfilAire(c);
  if (d.isolineas !== undefined) isolineasAire(c);
  if (d.senda) sendaAire(c);
  if (d.rosa) rosaAire(c);
  if (d.barbas) barbasAire(c);
  if (d.brisa) brisaAire(c);
}
