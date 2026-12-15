const SONIDO_DATOS = {
  _uso: 'datos de la banda sonora procedural, leídos por sonido.js: fondo alegre y luminoso bajo la voz, sin melodía principal',
  _unidades: {
    tempo: 'pulsos por minuto', raiz: 'nota MIDI', acordes: 'semitonos sobre la raíz', brillo: 'Hz (corte del pad)',
    bajo: '[pulso, duración en pulsos, octava opcional en semitonos] desde el inicio del compás',
    ostinato: '[pulso, índice en las notas del acorde ordenadas, +12 al pasar del último]',
    campanas: '[pulso, grado de la escala]', gan: 'ganancia lineal', caida: 's', paso: 'pulsos', frec: 'Hz', tiempos: 's',
    pan: '-1 izquierda, 1 derecha', voz: 'Hz y dB del hueco para la voz', volumen: 'dB por pulsación y por segundo mantenido'
  },
  general: {
    pulsosCompas: 4, adelanto: 0.25, tickMs: 25, arranque: 0.1, fundidoEntrada: 3, tauVolumen: 0.05,
    volumenInicial: 0.3, pasoVolumenDb: 4, volumenMinDb: -40, rampaDbS: 12, retardoRampa: 0.3, esperaRepeticion: 0.15, volumenMax: 1,
    indicadorMs: 2200, historialBufff: 8, tauPorLiberacion: 4, colaFin: 1.5, midiLa: 69, hzLa: 440, octava: 12, ruidoS: 2
  },
  escalas: {
    mayor: [0, 2, 4, 5, 7, 9, 11],
    pentatonica: [0, 2, 4, 7, 9],
    lidia: [0, 2, 4, 6, 7, 9, 11],
    mixolidia: [0, 2, 4, 5, 7, 9, 10]
  },
  bloques: [['portada', 'portada'], ['mapa', 'indice'], ['b1-', 'b1'], ['b2-evitar', 'b2evitar'], ['b2-cascada', 'b2control'],
            ['b2-control', 'b2control'], ['b2-', 'b2'], ['b3-', 'b3'], ['conclusiones', 'cierre'], ['', 'anexos']],
  caracteres: {
    portada: {
      _animo: 'amanecer sobre el campo, despegamos', modo: 'Re mayor (jónico)', progresion: 'I-V/3-vi7-IV(add9)',
      tempo: 100, raiz: 50, escala: 'pentatonica', brillo: 2400,
      acordes: [{ bajo: -12, pad: [0, 7, 14, 16] }, { bajo: -13, pad: [7, 14, 21, 23] },
                { bajo: -3, pad: [4, 9, 12, 19] }, { bajo: -7, pad: [5, 9, 12, 19] }],
      capas: {
        pad: 0.07,
        bajo: { gan: 0.06, golpes: [[0, 0.4], [0.75, 0.2, 12], [1.5, 0.4], [2, 0.4], [2.75, 0.2, 12], [3.5, 0.4]] },
        ostinato: { gan: 0.03, octava: 24, caida: 0.35, golpes: [[0, 0], [0.5, 1], [1.5, 3], [2, 0], [2.5, 1], [3.5, 3]] },
        shaker: { gan: 0.012, paso: 0.5, acentos: [0.4, 1] }
      }
    },
    indice: {
      _animo: 'expectante y ligero: preparados, listos', modo: 'Re mayor (jónico)', progresion: 'IV(add9)-Vsus4-V-I(add9)',
      tempo: 96, raiz: 50, escala: 'pentatonica', brillo: 2000,
      acordes: [{ bajo: -7, pad: [5, 9, 12, 19] }, { bajo: -5, pad: [2, 7, 12, 19] },
                { bajo: -5, pad: [2, 7, 11, 19] }, { bajo: -12, pad: [0, 7, 14, 16] }],
      capas: {
        pad: 0.07,
        bajo: { gan: 0.05, golpes: [[0, 1.5], [2, 1.5]] },
        ostinato: { gan: 0.026, octava: 24, caida: 0.3, golpes: [[0, 1], [1, 1], [2, 1], [3, 2]] },
        shaker: { gan: 0.008, paso: 1, acentos: [1] }
      }
    },
    b1: {
      _animo: 'enérgico y constructivo: montamos el avión', modo: 'Sol mayor (jónico)', progresion: 'I(6/9)-iii7-IV(add9)-V(add9)',
      tempo: 104, raiz: 55, escala: 'mayor', brillo: 2000,
      acordes: [{ bajo: -12, pad: [-5, 4, 9, 14] }, { bajo: -8, pad: [-1, 2, 7, 11] },
                { bajo: -7, pad: [-3, 0, 7, 12] }, { bajo: -5, pad: [-1, 2, 7, 9] }],
      capas: {
        pad: 0.065,
        bajo: { gan: 0.06, golpes: [[0, 0.4], [0.5, 0.3, 12], [1, 0.4], [1.5, 0.3, 12], [2, 0.4], [2.5, 0.3, 12], [3, 0.4], [3.5, 0.3, 12]] },
        ostinato: { gan: 0.03, octava: 24, caida: 0.3, golpes: [[0, 0], [0.75, 2], [1.5, 1], [2, 0], [2.75, 2], [3.5, 1]] },
        shaker: { gan: 0.012, paso: 0.5, acentos: [0.5, 1] }
      }
    },
    b2: {
      _animo: 'juguetón y preciso: el avión piensa', modo: 'La mayor (jónico)', progresion: 'I(add9)-V/3-vi7-IV(add9)',
      tempo: 108, raiz: 45, escala: 'mayor', brillo: 2200,
      acordes: [{ bajo: 0, pad: [7, 14, 16, 19] }, { bajo: -1, pad: [7, 14, 19, 21] },
                { bajo: -3, pad: [7, 12, 16, 21] }, { bajo: -7, pad: [9, 12, 17, 19] }],
      capas: {
        pad: 0.06,
        bajo: { gan: 0.055, golpes: [[0, 0.4], [1.5, 0.4], [2.5, 0.4], [3, 0.25, 12]] },
        ostinato: { gan: 0.026, octava: 24, caida: 0.22, golpes: [[0, 0], [0.25, 2], [0.5, 1], [0.75, 3], [1.5, 2], [1.75, 1],
                                                                  [2, 0], [2.25, 2], [2.5, 1], [2.75, 3], [3.5, 2], [3.75, 1]] },
        shaker: { gan: 0.01, paso: 0.25, acentos: [0.3, 0.6, 0.3, 1] }
      }
    },
    b2evitar: {
      _animo: 'un giro de suspense que resuelve enseguida', modo: 'La mayor, sus4 que resuelven', progresion: 'Isus4-I-Vsus4-V',
      tempo: 108, raiz: 45, escala: 'mayor', brillo: 2200,
      acordes: [{ bajo: 0, pad: [7, 12, 17, 19] }, { bajo: 0, pad: [7, 12, 16, 19] },
                { bajo: -5, pad: [7, 12, 14, 19] }, { bajo: -5, pad: [7, 11, 14, 19] }],
      capas: {
        pad: 0.065,
        bajo: { gan: 0.055, golpes: [[0, 0.4], [1, 0.4], [2, 0.4], [3, 0.4]] },
        ostinato: { gan: 0.026, octava: 24, caida: 0.22, golpes: [[0, 0], [0.5, 2], [1, 1], [1.5, 2], [2, 0], [2.5, 2], [3, 1], [3.5, 3]] },
        shaker: { gan: 0.008, paso: 0.5, acentos: [0.4, 1] }
      }
    },
    b2control: {
      _animo: 'ordenado y en marcha: el control funciona', modo: 'La mayor (jónico)', progresion: 'I-IV/I-V-I',
      tempo: 112, raiz: 45, escala: 'mayor', brillo: 2200,
      acordes: [{ bajo: 0, pad: [7, 14, 16, 19] }, { bajo: 0, pad: [9, 12, 17, 19] },
                { bajo: -5, pad: [7, 11, 14, 19] }, { bajo: 0, pad: [7, 14, 16, 19] }],
      capas: {
        pad: 0.06,
        bajo: { gan: 0.055, golpes: [[0, 0.4], [0.5, 0.3], [1, 0.4], [1.5, 0.3], [2, 0.4], [2.5, 0.3], [3, 0.4], [3.5, 0.3, 12]] },
        ostinato: { gan: 0.026, octava: 24, caida: 0.22, golpes: [[0, 0], [0.5, 1], [1, 2], [1.5, 1], [2, 0], [2.5, 1], [3, 2], [3.5, 1]] },
        shaker: { gan: 0.01, paso: 0.5, acentos: [0.5, 1] }
      }
    },
    b3: {
      _animo: 'aireado y luminoso, la telemetría como un juego', modo: 'Mi lidio', progresion: 'I(add9)-II/I-IV(add9)-V6',
      tempo: 96, raiz: 40, escala: 'pentatonica', brillo: 2800,
      acordes: [{ bajo: 0, pad: [19, 26, 28, 31] }, { bajo: 0, pad: [18, 21, 26, 28] },
                { bajo: 5, pad: [21, 24, 29, 31] }, { bajo: 7, pad: [19, 23, 26, 28] }],
      capas: {
        pad: 0.065,
        bajo: { gan: 0.055, golpes: [[0, 0.5], [1.5, 0.25, 12], [2, 0.5], [3.5, 0.25, 12]] },
        campanas: { gan: 0.02, octava: 36, razon: 2, caida: 0.9, golpes: [[0.5, 0], [1, 2], [1.75, 4], [2.5, 2], [3, 1]] }
      }
    },
    cierre: {
      _animo: 'triunfal pero suave, cierra en alto', modo: 'Re mayor (jónico)', progresion: 'IV-V-iii7-vi7-IV-V-I-I',
      tempo: 100, raiz: 50, escala: 'pentatonica', brillo: 2400,
      acordes: [{ bajo: -7, pad: [5, 9, 12, 19] }, { bajo: -5, pad: [2, 7, 11, 19] }, { bajo: -8, pad: [4, 7, 11, 14] },
                { bajo: -3, pad: [4, 9, 12, 19] }, { bajo: -7, pad: [5, 9, 12, 19] }, { bajo: -5, pad: [2, 7, 11, 19] },
                { bajo: -12, pad: [0, 7, 14, 16] }, { bajo: -12, pad: [0, 7, 14, 16] }],
      capas: {
        pad: 0.07,
        bajo: { gan: 0.06, golpes: [[0, 0.4], [0.75, 0.2, 12], [1.5, 0.4], [2, 0.4], [2.75, 0.2, 12], [3.5, 0.4]] },
        ostinato: { gan: 0.03, octava: 24, caida: 0.35, golpes: [[0, 0], [0.5, 1], [1.5, 3], [2, 0], [2.5, 1], [3.5, 3]] },
        shaker: { gan: 0.012, paso: 0.5, acentos: [0.4, 1] }
      }
    },
    anexos: {
      _animo: 'ligero y tranquilo', modo: 'Re mayor (jónico)', progresion: 'I(add9)-IV(add9)/I',
      tempo: 92, raiz: 50, escala: 'pentatonica', brillo: 1800,
      acordes: [{ bajo: -12, pad: [0, 7, 14, 16] }, { bajo: -12, pad: [5, 9, 12, 19] }],
      capas: {
        pad: 0.06,
        bajo: { gan: 0.035, golpes: [[0, 2], [2, 2]] },
        ostinato: { gan: 0.018, octava: 24, caida: 0.4, golpes: [[0, 0], [1.5, 2], [3, 1]] }
      }
    }
  },
  remate: { desde: 'cierre', hacia: 'anexos', raiz: 50, bajo: -12, pad: [0, 7, 12, 16, 19, 24], gan: 0.08, compases: 2, gBajo: 0.05,
            arpegio: [24, 28, 31, 36, 40], paso: 0.5, campana: 0.02, razon: 3.5, caida: 2.2, brillo: 2600 },
  animacion: {
    cruce: '#cruce svg', tour: '.tour-capa', muestras: 120, biseccion: 30,
    easings: { ease: [0.25, 0.1, 0.25, 1], 'ease-in': [0.42, 0, 1, 1], 'ease-out': [0, 0, 0.58, 1], 'ease-in-out': [0.42, 0, 0.58, 1] }
  },
  whoosh: {
    cruce: { tipo: 'cruce', gan: 0.12, q: 1.4, frec: [1500, 5000], potencia: 1.5, pan: [-0.8, 0.8], cuerpo: 220, corte: 0.03 },
    tour: { tipo: 'tour', gan: 0.07, q: 1.8, frec: [1400, 4000], potencia: 1.5, pan: [0.4, -0.4], cuerpo: 180, corte: 0.03 }
  },
  envios: { pad: [0.5, 0], bajo: [0.1, 0], ostinato: [0.3, 0.3], campana: [0.5, 0.4], shaker: [0.15, 0], whoosh: [0.25, 0] },
  nivelCapa: { musica: 1.3, bajo: 0.7, ostinato: 1.8, whoosh: 0.8 },
  voz: { centro: 950, q: 0.35, db: -12 },
  limitador: { threshold: -9, knee: 0, ratio: 20, attack: 0.002, release: 0.2 },
  corteGraves: 32,
  reverb: { segundos: 3, rt60: 2.4, predelay: 0.02, nivel: 0.45, claro: 0.55, oscuro: 0.06, db60: 6.91 },
  eco: { max: 2, pulsos: 0.75, realimentacion: 0.28, corte: 3000, nivel: 0.18 },
  voces: {
    pad: { ataque: 1.5, liberacion: 2.5, desafino: [-7, 7], brillo0: 0.6, apertura: 0.7 },
    bajo: { ataque: 0.01, liberacion: 0.12, corte: 500, sostenido: 0.6, caida: 0.15 },
    mazo: { ataque: 0.003, armonico: 0.3, razon: 3.93, caidaArmonico: 0.3, pan: 0.3 },
    campana: { ataque: 0.003, indice: 0.8, pan: 0.5 },
    shaker: { corte: 7000, ataque: 0.002, tau: 0.02, fin: 0.12, pan: 0.3 }
  }
};
