"""Capturas de comprobación y revisión automática de la presentación.

Uso (con el entorno del proyecto, que tiene Playwright):
    ../.venv/bin/python capturas.py [archivo.html] [n1 n2 ...] [panel] [notas] [guion]

- archivo.html: por defecto Grupo1_CasoD_presentacion.html si existe; si no, plantilla.html (en la carpeta de este script).
- n1 n2 ...: números de diapositiva; sin números, todas.
- panel / notas / guion: captura además el panel de pendientes, las notas en pantalla o la versión guion.

Genera capturas/diapositiva_NN.png (1920 × 1080) y revisa cada diapositiva:
    * imágenes que no cargan y errores de la consola (p. ej. un data-lleva o un data-valor que no existe);
    * desbordes: contenido que se sale del cuerpo, invade el pie o se sale de los márgenes laterales;
    * diapositivas sin nota del orador;
    * rayas «—», «–» y «--» en el texto visible y en las notas (se escribe guion corto «-»);
    * guion usado como separador (« - ») o al inicio de una línea: el guion solo va pegado entre dos
      términos (STS-01, 10-33 m); para separar se usa «·», los dos puntos, la coma o el paréntesis.
Termina con código 1 si encuentra algún problema, para que no pase desapercibido.
Las marcas de pendiente (data-pendiente, valores con estado 'pendiente') se cuentan, pero no son errores.
"""
import sys, pathlib
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent
PRESENTACION = "Grupo1_CasoD_presentacion.html"
PANTALLA = {"width": 1920, "height": 1080}
HOJA_GUION = {"width": 1000, "height": 1400}
ESPERA_IMAGENES_MS = 20000
PAUSA_DIAPOSITIVA_MS = 250
PAUSA_GUION_MS = 800


def html_de_entrada(args):
    for a in args:
        if a.lower().endswith((".html", ".htm")) and "=" not in a:
            p = pathlib.Path(a).expanduser()
            return (p if p.is_absolute() else pathlib.Path.cwd() / p).resolve()
    for nombre in (PRESENTACION, "plantilla.html"):
        if (AQUI / nombre).exists():
            return AQUI / nombre
    sys.exit(f"No encuentro {PRESENTACION} ni plantilla.html: pasa la ruta del HTML como argumento.")


REVISAR = r"""
(i) => {
  const s = document.querySelectorAll('#deck .slide')[i];
  const P = [];
  const pie = s.querySelector('.pie');
  const limite = pie ? pie.getBoundingClientRect().top - 2 : 1080 - 38;
  const cuerpo = s.querySelector('.cuerpo');
  if (cuerpo && cuerpo.scrollHeight > cuerpo.clientHeight + 2)
    P.push(`el contenido se sale del cuerpo por abajo (${cuerpo.scrollHeight - cuerpo.clientHeight} px)`);
  if (cuerpo && cuerpo.scrollWidth > cuerpo.clientWidth + 2)
    P.push(`el contenido se sale del cuerpo por la derecha (${cuerpo.scrollWidth - cuerpo.clientWidth} px)`);
  const desc = e => (e.id ? '#' + e.id : e.tagName.toLowerCase() + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : ''))
                    + ' «' + (e.textContent || '').trim().slice(0, 40) + '»';
  s.querySelectorAll('.cab, .cab *, .cuerpo *, .izq *').forEach(e => {
    if (e.closest('svg') && e.tagName.toLowerCase() !== 'svg') return;   // se revisa la caja del svg, no su interior
    if (e.closest('.tour') && !e.classList.contains('tour')) return;     // el encuadre del recorrido recorta su imagen
    const r = e.getBoundingClientRect();
    if (!r.width || !r.height) return;
    if (getComputedStyle(e).display === 'none') return;
    if (r.bottom > limite && pie) P.push('invade el pie: ' + desc(e));
    if (r.right > 1920 - 60 || r.left < 60) P.push('se sale de los márgenes laterales: ' + desc(e));
  });
  // texto que no cabe en su caja (tarjetas, papel de figura, celdas)
  s.querySelectorAll('.tarjeta, .papel, td, th, .claves, .chip').forEach(e => {
    if (e.scrollHeight > e.clientHeight + 3 && getComputedStyle(e).overflow !== 'visible') P.push('texto recortado en ' + desc(e));
  });
  const notas = s.querySelector('.notas');
  if (!notas || !notas.textContent.trim()) P.push('sin nota del orador');
  const txt = (s.innerText || '') + ' ' + (notas ? notas.textContent : '');
  if (/[—–]/.test(txt)) P.push('contiene raya «—» o «–» (usar guion corto «-»)');
  if (/(^|[^<!-])--(?!>)/.test(txt)) P.push('contiene «--»');
  // el guion solo va pegado entre dos términos (STS-01, 10-33 m): nunca como separador ni al inicio
  const sep = txt.match(/(^|\n)[ \t]*-\s|\s-\s/);
  if (sep) P.push('usa «-» como separador o al inicio de una línea (usar «·», dos puntos, coma o paréntesis)');
  return [...new Set(P)];
}
"""


