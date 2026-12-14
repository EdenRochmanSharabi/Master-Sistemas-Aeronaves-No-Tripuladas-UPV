"""Comprobaciones a posteriori del diseno elegido: rafaga a cada masa de vuelo, carga envolvente y sensibilidad a parametros del modelo."""
import sys
import time

from core.cargas import CASOS_VC
from core.dimensionado import PORCENTAJE

MAGNITUDES_RAFAGA = ("masa_despegue", "relacion_masica", "alivio_rafaga", "incremento_rafaga", "factor_limite_positivo_operativa",
                     "factor_ultimo_operativa", "carga_ultima_operativa")
MAGNITUDES_ENVOLVENTE = ("energia_necesaria", "masa_vacio_calculada", "masa_bateria", "momento_raiz", "momento_admisible")
MAGNITUDES_SENSIBILIDAD = ("energia_necesaria", "energia_utilizable", "margen_energia", "masa_vuelo")
VELOCIDADES_FIJAS = tuple(f"{punto}_{caso}" for punto in ("vc", "vd") for caso in CASOS_VC)
LADOS = ("bajo", "alto")


def _log(punto, **datos):
    print(f"{time.strftime('%H:%M:%S')} [devlog] verificacion.{punto} " + " ".join(f"{k}={v}" for k, v in datos.items()), file=sys.stderr)


class Verificacion:
    """Evalua el elegido con el mismo modelo del optimizador; valores son sus variables y entradas los parametros por nombre."""

    def __init__(self, problema, valores, entradas):
        self._p, self._valores, self._e = problema, dict(valores), entradas
        self._calculo, _ = problema.modelo.evaluar(self._valores)

    def masas(self):
        """Masa maxima, de vuelo (vacio, bateria justa y carga util) y minima de vuelo (sin carga util)."""
        vuelo = self._calculo.numero("masa_vuelo")
        return {"maxima": self._e["masa_despegue"].numero, "vuelo": vuelo, "minima": vuelo - self._calculo.numero("carga_util")}

    def diseno_a_masa(self, masa):
        """Mismo avion (S y velocidades de diseno de la MTOM) con otra masa."""
        mtom = self._e["masa_despegue"].numero
        fijas = {v: self._calculo.numero(v) for v in VELOCIDADES_FIJAS}
        return self._p.modelo.diseno({**self._valores, **fijas, "masa_despegue": masa, "carga_alar": self._valores["carga_alar"] * masa / mtom})

    def rafaga_masas(self):
        filas = {}
        for caso, masa in self.masas().items():
            diseno = self.diseno_a_masa(masa)
            filas[caso] = {m: diseno.numero(m) for m in MAGNITUDES_RAFAGA}
            _log("Verificacion.rafaga_masas", caso=caso, masa=f"{masa:.2f}", dn=f"{filas[caso]['incremento_rafaga']:.3f}")
        return filas

    @staticmethod
    def critica(filas):
        return max(filas, key=lambda caso: filas[caso]["factor_ultimo_operativa"])

    def envolvente(self, filas):
        """Elegido con el factor ultimo mayor de las masas aplicado a la MTOM (cota conservadora) y la bateria justa."""
        critica = self.critica(filas)
        factor = filas[critica]["factor_ultimo_operativa"]
        nombres = (*MAGNITUDES_ENVOLVENTE, *self._p.restricciones)
        base = self._p.informe(self._valores, nombres)
        cargado = self._p.informe({**self._valores, "factor_ultimo_operativa": factor}, nombres)
        violacion = sum(max(0.0, -cargado[r]) for r in self._p.restricciones)
        producto = {caso: f["carga_ultima_operativa"] for caso, f in filas.items()}
        _log("Verificacion.envolvente", critica=critica, factor=f"{factor:.3f}", violacion=f"{violacion:.4f}")
        return {"factor_ultimo_diseno": factor, "masa_critica": filas[critica]["masa_despegue"], "masa_critica_es_maxima": int(critica == "maxima"),
                "carga_ultima_maxima_en_mtom": int(max(producto, key=producto.get) == "maxima"), "violacion": violacion, "factible": int(violacion == 0),
                "variacion_energia_necesaria": PORCENTAJE * (cargado["energia_necesaria"] / base["energia_necesaria"] - 1), **cargado}

    def _extremos(self, parametro):
        if f"sensibilidad_{parametro}_minimo" in self._e:
            return tuple(self._e[f"sensibilidad_{parametro}_{c}"].numero for c in ("minimo", "maximo"))
        base, paso = self._p.modelo.numero(parametro), self._e[f"sensibilidad_{parametro}_paso"].numero / PORCENTAJE
        return base * (1 - paso), base * (1 + paso)

    def _medir(self, cambios, fraccion):
        diseno, _ = self._p.modelo.evaluar({**self._valores, "fraccion_bateria": fraccion, **cambios})
        return {m: diseno.numero(m) for m in MAGNITUDES_SENSIBILIDAD}

    def sensibilidad_modelo(self, parametros, fraccion):
        """Energia y margen con la bateria del elegido fija y cada parametro en sus dos extremos."""
        filas = {"base": self._medir({}, fraccion)}
        for parametro in parametros:
            base = self._p.modelo.numero(parametro)
            for lado, valor in zip(LADOS, self._extremos(parametro)):
                filas[f"{parametro}_{lado}"] = {"valor": valor, "variacion_parametro": PORCENTAJE * (valor / base - 1), **self._medir({parametro: valor}, fraccion)}
            _log("Verificacion.sensibilidad_modelo", parametro=parametro, margenes=[round(filas[f"{parametro}_{lado}"]["margen_energia"], 2) for lado in LADOS])
        peor = min((f for i, f in filas.items() if i != "base"), key=lambda f: f["margen_energia"])
        filas["peor"] = {"margen_energia": peor["margen_energia"], "cumple": int(peor["margen_energia"] >= 0)}
        return filas

    def restricciones(self, disenos):
        """Valor de cada restriccion de cada diseno dado por sus valores."""
        return {nombre: {r: datos[r] for r in self._p.restricciones} for nombre, valores in disenos.items()
                for datos in [self._p.evaluar_valores(valores)[2]]}

    def bloques(self, parametros, fraccion, disenos):
        """Bloques del CSV de resultado: rafaga_masas, envolvente, restricciones y sensibilidad_modelo."""
        rafaga = self.rafaga_masas()
        return {"rafaga_masas": rafaga, "envolvente": {"masas": self.envolvente(rafaga)}, "restricciones": self.restricciones(disenos),
                "sensibilidad_modelo": self.sensibilidad_modelo(parametros, fraccion)}
