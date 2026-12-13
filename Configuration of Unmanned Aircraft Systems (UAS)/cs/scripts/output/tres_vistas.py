"""Figura TikZ de las tres vistas acotadas a escala: formas de core.contornos y una linea de cota por valor, con su macro."""
import sys
import time

from output.figuras import c
from output.latex import nombre_macro, numero_tex

CM_POR_M = 100
HORIZONTAL, VERTICAL = "h", "v"
SEGMENTO = " to "


def _punto(p):
    return f"({c(p[0])},{c(p[1])})"


class FiguraTresVistas:
    """Planta bajo la vista frontal (alineadas en envergadura) y alzado lateral a la derecha de la frontal (alineados en altura)."""

    def __init__(self, diseno, contornos, equipos, config):
        self._d, self._k, self._e, self._cfg = diseno, contornos, equipos, config
        sep = config["separaciones"]
        self._origen = {"frontal": (0, 0), "planta": (0, contornos.z_suelo - sep["frontal_planta"]),
                        "lateral": (diseno.numero("envergadura") / 2 + sep["frontal_lateral"], 0)}

    def _global(self, vista, p):
        ox, oy = self._origen[vista]
        return ox + p[0], oy + p[1]

    def _forma(self, vista, forma):
        estilo = self._cfg["estilos_forma"][forma.estilo]
        puntos = [self._global(vista, p) for p in forma.puntos]
        if len(puntos) == 1:
            return rf"\draw[{estilo}] {_punto(puntos[0])} circle[radius={c(self._cfg['radios_punto'][forma.estilo])}];"
        cierre = f"{SEGMENTO}cycle" if forma.cerrada else ""
        return rf"\draw[{estilo}] {SEGMENTO.join(_punto(p) for p in puntos)}{cierre};"

    def _definiciones(self):
        """(ident, vista, p1, p2, orientacion, referencia, signo) de cada cota en coordenadas de su vista."""
        k, v = self._k, self._d.numero
        semi, semivia, c_h, c_v, h_v = v("envergadura") / 2, v("via_tren") / 2, v("cuerda_cola_horizontal"), v("cuerda_cola_vertical"), v("altura_cola_vertical")
        ba_h, ba_v, ba_r, ba_t, x_m = k.borde_ataque_cola(c_h), k.borde_ataque_cola(c_v), k.borde_ataque(0), k.borde_ataque(semi), v("abscisa_diametro_maximo")
        y_m, semi_h, te_r = v("estacion_cuerda_media"), v("envergadura_cola_horizontal") / 2, ba_r + v("cuerda_raiz")
        return [
            ("envergadura", "frontal", (-semi, k.z_ala), (semi, k.z_ala), HORIZONTAL, h_v, 1),
            ("via_tren", "frontal", (-semivia, k.z_suelo), (semivia, k.z_suelo), HORIZONTAL, k.z_suelo, -1),
            ("diametro_helice", "lateral", (0, -k.r_helice), (0, k.r_helice), VERTICAL, 0, -1),
            ("longitud_total", "lateral", (0, -k.r_helice), (k.longitud, 0), HORIZONTAL, k.z_suelo, -1),
            ("diametro_fuselaje", "lateral", (x_m, -k.radio), (x_m, k.radio), VERTICAL, x_m, 0),
            ("altura_ala", "lateral", (te_r, 0), (te_r, k.z_ala), VERTICAL, te_r, 1),
            ("cuerda_cola_vertical", "lateral", (ba_v, h_v), (ba_v + c_v, h_v), HORIZONTAL, h_v, 1),
            ("altura_cola_vertical", "lateral", (ba_v + c_v, 0), (ba_v + c_v, h_v), VERTICAL, ba_v + c_v, 1),
            ("altura_total", "lateral", (v("abscisa_tren_principal"), k.z_suelo), (ba_v + c_v, h_v), VERTICAL, ba_v + c_v, 1),
            ("posicion_centro_aerodinamico_ala", "planta", (0, 0), (0, -k.x_ca), VERTICAL, 0, -1),
            ("brazo_cola", "planta", (0, -k.x_ca), (0, -k.x_ca_cola), VERTICAL, 0, -1),
            ("cuerda_raiz", "planta", (0, -ba_r), (0, -te_r), VERTICAL, 0, 1),
            ("cuerda_media", "planta", (-y_m, -k.borde_ataque(y_m)), (-y_m, -k.borde_ataque(y_m) - k.cuerda(y_m)), VERTICAL, -y_m, 0),
            ("cuerda_punta", "planta", (semi, -ba_t), (semi, -ba_t - k.cuerda(semi)), VERTICAL, semi, 1),
            ("cuerda_cola_horizontal", "planta", (semi_h, -ba_h), (semi_h, -ba_h - c_h), VERTICAL, semi_h, 1),
            ("envergadura_cola_horizontal", "planta", (-semi_h, -ba_h - c_h), (semi_h, -ba_h - c_h), HORIZONTAL, -k.longitud, -1),
            *self._definiciones_detalles(),
        ]

    def _definiciones_detalles(self):
        k, v = self._k, self._d.numero
        semi = v("envergadura") / 2

        def salida(fraccion):
            return -(k.borde_ataque(fraccion * semi) + k.cuerda(fraccion * semi))

        def mando(ident, inicio, fin):
            return (ident, "planta", (inicio * semi, salida(inicio)), (fin * semi, salida(fin)), HORIZONTAL, salida(inicio), -1)

        def tapa(ident, centro, longitud):
            x0, x1 = centro - longitud / 2, centro + longitud / 2
            return (ident, "lateral", (x0, k.radio_en(x0)), (x1, k.radio_en(x1)), HORIZONTAL, k.radio, 1)

        borde_punta, medio_lado = k.borde_ataque(semi), v("lado_bodega") / 2
        x_c, l_c = v("abscisa_carga_util"), v("longitud_bodega_carga")
        return [
            mando("envergadura_flap", v("inicio_flap"), v("fin_flap")),
            mando("envergadura_aleron", v("inicio_aleron"), v("fin_aleron")),
            ("longitud_botalon", "planta", (semi, -borde_punta), (semi, -v("abscisa_punta_sonda")), VERTICAL, semi, 1),
            ("longitud_bodega_carga", "planta", (medio_lado, -(x_c - l_c / 2)), (medio_lado, -(x_c + l_c / 2)), VERTICAL, medio_lado, 1),
            tapa("longitud_contenedor", v("abscisa_paracaidas"), v("longitud_contenedor")),
        ]

    def _cota(self, ident, vista, p1, p2, orientacion, referencia, signo):
        cfg = self._cfg["cotas"][ident]
        nivel = referencia + signo * cfg["separacion"]
        eje = 1 if orientacion == HORIZONTAL else 0
        extremos = []
        for p in (p1, p2):
            e = list(p)
            e[eje] = nivel
            extremos.append(e)
        exceso = [list(e) for e in extremos]
        for e in exceso:
            e[eje] += signo * self._cfg["exceso_referencia"]
        a, b = (self._global(vista, e) for e in extremos)
        texto = rf"{cfg['simbolo']}\,=\,\{nombre_macro(ident)}\,{self._d.valor(ident).unidad}"
        partes = []
        if signo:
            partes.append(rf"\draw[referencia] {_punto(self._global(vista, p1))}{SEGMENTO}{_punto(self._global(vista, exceso[0]))} "
                          rf"{_punto(self._global(vista, p2))}{SEGMENTO}{_punto(self._global(vista, exceso[1]))};")
        if "guia" in cfg:
            medio = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            fin = (medio[0] + cfg["guia"][0], medio[1] + cfg["guia"][1])
            partes += [rf"\draw[cota] {_punto(a)}{SEGMENTO}{_punto(b)};", rf"\draw[guia] {_punto(medio)}{SEGMENTO}{_punto(fin)} node[{cfg['texto']}] {{{texto}}};"]
        else:
            partes.append(rf"\draw[cota] {_punto(a)}{SEGMENTO}node[{cfg['texto']}] {{{texto}}} {_punto(b)};")
        print(f"{time.strftime('%H:%M:%S')} [devlog] tres_vistas.FiguraTresVistas._cota ident={ident} vista={vista} guia={'guia' in cfg} referencia={bool(signo)}", file=sys.stderr)
        return " ".join(partes)

    def _titulos(self):
        k, semi = self._k, self._d.numero("envergadura") / 2
        anclas = {"frontal": (-semi, k.z_suelo), "planta": (-semi, 0), "lateral": (0, self._d.numero("altura_cola_vertical"))}
        lineas = []
        for vista, t in self._cfg["titulos"].items():
            x, y = self._global(vista, anclas[vista])
            dx, dy = t["desplazamiento"]
            lineas.append(rf"\node[tituloVista, anchor={t['ancla']}] at {_punto((x + dx, y + dy))} {{{t['texto']}}};")
        return lineas

    def _barra(self):
        cfg = self._cfg["barra"]
        x0, y0 = self._global("lateral", (cfg["desde_morro"], self._k.z_suelo - cfg["bajo_suelo"]))
        paso = cfg["longitud"] / cfg["divisiones"]
        lineas = [rf"\node[tituloVista, anchor=south west] at {_punto((x0, y0 + cfg['alto'] + cfg['hueco_texto']))} {{{cfg['texto']} 1:{self._cfg['escala']}}};"]
        for i in range(cfg["divisiones"]):
            relleno = cfg["relleno"][i % len(cfg["relleno"])]
            lineas.append(rf"\draw[barraEscala, fill={relleno}] {_punto((x0 + i * paso, y0))} rectangle {_punto((x0 + (i + 1) * paso, y0 + cfg['alto']))};")
        for i in range(cfg["divisiones"] + 1):
            unidad = rf"\,{cfg['unidad']}" if i == cfg["divisiones"] else ""
            lineas.append(rf"\node[textoEscala, anchor=north] at {_punto((x0 + i * paso, y0))} {{{numero_tex(i * paso, cfg['decimales'])}{unidad}}};")
        print(f"{time.strftime('%H:%M:%S')} [devlog] tres_vistas.FiguraTresVistas._barra divisiones={cfg['divisiones']} longitud={cfg['longitud']}", file=sys.stderr)
        return lineas

    def cuerpo(self):
        escala = c(CM_POR_M / self._cfg["escala"])
        lineas = [rf"\begin{{tikzpicture}}[x={escala}cm, y={escala}cm, {self._cfg['estilos']}]"]
        for vista in ("frontal", "planta", "lateral"):
            formas = getattr(self._k, vista)() + getattr(self._e, vista)()
            lineas += [self._forma(vista, f) for f in formas]
        cotas = self._definiciones()
        lineas += [self._cota(*d) for d in cotas] + self._titulos() + self._barra() + [r"\end{tikzpicture}"]
        print(f"{time.strftime('%H:%M:%S')} [devlog] tres_vistas.FiguraTresVistas.cuerpo cotas={len(cotas)} lineas={len(lineas)}", file=sys.stderr)
        return lineas, []