def main():
    args = sys.argv[1:]
    html = html_de_entrada(args)
    url = html.as_uri()
    out = html.parent / "capturas"
    out.mkdir(exist_ok=True)
    problemas = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport=PANTALLA, reduced_motion="reduce")
        errores = []
        pg.on("console", lambda m: errores.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errores.append(str(e)))
        pg.goto(url + "?captura#1")
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(500)
        pg.wait_for_function("[...document.images].every(i => i.complete)", timeout=ESPERA_IMAGENES_MS)
        rotas = pg.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.getAttribute('src'))")
        if rotas:
            problemas.append(f"imágenes que no cargan: {rotas}")
        n = pg.evaluate("document.querySelectorAll('#deck .slide').length")
        sel = [int(x) for x in args if x.isdigit()] or range(1, n + 1)
        for i in sel:
            pg.evaluate(f"ir({i-1})")
            pg.wait_for_timeout(PAUSA_DIAPOSITIVA_MS)
            pg.screenshot(path=str(out / f"diapositiva_{i:02d}.png"))
            for pr in pg.evaluate(REVISAR, i - 1):
                problemas.append(f"diapositiva {i:02d}: {pr}")
        if "panel" in args:
            pg.evaluate("document.body.classList.add('verpend')"); pg.wait_for_timeout(200)
            pg.screenshot(path=str(out / "panel_pendientes.png"))
            pg.evaluate("document.body.classList.remove('verpend')")
        if "notas" in args:
            pg.evaluate("ir(2);document.body.classList.add('vernotas')"); pg.wait_for_timeout(200)
            pg.screenshot(path=str(out / "notas_en_pantalla.png"))
            pg.evaluate("document.body.classList.remove('vernotas')")
        if "guion" in args:
            pg2 = b.new_page(viewport=HOJA_GUION)
            pg2.goto(url + "?guion&captura"); pg2.wait_for_timeout(PAUSA_GUION_MS)
            pg2.screenshot(path=str(out / "guion.png"))
        pend = pg.evaluate("(() => { const L = listaPendientes(); return [L.valores.length, L.afirmaciones.length, L.imagenes.length]; })()")
        b.close()
    problemas += [f"consola: {e}" for e in errores]
    print(f"{html.name}: {n} diapositivas, capturas en {out}")
    print(f"pendientes marcados: {pend[0]} valores, {pend[1]} afirmaciones, {pend[2]} imágenes")
    if problemas:
        print(f"{len(problemas)} problemas:")
        for pr in problemas:
            print("  ·", pr)
        sys.exit(1)
    print("sin errores de consola, sin desbordes, todas con notas, sin rayas y sin guiones separadores")


if __name__ == "__main__":
    main()
