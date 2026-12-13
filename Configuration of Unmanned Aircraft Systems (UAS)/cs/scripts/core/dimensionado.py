"""Formulas de dimensionado y de energia del ala fija electrica; cada metodo lee sus entradas por nombre."""
import math
import sys
import time

SEGUNDOS_POR_MINUTO = 60
MINUTOS_POR_HORA = 60
SEGUNDOS_POR_HORA = 3600
METROS_POR_KM = 1000
WH_POR_KWH = 1000
W_POR_KW = 1000
METROS_POR_MILLA_NAUTICA = 1852
PORCENTAJE = 100
GIRO_COMPLETO_TRAMO = math.pi
TRAMOS_POR_IDA_Y_VUELTA = 2
NIVELES = ("nivel_bajo", "nivel_medio", "nivel_alto")


class Hepperle:
    """Ecuaciones 2, 6 y 8 de Hepperle (2012): potencia, tiempo de vuelo y alcance electricos."""

    def __init__(self, gravedad):
        self._g = gravedad

    def potencia(self, masa, velocidad, producto):
        return masa * self._g * velocidad / producto

    def tiempo_min(self, energia_wh, potencia_w):
        return MINUTOS_POR_HORA * energia_wh / potencia_w

    def alcance_km(self, energia_especifica_wh_kg, producto, fraccion_bateria):
        return energia_especifica_wh_kg * SEGUNDOS_POR_HORA * producto / self._g * fraccion_bateria / METROS_POR_KM


class Atmosfera:
    """Densidad de la atmosfera estandar internacional en la troposfera."""

    def __init__(self, v):
        self._v = v

    def densidad(self, altura):
        v = self._v
        exponente = v("gravedad") / (v("constante_aire") * v("gradiente_termico")) - 1
        return v("densidad_nivel_mar") * (1 - v("gradiente_termico") * altura / v("temperatura_nivel_mar")) ** exponente


class Ala:
    """Geometria del ala, velocidad de perdida y coeficiente de sustentacion (curso, UD2: L = W)."""

    def __init__(self, v):
        self._v = v

    def _peso(self):
        return self._v("masa_despegue") * self._v("gravedad")

    def superficie(self):
        return self._v("masa_despegue") / self._v("carga_alar")

    def envergadura(self):
        return math.sqrt(self._v("alargamiento") * self._v("superficie_alar"))

    def velocidad_perdida(self, densidad, cl_max):
        return math.sqrt(2 * self._peso() / (densidad * self._v("superficie_alar") * cl_max))

    def coeficiente_sustentacion(self, densidad, velocidad):
        return 2 * self._peso() / (densidad * velocidad ** 2 * self._v("superficie_alar"))

    def carga_alar_maxima(self, densidad, velocidad, cl_max):
        return densidad * velocidad ** 2 * cl_max / (2 * self._v("gravedad"))


class Planta:
    """Potencia electrica por regimen: Hepperle ec. 6 con el producto finura por eficiencia dado, mas la carga fija."""

    def __init__(self, v, producto):
        self._v = v
        self._producto = producto
        self._hepperle = Hepperle(v("gravedad"))

    def _propulsiva(self):
        return self._hepperle.potencia(self._v("masa_despegue"), self._v("velocidad_crucero"), self._producto)

    def _vertical(self, eficiencia):
        return self._v("masa_despegue") * self._v("gravedad") * self._v("velocidad_vertical") / eficiencia

    def crucero(self):
        return self._propulsiva() + self._v("carga_fija")

    def ascenso(self):
        return self._propulsiva() + self._vertical(self._v("eficiencia_ascenso")) + self._v("carga_fija")

    def descenso(self):
        neta = self._propulsiva() - self._vertical(self._v("eficiencia_total"))
        print(f"{time.strftime('%H:%M:%S')} [devlog] dimensionado.Planta.descenso planeo={neta <= 0} neta_w={neta:.0f}", file=sys.stderr)
        return max(neta, 0) + self._v("carga_fija")

    def viraje(self):
        factor = self._v("factor_carga_viraje")
        return self._propulsiva() * (1 + factor ** 2) / 2 + self._v("carga_fija")


class Mision:
    """Duracion, potencia y energia de cada segmento de la mision tipo y de la reserva."""

    POTENCIA_POR_SEGMENTO = {"despegue": "ascenso", "ascenso": "ascenso", "tramos": "crucero", "virajes": "viraje",
                             "descenso": "descenso", "aproximacion": "crucero", "reserva": "crucero"}
    RESERVA = "reserva"

    def __init__(self, v, planta):
        self._v = v
        self._planta = planta

    def numero_tramos(self):
        return len(NIVELES) * TRAMOS_POR_IDA_Y_VUELTA * self._v("idas_vueltas_nivel")

    def duraciones_min(self):
        v = self._v
        tramo = v("longitud_tramo") * METROS_POR_KM / v("velocidad_crucero")
        viraje = GIRO_COMPLETO_TRAMO * v("radio_viraje") / v("velocidad_crucero")
        perfil = v("techo") / v("velocidad_vertical")
        segundos = {"despegue": v("tiempo_despegue") * SEGUNDOS_POR_MINUTO, "ascenso": perfil, "tramos": v("numero_tramos") * tramo,
                    "virajes": v("numero_tramos") * viraje, "descenso": perfil, "aproximacion": v("tiempo_aproximacion") * SEGUNDOS_POR_MINUTO,
                    "reserva": v("reserva") * SEGUNDOS_POR_MINUTO}
        return {nombre: s / SEGUNDOS_POR_MINUTO for nombre, s in segundos.items()}

    def potencias_w(self):
        return {nombre: getattr(self._planta, regimen)() for nombre, regimen in self.POTENCIA_POR_SEGMENTO.items()}

    def energias_wh(self):
        duraciones, potencias = self.duraciones_min(), self.potencias_w()
        energias = {nombre: potencias[nombre] * duraciones[nombre] / MINUTOS_POR_HORA for nombre in duraciones}
        print(f"{time.strftime('%H:%M:%S')} [devlog] dimensionado.Mision.energias_wh segmentos={len(energias)} total_wh={sum(energias.values()):.0f}", file=sys.stderr)
        return energias

    def energia_vuelo_wh(self):
        return sum(e for nombre, e in self.energias_wh().items() if nombre != self.RESERVA)

    def energia_necesaria_wh(self):
        return sum(self.energias_wh().values())
