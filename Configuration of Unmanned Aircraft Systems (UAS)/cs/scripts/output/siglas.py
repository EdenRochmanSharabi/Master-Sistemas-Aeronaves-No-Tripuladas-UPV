"""Desarrollo de siglas en titulos y notas generados, leido de siglas.csv por nombre de sigla."""
import csv
import re
import sys
import time

from output.latex import texto_tex

LONGITUD_MINIMA = 2
MAYUSCULAS_MINIMAS = 2
FRACCION_MAYUSCULAS = 0.5
PATRON_PALABRA = re.compile(r"(?<![\w\\-])[A-Za-z][A-Za-z0-9]*(?![\w-])")
PARENTESIS_FINAL = re.compile(r"\s*\([^)]*\)$")


def _patron(sigla):
    return re.compile(rf"(?<![\w\\-]){re.escape(sigla)}(?![\w-])")


class Siglas:
    """Desarrolla el primer uso de cada sigla de un texto y lista las que solo aparecen fuera de el."""

    def __init__(self, desarrollos, rotulo):
        self._desarrollos = {s: d for s, d in desarrollos.items() if len(s) >= LONGITUD_MINIMA}
        self._rotulo = rotulo

    @classmethod
    def desde_archivo(cls, ruta, rotulo, marca_nombre_propio):
        """Lee siglas.csv; las filas de nombre propio sin desarrollo no se desarrollan."""
        with ruta.open(encoding="utf-8", newline="") as archivo:
            filas = list(csv.DictReader(archivo))
        validas = [f for f in filas if not f["desarrollo"].strip().startswith(marca_nombre_propio)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] siglas.Siglas.desde_archivo filas={len(filas)} nombres_propios={len(filas) - len(validas)}", file=sys.stderr)
        return cls({f["sigla"].strip(): texto_tex(PARENTESIS_FINAL.sub("", f["desarrollo"].strip())) for f in validas}, rotulo)

    def presentes(self, texto):
        posiciones = {s: m.start() for s in self._desarrollos if (m := _patron(s).search(texto))}
        return sorted(posiciones, key=posiciones.get)

    def desarrollar(self, texto):
        for sigla in self.presentes(texto):
            if f"({sigla})" in texto:
                continue
            texto = _patron(sigla).sub(lambda _: f"{self._desarrollos[sigla]} ({sigla})", texto, count=1)
        return texto

    def completar(self, nota, otros):
        """Nota con sus siglas desarrolladas y una lista de las que solo aparecen en otros textos."""
        nota = self.desarrollar(nota)
        propias = set(self.presentes(nota))
        faltan = [s for s in self.presentes(otros) if s not in propias]
        print(f"{time.strftime('%H:%M:%S')} [devlog] siglas.Siglas.completar propias={len(propias)} listadas={len(faltan)}", file=sys.stderr)
        if not faltan:
            return nota
        lista = "; ".join(f"{s}, {self._desarrollos[s]}" for s in faltan)
        return f"{nota} {self._rotulo} {lista}.".strip()

    def candidatas(self, texto):
        """Palabras con aspecto de sigla que siglas.csv no desarrolla."""
        vistas = []
        for palabra in PATRON_PALABRA.findall(texto):
            mayusculas = sum(c.isupper() for c in palabra)
            if mayusculas >= MAYUSCULAS_MINIMAS and mayusculas / len(palabra) >= FRACCION_MAYUSCULAS and palabra not in self._desarrollos and f"({palabra})" not in texto and palabra not in vistas:
                vistas.append(palabra)
        return vistas
