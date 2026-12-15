// Banda sonora procedural; datos en config/sonido_datos.js; si falla, se calla.
(function () {
'use strict';
const MULBERRY = [0x6D2B79F5, 15, 7, 61, 14];
const HASH_MULT = 31;
const UINT32 = 4294967296;
const MS_POR_S = 1000;
const DB_POR_DECADA = 20;
const EPS = 1e-6;

const E = { ctx: null, banda: null, actual: null, pendiente: null, n: 0, tSig: 0, volumen: 0, mudo: false, roto: false, objetivo: null,
            reloj: null, indicador: null, whoosh: null, bufffs: [], mantener: null };

function fallar(e) {
  if (E.roto) return;
  E.roto = true;
  console.warn('sonido desactivado: ' + ((e && e.message) || e));
  try { clearInterval(E.reloj); if (E.ctx) E.ctx.close().catch(() => null); } catch (_) { E.ctx = null; }
}
const seguro = fn => function (...a) { if (E.roto) return undefined; try { return fn.apply(this, a); } catch (e) { fallar(e); return undefined; } };

function azarDesde(texto) {
  const [inc, s1, s2, s3, s4] = MULBERRY;
  let a = 0;
  for (const c of texto) a = (Math.imul(a, HASH_MULT) + c.charCodeAt(0)) | 0;
  return () => {
    a = (a + inc) | 0;
    let t = Math.imul(a ^ (a >>> s1), 1 | a);
    t = (t + Math.imul(t ^ (t >>> s2), s3 | t)) ^ t;
    return ((t ^ (t >>> s4)) >>> 0) / UINT32;
  };
}

function crearMotor(D) {
  const G = D.general, V = D.voces, CAR = D.caracteres;
  const hz = m => G.hzLa * Math.pow(2, (m - G.midiLa) / G.octava);
  const abrir = (i, n) => V.pad.apertura * (i / (n - 1) - 0.5) * 2;
  const tonos = (pad, octava) => [...pad].sort((x, y) => x - y).map(s => s + octava);
  const tono = (lista, k) => lista[k % lista.length] + G.octava * Math.floor(k / lista.length);

  class Banda {
    constructor(ctx, destino, volumen) {
      this.ctx = ctx;
      this.ruido = this.bufferRuido();
      this.volumen = this.ganancia(volumen, destino);
      const lim = ctx.createDynamicsCompressor();
      Object.entries(D.limitador).forEach(([k, v]) => { lim[k].value = v; });
      lim.connect(this.volumen);
      const hueco = this.filtro('peaking', D.voz.centro, lim, D.voz.q);
      hueco.gain.value = D.voz.db;
      this.mezcla = this.filtro('highpass', D.corteGraves, hueco);
      this.reverb = ctx.createConvolver();
      this.reverb.buffer = this.impulso();
      this.reverb.connect(this.ganancia(D.reverb.nivel, this.mezcla));
      this.eco = ctx.createDelay(D.eco.max);
      const lazo = this.filtro('lowpass', D.eco.corte, this.ganancia(D.eco.realimentacion, this.eco));
      this.eco.connect(lazo);
      const ecoSale = this.ganancia(D.eco.nivel, this.mezcla);
      lazo.connect(ecoSale);
      ecoSale.connect(this.reverb);
      this.buses = {};
      Object.entries(D.envios).forEach(([capa, [rv, eco]]) => {
        const b = this.ganancia(D.nivelCapa[capa] ?? D.nivelCapa.musica, this.mezcla);
        if (rv) b.connect(this.ganancia(rv, this.reverb));
        if (eco) b.connect(this.ganancia(eco, this.eco));
        this.buses[capa] = b;
      });
    }

    ganancia(v, destino) { const g = this.ctx.createGain(); g.gain.value = v; if (destino) g.connect(destino); return g; }
    filtro(tipo, f, destino, q) { const b = this.ctx.createBiquadFilter(); b.type = tipo; b.frequency.value = f; if (q) b.Q.value = q; if (destino) b.connect(destino); return b; }
    osc(tipo, f, destino, t, fin, cents) {
      const o = this.ctx.createOscillator(); o.type = tipo; o.frequency.value = f; if (cents) o.detune.value = cents;
      o.connect(destino); o.start(t); o.stop(fin); return o;
    }
    salida(capa, pan) { const p = this.ctx.createStereoPanner(); p.pan.value = pan; p.connect(this.buses[capa]); return p; }
    fuenteRuido(destino, t, fin, desfase) {
      const s = this.ctx.createBufferSource(); s.buffer = this.ruido; s.loop = true; s.connect(destino);
      s.start(t, desfase % G.ruidoS); s.stop(fin); return s;
    }

    bufferRuido() {
      const sr = this.ctx.sampleRate, n = Math.round(G.ruidoS * sr), b = this.ctx.createBuffer(1, n, sr), d = b.getChannelData(0), az = azarDesde('ruido');
      for (let i = 0; i < n; i++) d[i] = az() * 2 - 1;
      return b;
    }

    impulso() {
      const R = D.reverb, sr = this.ctx.sampleRate, n = Math.round(R.segundos * sr), pre = Math.round(R.predelay * sr);
      const b = this.ctx.createBuffer(2, n, sr);
      for (let c = 0; c < 2; c++) {
        const d = b.getChannelData(c), az = azarDesde('reverb' + c);
        let y = 0;
        for (let i = pre; i < n; i++) {
          y += (R.claro + (R.oscuro - R.claro) * (i / n)) * ((az() * 2 - 1) - y);
          d[i] = y * Math.exp(-R.db60 * ((i - pre) / sr) / R.rt60);
        }
      }
      return b;
    }

    caida(g, t, ataque, nivel, tau) {
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(nivel, t + ataque);
      g.gain.setTargetAtTime(0, t + ataque, tau);
    }

    pad(m, t, dur, gan, brillo, pan) {
      const P = V.pad, f = hz(m), g = this.ganancia(0, this.salida('pad', pan)), lp = this.filtro('lowpass', brillo, g);
      const sostiene = Math.max(t + P.ataque, t + dur), fin = sostiene + P.liberacion * G.colaFin;
      lp.frequency.setValueAtTime(brillo * P.brillo0, t);
      lp.frequency.linearRampToValueAtTime(brillo, t + P.ataque);
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(gan / (P.desafino.length + 1), t + P.ataque);
      g.gain.setTargetAtTime(0, sostiene, P.liberacion / G.tauPorLiberacion);
      P.desafino.forEach(c => this.osc('sawtooth', f, lp, t, fin, c));
      this.osc('triangle', f, lp, t, fin);
    }

    bajo(m, t, dur, gan) {
      const B = V.bajo, f = hz(m), g = this.ganancia(0, this.salida('bajo', 0)), lp = this.filtro('lowpass', B.corte, g);
      const fin = t + dur + B.liberacion * G.colaFin;
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(gan, t + B.ataque);
      g.gain.setTargetAtTime(gan * B.sostenido, t + B.ataque, B.caida);
      g.gain.setTargetAtTime(0, t + dur, B.liberacion / G.tauPorLiberacion);
      this.osc('sine', f, g, t, fin);
      this.osc('triangle', f, lp, t, fin);
    }

    mazo(m, t, gan, caida, pan) {
      const M = V.mazo, f = hz(m), salida = this.salida('ostinato', pan);
      const g = this.ganancia(0, salida), arm = this.ganancia(0, salida);
      this.caida(g, t, M.ataque, gan, caida / G.tauPorLiberacion);
      this.caida(arm, t, M.ataque, gan * M.armonico, caida * M.caidaArmonico / G.tauPorLiberacion);
      this.osc('sine', f, g, t, t + caida * G.colaFin);
      this.osc('sine', f * M.razon, arm, t, t + caida * G.colaFin);
    }

    campana(m, t, gan, razon, caida, pan) {
      const C = V.campana, f = hz(m), g = this.ganancia(0, this.salida('campana', pan)), mod = this.ganancia(0);
      const fin = t + caida * G.colaFin, portadora = this.osc('sine', f, g, t, fin);
      mod.connect(portadora.frequency);
      mod.gain.setValueAtTime(f * C.indice, t);
      mod.gain.setTargetAtTime(0, t, caida / (2 * G.tauPorLiberacion));
      this.osc('sine', f * razon, mod, t, fin);
      this.caida(g, t, C.ataque, gan, caida / G.tauPorLiberacion);
    }

    shaker(t, gan, pan) {
      const S = V.shaker, g = this.ganancia(0, this.salida('shaker', pan));
      this.fuenteRuido(this.filtro('highpass', S.corte, g), t, t + S.fin, t * G.hzLa);
      this.caida(g, t, S.ataque, gan, S.tau);
    }

    compas(nombre, n, t) {
      const car = CAR[nombre], c = car.capas, pulso = 60 / car.tempo, dur = G.pulsosCompas * pulso;
      const ac = car.acordes[n % car.acordes.length];
      this.eco.delayTime.setValueAtTime(pulso * D.eco.pulsos, t);
      ac.pad.forEach((s, i) => this.pad(car.raiz + s, t, dur, c.pad, car.brillo, abrir(i, ac.pad.length)));
      if (c.bajo) c.bajo.golpes.forEach(([b, d, oct]) => this.bajo(car.raiz + ac.bajo + (oct || 0), t + b * pulso, d * pulso, c.bajo.gan));
      if (c.ostinato) {
        const lista = tonos(ac.pad, c.ostinato.octava);
        c.ostinato.golpes.forEach(([b, k], i) => this.mazo(car.raiz + tono(lista, k), t + b * pulso, c.ostinato.gan, c.ostinato.caida, i % 2 ? V.mazo.pan : -V.mazo.pan));
      }
      if (c.campanas) {
        const escala = D.escalas[car.escala], cp = c.campanas;
        cp.golpes.forEach(([b, k], i) => this.campana(car.raiz + cp.octava + tono(escala, k), t + b * pulso, cp.gan, cp.razon, cp.caida, i % 2 ? V.campana.pan : -V.campana.pan));
      }
      if (c.shaker) {
        const S = c.shaker;
        for (let i = 0; i * S.paso < G.pulsosCompas; i++) this.shaker(t + i * S.paso * pulso, S.gan * S.acentos[i % S.acentos.length], i % 2 ? V.shaker.pan : -V.shaker.pan);
      }
      return dur;
    }

    remate(t, pulso) {
      const R = D.remate, dur = R.compases * G.pulsosCompas * pulso;
      R.pad.forEach((s, i) => this.pad(R.raiz + s, t, dur, R.gan, R.brillo, abrir(i, R.pad.length)));
      this.bajo(R.raiz + R.bajo, t, dur, R.gBajo);
      R.arpegio.forEach((s, i) => this.campana(R.raiz + s, t + i * R.paso * pulso, R.campana, R.razon, R.caida, abrir(i, R.arpegio.length)));
    }

    whoosh(puntos, w) {
      const p = this.salida('whoosh', w.pan[0]), g = this.ganancia(0, p), bp = this.filtro('bandpass', w.frec[0], g, w.q);
      puntos.forEach(({ t, v, pos }, i) => {
        const fija = i ? 'linearRampToValueAtTime' : 'setValueAtTime';
        g.gain[fija](w.gan * Math.pow(v, w.potencia), t);
        bp.frequency[fija](w.frec[0] + (w.frec[1] - w.frec[0]) * v, t);
        p.pan[fija](w.pan[0] + (w.pan[1] - w.pan[0]) * pos, t);
      });
      const t0 = puntos[0].t, fin = puntos[puntos.length - 1].t + EPS;
      this.fuenteRuido(bp, t0, fin, t0);
      this.fuenteRuido(this.filtro('bandpass', w.cuerpo, g), t0, fin, t0 * 2);
      return g.gain;
    }
  }
  return Banda;
}

function curvaCss(texto, nombradas, iteraciones) {
  const m = /cubic-bezier\(([^)]+)\)/.exec(texto || ''), def = m ? m[1].split(',').map(Number) : nombradas[texto];
  if (!def) return u => u;
  const [x1, y1, x2, y2] = def, b = (a, c, s) => 3 * (1 - s) * (1 - s) * s * a + 3 * (1 - s) * s * s * c + s * s * s;
  return x => {
    let lo = 0, hi = 1;
    for (let i = 0; i < iteraciones; i++) { const s = (lo + hi) / 2; if (b(x1, x2, s) < x) lo = s; else hi = s; }
    return b(y1, y2, (lo + hi) / 2);
  };
}

/* recorrido 0..1 y rapidez relativa de una animación, desde sus keyframes y easings reales */
function perfilAnimacion(anim, A) {
  const ef = anim.effect, kf = ef.getKeyframes(), dur = ef.getComputedTiming().duration;
  const curva = t => curvaCss(t, A.easings, A.biseccion), global = curva(ef.getTiming().easing);
  const caja = ef.target && ef.target.parentElement, ancho = (caja && caja.clientWidth) || 1;
  const pose = kf.map(k => {
    const s = /scale\(([^)]+)\)/.exec(k.transform || ''), t = /translate\(([-\d.]+)px,\s*([-\d.]+)px\)/.exec(k.transform || '');
    return s && t ? { ls: Math.log(parseFloat(s[1])), x: parseFloat(t[1]) / ancho, y: parseFloat(t[2]) / ancho } : null;
  });
  const pesos = kf.slice(1).map((k, i) => {
    const a = pose[i], b = pose[i + 1];
    return a && b ? Math.abs(b.ls - a.ls) + Math.hypot(b.x - a.x, b.y - a.y) : 1;
  });
  const acum = pesos.reduce((a, w) => [...a, a[a.length - 1] + w], [0]), total = acum[acum.length - 1] || 1;
  const posicion = t => {
    const e = global(t);
    let k = kf.length - 2;
    while (k > 0 && e < kf[k].computedOffset) k--;
    const o0 = kf[k].computedOffset, o1 = kf[k + 1].computedOffset;
    return (acum[k] + pesos[k] * curva(kf[k].easing)((e - o0) / (o1 - o0))) / total;
  };
  const n = A.muestras, pos = Array.from({ length: n + 1 }, (_, i) => posicion(i / n));
  const vel = pos.map((p, i) => Math.abs(pos[Math.min(i + 1, n)] - pos[Math.max(i - 1, 0)]));
  const vmax = Math.max(...vel) || 1;
  return { dur, muestras: pos.map((p, i) => ({ f: i / n, v: vel[i] / vmax, pos: p })) };
}

