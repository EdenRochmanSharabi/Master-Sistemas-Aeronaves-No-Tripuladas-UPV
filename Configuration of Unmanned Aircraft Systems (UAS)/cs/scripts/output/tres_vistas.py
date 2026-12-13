"""Figura TikZ de las tres vistas acotadas a la misma escala: una imagen por vista, formas de core y una cota por valor, con su macro."""
import math
import sys
import time

from output.figuras import c
from output.latex import nombre_macro, numero_tex

CM_POR_M = 100
BYTE = 255
HORIZONTAL, VERTICAL = "h", "v"
SEGMENTO = " to "
VISTAS = ("frontal", "planta", "lateral")


def _punto(p):
    return f"({c(p[0])},{c(p[1])})"


class FiguraTresVistas:
    """Vista frontal, planta (morro arriba) y alzado lateral izquierdo (morro a la izquierda), cada una en su tikzpicture."""

    def __init__(self, diseno, contornos, equipos, config):
        self._d, self._k, self._e, self._cfg = diseno, contornos, equipos, config

    def _forma(self, forma):
        estilo = self._cfg["estilos_forma"][forma.estilo]
        if len(forma.puntos) == 1:
            return rf"\draw[{estilo}] {_punto(forma.puntos[0])} circle[radius={c(self._cfg['radios_punto'][forma.estilo])}];"
        cierre = f"{SEGMENTO}cycle" if forma.cerrada else ""
        return rf"\draw[{estilo}] {SEGMENTO.join(_punto(p) for p in forma.puntos)}{cierre};"

    def _frontal(self):
        k, v = self._k, self._d.numero
        y_b, semivia = k.y_botalon, v("via_tren") / 2
        return [
            ("envergadura", (-k.semi, k.z_ala_en(k.semi)), (k.semi, k.z_ala_en(k.semi)), HORIZONTAL, k.z_vertice, 1),
            ("separacion_botalones", (-y_b, k.z_botalon), (y_b, k.z_botalon), HORIZONTAL, k.z_suelo, -1),
            ("via_tren", (-semivia, k.z_suelo), (semivia, k.z_suelo), HORIZONTAL, k.z_suelo, -1),
        ]

    def _planta(self):
        k, v = self._k, self._d.numero
        x5, cola = v("abscisa_sonda_cinco_orificios"), v("borde_salida_cola")
        ba_t, y_m, y_b = k.borde_ataque(k.semi), v("estacion_cuerda_media"), k.y_botalon
        salida = lambda eta: -(k.borde_ataque(eta * k.semi) + k.cuerda(eta * k.semi))
        mando = lambda ident, a, b: (ident, (a * k.semi, salida(a)), (b * k.semi, salida(b)), HORIZONTAL, salida(a), -1)
        return [
            ("longitud_total", (0, -x5), (-y_b, -cola), VERTICAL, -k.semi, -1),
            ("longitud_mastil", (0, -x5), (0, 0), VERTICAL, 0, 1),
            ("posicion_centro_aerodinamico_ala", (0, 0), (0, -k.x_ca), VERTICAL, -y_b, -1),
            ("brazo_cola", (0, -k.x_ca), (0, -k.x_ca_cola), VERTICAL, -y_b, -1),
            ("cuerda_punta", (k.semi, -ba_t), (k.semi, -ba_t - k.cuerda(k.semi)), VERTICAL, k.semi, 1),
            ("cuerda_media", (-y_m, -k.borde_ataque(y_m)), (-y_m, -k.borde_ataque(y_m) - k.cuerda(y_m)), VERTICAL, -y_m, 0),
            mando("envergadura_flap_interior", v("inicio_flap"), v("fin_flap_interior")),
            mando("envergadura_flap_exterior", v("inicio_flap_exterior"), v("fin_flap")),
            mando("envergadura_aleron", v("inicio_aleron"), v("fin_aleron")),
            ("cuerda_raiz_cola", (y_b, -k.borde_ataque_cola(y_b)), (y_b, -k.borde_ataque_cola(y_b) - k.cuerda_cola(y_b)), VERTICAL, y_b, 1),
        ]

    def _lateral(self):
        k, v = self._k, self._d.numero
        x_m, x_n, x_d, x_h = v("abscisa_tren_principal"), v("abscisa_rueda_delantera"), v("abscisa_diametro_maximo"), v("abscisa_helice")
        ba_r, c_r, cola = k.borde_ataque(0), v("cuerda_raiz"), v("borde_salida_cola")
        tope_ala = k.z_ala + max(z for _, z in k.perfil_ala()) * c_r
        z_tapa = v("altura_contenedor") + v("diametro_contenedor") / 2

        def tapa(ident, centro, longitud, signo, nivel):
            x0, x1 = centro - longitud / 2, centro + longitud / 2
            return (ident, (x0, signo * k.radio_en(x0)), (x1, signo * k.radio_en(x1)), HORIZONTAL, nivel, signo)

        punta = k.borde_ataque_cola(0)
        return [
            ("longitud_gondola", (0, 0), (k.longitud, -k.radio_en(k.longitud)), HORIZONTAL, k.z_suelo, -1),
            ("batalla", (x_n, k.z_suelo), (x_m, k.z_suelo), HORIZONTAL, k.z_suelo, -1),
            ("diametro_fuselaje", (x_d, -k.radio), (x_d, k.radio), VERTICAL, x_d, 0),
            ("cuerda_raiz", (ba_r, k.z_ala), (ba_r + c_r, k.z_ala), HORIZONTAL, tope_ala, 1),
            ("diametro_helice", (x_h, k.z_helice - k.r_helice), (x_h, k.z_helice + k.r_helice), VERTICAL, x_h, 1),
            ("holgura_suelo_helice", (x_h, k.z_helice - k.r_helice), (x_h, k.z_suelo), VERTICAL, x_h, 1),
            ("altura_total", (cola, k.z_suelo), (v("abscisa_luz_cola"), k.z_vertice), VERTICAL, cola, 1),
            ("cuerda_punta_cola", (punta, k.z_vertice), (punta + k.cuerda_cola(0), k.z_vertice), HORIZONTAL, k.z_vertice, 1),
            ("distancia_sonda_thr", (v("abscisa_sonda_thr"), 0), (0, 0), HORIZONTAL, k.radio, 1),
            tapa("longitud_bodega_bateria", v("abscisa_bateria"), v("longitud_bodega_bateria"), -1, k.z_suelo),
            tapa("longitud_bodega_carga", v("abscisa_carga_util"), v("longitud_bodega_carga"), -1, k.z_suelo),
            tapa("longitud_compuerta_avionica", v("abscisa_avionica"), v("longitud_compuerta_avionica"), 1, k.radio),
            ("longitud_contenedor", (v("abscisa_paracaidas") - v("longitud_contenedor") / 2, z_tapa),
             (v("abscisa_paracaidas") + v("longitud_contenedor") / 2, z_tapa), HORIZONTAL, z_tapa, 1),
        ]

    def _angulos(self):
        """(ident, vista, vertice, angulo inicial, angulo final) de cada cota angular, en grados de la vista."""
        k, v = self._k, self._d.numero
        ba_r = k.borde_ataque(0)
        return [
            ("diedro_cola", "frontal", (k.y_botalon, k.z_botalon), -v("diedro_cola"), 0),
            ("flecha_borde_ataque", "planta", (0, -ba_r), -v("flecha_borde_ataque"), 0),
            ("angulo_toque_cola", "lateral", (v("abscisa_tren_principal"), k.z_suelo), 0, v("angulo_toque_cola")),
        ]

    def _texto(self, ident, unidad):
        cfg = self._cfg["cotas"][ident]
        return rf"{cfg['simbolo']}\,=\,\{nombre_macro(ident)}{unidad}"

    def _cota(self, ident, p1, p2, orientacion, referencia, signo):
        cfg = self._cfg["cotas"][ident]
        nivel = referencia + signo * cfg["separacion"]
        eje = 1 if orientacion == HORIZONTAL else 0
        extremos = [list(p) for p in (p1, p2)]
        for e in extremos:
            e[eje] = nivel
        exceso = [list(e) for e in extremos]
        for e in exceso:
            e[eje] += signo * self._cfg["exceso_referencia"]
        estilo = "cotaDetalle" if cfg.get("detalle") else "cotaPrincipal"
        nodo = rf"node[{estilo}, textoCota, {cfg['texto']}] {{{self._texto(ident, rf'\,{self._d.valor(ident).unidad}')}}}"
        a, b = (_punto(e) for e in extremos)
        trazos = [rf"\draw[cota, {estilo}] {a}{SEGMENTO}{b};"]
        if signo:
            trazos.append(rf"\draw[referencia, {estilo}] {_punto(p1)}{SEGMENTO}{_punto(exceso[0])} {_punto(p2)}{SEGMENTO}{_punto(exceso[1])};")
        if "guia" in cfg:
            medio = ((extremos[0][0] + extremos[1][0]) / 2, (extremos[0][1] + extremos[1][1]) / 2)
            fin = _punto((medio[0] + cfg["guia"][0], medio[1] + cfg["guia"][1]))
            trazos.append(rf"\draw[guia, {estilo}] {_punto(medio)}{SEGMENTO}{fin};")
            rotulo = rf"\path {a}{SEGMENTO}{b} {fin} {nodo};"
        else:
            rotulo = rf"\path {a}{SEGMENTO}{nodo} {b};"
        print(f"{time.strftime('%H:%M:%S')} [devlog] tres_vistas.FiguraTresVistas._cota ident={ident} guia={'guia' in cfg} referencia={bool(signo)}", file=sys.stderr)
        return trazos, rotulo

    def _angulo(self, ident, vertice, inicio, fin):
        cfg = self._cfg["cotas"][ident]
        radio = cfg["radio"]
        estilo = "cotaDetalle" if cfg.get("detalle") else "cotaPrincipal"
        rayos = [(vertice[0] + cfg["rayo"] * math.cos(math.radians(a)), vertice[1] + cfg["rayo"] * math.sin(math.radians(a))) for a in (inicio, fin)]
        arranque = (vertice[0] + radio * math.cos(math.radians(inicio)), vertice[1] + radio * math.sin(math.radians(inicio)))
        arco = rf"{_punto(arranque)} arc[start angle={c(inicio)}, end angle={c(fin)}, radius={c(radio)}]"
        trazos = [rf"\draw[referencia, {estilo}] {_punto(rayos[0])}{SEGMENTO}{_punto(vertice)}{SEGMENTO}{_punto(rayos[1])};", rf"\draw[cotaAngulo, {estilo}] {arco};"]
        return trazos, rf"\path {arco} node[{estilo}, textoCota, {cfg['texto']}] {{{self._texto(ident, r'$^\circ$')}}};"

    def _barra(self):
        cfg, k = self._cfg["barra"], self._k
        x0, y0 = self._d.numero("abscisa_sonda_cinco_orificios"), k.z_suelo - cfg["bajo_suelo"]
        paso = cfg["longitud"] / cfg["divisiones"]
        lineas = [rf"\node[textoEscala, anchor=south west] at {_punto((x0, y0 + cfg['alto'] + cfg['hueco_texto']))} {{{cfg['texto']} 1:{self._cfg['escala']}}};"]
        for i in range(cfg["divisiones"]):
            relleno = cfg["relleno"][i % len(cfg["relleno"])]
            lineas.append(rf"\draw[barraEscala, fill={relleno}] {_punto((x0 + i * paso, y0))} rectangle {_punto((x0 + (i + 1) * paso, y0 + cfg['alto']))};")
        for i in range(cfg["divisiones"] + 1):
            unidad = rf"\,{cfg['unidad']}" if i == cfg["divisiones"] else ""
            lineas.append(rf"\node[textoEscala, anchor=north] at {_punto((x0 + i * paso, y0))} {{{numero_tex(i * paso, cfg['decimales'])}{unidad}}};")
        print(f"{time.strftime('%H:%M:%S')} [devlog] tres_vistas.FiguraTresVistas._barra divisiones={cfg['divisiones']} longitud={cfg['longitud']}", file=sys.stderr)
        return lineas

    def vista(self, vista):
        """Lineas de la tikzpicture de una vista: formas, cotas lineales y angulares, titulo y, en el alzado, la barra de escala."""
        escala = c(CM_POR_M / self._cfg["escala"])
        formas = getattr(self._k, vista)() + getattr(self._e, vista)()
        cotas = getattr(self, f"_{vista}")()
        angulos = [a for a in self._angulos() if a[1] == vista]
        acotado = [self._cota(*d) for d in cotas] + [self._angulo(a[0], *a[2:]) for a in angulos]
        lineas = [rf"\begin{{tikzpicture}}[x={escala}cm, y={escala}cm, {self._cfg['estilos']}]", *(self._forma(f) for f in formas),
                  *(t for trazos, _ in acotado for t in trazos), *(rotulo for _, rotulo in acotado)]
        if vista == "lateral":
            lineas += self._barra()
        titulo = self._cfg["titulos"][vista]
        lineas += [rf"\node[tituloVista, anchor=south west] at (current bounding box.north west) {{{titulo}}};", r"\end{tikzpicture}"]
        print(f"{time.strftime('%H:%M:%S')} [devlog] tres_vistas.FiguraTresVistas.vista vista={vista} formas={len(formas)} cotas={len(cotas) + len(angulos)}", file=sys.stderr)
        return lineas

    def cuerpo(self):
        colores = [rf"\definecolor{{{n}}}{{rgb}}{{{','.join(c(int(h[i:i + 2], 16) / BYTE) for i in range(0, 6, 2))}}}" for n, h in self._cfg["colores"].items()]
        lineas = list(colores)
        for i, vista in enumerate(VISTAS):
            lineas += self.vista(vista) + ([self._cfg["separador_vistas"]] if i < len(VISTAS) - 1 else [])
        return lineas, []