function instalar(D) {
  const G = D.general, Banda = crearMotor(D);
  const caracterDe = id => D.bloques.find(([prefijo]) => (id || '').startsWith(prefijo))[1];
  const pulsoDe = nombre => 60 / D.caracteres[nombre].tempo;
  const dbALin = db => Math.pow(10, db / DB_POR_DECADA);
  E.volumen = G.volumenInicial;

  const silencio = () => {
    const b = document.body;
    return (typeof quieto === 'function' && quieto()) || b.classList.contains('captura') || b.classList.contains('guion') || matchMedia('print').matches;
  };

  function sostener(param, t) {
    if (param.cancelAndHoldAtTime) param.cancelAndHoldAtTime(t);
    else { param.cancelScheduledValues(t); param.setValueAtTime(param.value, t); }
  }

  function aplicarVolumen() {
    const v = E.mudo || silencio() ? 0 : E.volumen;
    if (v === E.objetivo) return;
    E.objetivo = v;
    const g = E.banda.volumen.gain, ahora = E.ctx.currentTime;
    sostener(g, ahora);
    g.setTargetAtTime(v, ahora, G.tauVolumen);
    console.debug(`[devlog] sonido.aplicarVolumen objetivo=${v.toFixed(4)}`);
  }

  function cambiarVolumen(dir, db) {
    const min = dbALin(G.volumenMinDb);
    if (dir > 0) { E.volumen = E.volumen <= 0 ? min : Math.min(G.volumenMax, E.volumen * dbALin(db)); E.mudo = false; }
    else if (E.volumen / dbALin(db) < min) { E.volumen = 0; E.mantener = null; }
    else E.volumen /= dbALin(db);
    aplicarVolumen();
    mostrar();
  }

  function rampaVolumen() {
    const M = E.mantener, ahora = performance.now();
    if (!M) return;
    const dt = (ahora - M.ultimo) / MS_POR_S;
    M.ultimo = ahora;
    if (ahora < M.desde || ahora - M.repeticion < G.esperaRepeticion * MS_POR_S) return;
    console.debug(`[devlog] sonido.rampaVolumen dir=${M.dir} db=${(G.rampaDbS * dt).toFixed(2)}`);
    cambiarVolumen(M.dir, G.rampaDbS * dt);
  }

  function tick() {
    if (!E.ctx) return;
    aplicarVolumen();
    rampaVolumen();
    const ahora = E.ctx.currentTime;
    if (E.tSig < ahora) E.tSig = ahora + G.arranque;
    while (E.tSig < ahora + G.adelanto) {
      if (E.pendiente !== E.actual) {
        console.debug(`[devlog] sonido.tick.cambio de=${E.actual} a=${E.pendiente} t=${E.tSig.toFixed(3)}`);
        if (E.actual === D.remate.desde && E.pendiente === D.remate.hacia) E.banda.remate(E.tSig, pulsoDe(E.actual));
        E.actual = E.pendiente; E.n = 0;
      }
      E.tSig += E.banda.compas(E.actual, E.n++, E.tSig);
    }
  }

  function aContexto(perf) {
    const ts = E.ctx.getOutputTimestamp ? E.ctx.getOutputTimestamp() : {};
    if (ts.performanceTime) return ts.contextTime + (perf - ts.performanceTime) / MS_POR_S;
    return E.ctx.currentTime + (perf - performance.now()) / MS_POR_S;
  }

  function sonarAnimacion(anim, w) {
    anim.ready.then(seguro(() => {
      const { dur, muestras } = perfilAnimacion(anim, D.animacion);
      const inicio = anim.startTime - document.timeline.currentTime + performance.now(), ahora = E.ctx.currentTime;
      const puntos = muestras.map(m => ({ ...m, t: aContexto(inicio + m.f * dur) })).filter(m => m.t > ahora);
      if (puntos.length < 2) { console.debug('[devlog] sonido.sonarAnimacion.tarde'); return; }
      if (E.whoosh) { sostener(E.whoosh, ahora); E.whoosh.setTargetAtTime(0, ahora, w.corte); }
      E.whoosh = E.banda.whoosh(puntos, w);
      const pico = muestras.reduce((a, m) => (m.v > a.v ? m : a)), picoPerf = inicio + pico.f * dur;
      E.bufffs = [...E.bufffs.slice(1 - G.historialBufff), { tipo: w.tipo, picoPerf, picoCtx: aContexto(picoPerf), inicioPerf: inicio, dur }];
      console.debug(`[devlog] sonido.sonarAnimacion dur_ms=${Math.round(dur)} pico_ms=${Math.round(pico.f * dur)} puntos=${puntos.length}`);
    })).catch(() => null);
  }

  const rotulo = () => (E.mudo || E.volumen <= 0 ? '♪ silencio · M · +'
    : `♪ ${Math.round(DB_POR_DECADA * Math.log10(E.volumen))} dB · M silencia · + −`);
  function mostrar() {
    E.indicador.textContent = rotulo();
    E.indicador.classList.add('ve');
    clearTimeout(E.indicador.oculta);
    E.indicador.oculta = setTimeout(() => E.indicador.classList.remove('ve'), G.indicadorMs);
  }

  function crearIndicador() {
    const st = document.createElement('style');
    st.textContent = '#sonido{position:fixed;right:14px;bottom:30px;font:500 12px var(--tec,sans-serif);letter-spacing:.08em;color:#8795a1;z-index:40;opacity:0;transition:opacity .4s;pointer-events:none}'
      + '#sonido.ve{opacity:.7}body.captura #sonido,body.guion #sonido{display:none}@media print{#sonido{display:none!important}}';
    document.head.appendChild(st);
    E.indicador = document.createElement('div');
    E.indicador.id = 'sonido';
    E.indicador.setAttribute('aria-hidden', 'true');
    document.body.appendChild(E.indicador);
  }

  function arrancar() {
    if (E.ctx || silencio()) return;
    const Ctx = window.AudioContext || window.webkitAudioContext;
    E.ctx = new Ctx();
    E.banda = new Banda(E.ctx, E.ctx.destination, 0);
    const v = E.banda.volumen.gain, ahora = E.ctx.currentTime;
    v.setValueAtTime(0, ahora);
    v.linearRampToValueAtTime(E.volumen, ahora + G.fundidoEntrada);
    E.objetivo = E.volumen;
    const activa = document.querySelector('#deck .slide.activa');
    E.pendiente = E.pendiente || caracterDe(activa && activa.id);
    E.tSig = ahora + G.arranque;
    if (E.ctx.state !== 'running') E.ctx.resume().catch(fallar);
    E.reloj = setInterval(seguro(tick), G.tickMs);
    crearIndicador();
    mostrar();
    console.debug(`[devlog] sonido.arrancar estado=${E.ctx.state} caracter=${E.pendiente}`);
  }

  const animacionDe = el => (el && el.getAnimations ? el.getAnimations().pop() : null);

  function alCambiar(slide, anterior) {
    E.pendiente = caracterDe(slide && slide.id);
    if (!E.ctx || silencio() || anterior === undefined || anterior === slide) return;
    const anim = animacionDe(document.querySelector(D.animacion.cruce));
    if (anim) sonarAnimacion(anim, D.whoosh.cruce);
  }

  function alTour(slide, quietoTour) {
    if (!E.ctx || quietoTour || silencio() || !slide) return;
    const anim = animacionDe(slide.querySelector(D.animacion.tour));
    if (anim) sonarAnimacion(anim, D.whoosh.tour);
  }

  const DIRECCION = { '+': 1, '=': 1, '-': -1, '_': -1 };
  function teclas(e) {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    arrancar();
    if (!E.ctx) return;
    const dir = DIRECCION[e.key], ahora = performance.now();
    if (e.key === 'm' || e.key === 'M') { E.mudo = !E.mudo; aplicarVolumen(); mostrar(); return; }
    if (!dir) return;
    cambiarVolumen(dir, G.pasoVolumenDb);
    if (e.repeat && E.mantener) E.mantener.repeticion = ahora;
    else E.mantener = { dir, desde: ahora + G.retardoRampa * MS_POR_S, ultimo: ahora, repeticion: -Infinity };
  }

  function soltar(e) { if (!e || DIRECCION[e.key]) E.mantener = null; }

  function envolver(nombre, gancho) {
    const original = window[nombre];
    if (typeof original !== 'function') return;
    const g = seguro(gancho);
    window[nombre] = function (...a) { const r = original.apply(this, a); g(...a); return r; };
  }

  window.Sonido = { Banda, datos: D, caracterDe, perfilAnimacion,
    estado: () => ({ activo: !!E.ctx && !E.roto, roto: E.roto, contexto: E.ctx && E.ctx.state, ganancia: E.banda && E.banda.volumen.gain.value,
                     volumen: E.volumen, caracter: E.actual, mudo: E.mudo, bufffs: E.bufffs }) };
  envolver('movimientoCampo', alCambiar);
  envolver('tourEntrar', alTour);
  addEventListener('keydown', seguro(teclas), true);
  addEventListener('keyup', seguro(soltar), true);
  addEventListener('blur', seguro(() => soltar()));
  addEventListener('pointerdown', seguro(arrancar), true);
}

try {
  if (typeof SONIDO_DATOS === 'object' && (window.AudioContext || window.webkitAudioContext)) instalar(SONIDO_DATOS);
} catch (e) { fallar(e); }
})();
