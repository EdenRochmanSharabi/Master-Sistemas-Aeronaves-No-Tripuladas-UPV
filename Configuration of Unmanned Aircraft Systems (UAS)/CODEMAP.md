# CODEMAP · CS de un UAS de ala fija certificado (misión: perfilador bajo 500 m)

Raíz: carpeta del trabajo (iCloud, sin git). Entorno único: `.venv` (enlace a una carpeta local), solo biblioteca estándar. Diseño del código: `design.json` (capas core, output, cli bajo `cs/scripts/`). Pruebas: `.venv/bin/python -m unittest discover -s cs/tests -v`. Criterio de calidad: `rubrica_propia.md`.

## Datos
| Ruta | Qué es | Lo usa |
|---|---|---|
| `sistemas_similares.csv` | Cifras de sistemas similares y del entorno de la misión: sistema,tipo,parametro,valor,unidad,fuente (valor con URL; derivados «derivado: fórmula») | redacción, pruebas |
| `cs/datos/ala_fija_similares.csv` | Alas fijas similares y fórmulas de dimensionado, mismo formato | `core/dimensionado.py` |
| `cs/datos/normativa_cs.csv` | Marco normativo (EASA, JARUS, UE, normas): id,documento,organismo,tipo,version_o_enmienda,fecha,apartado,contenido_relevante,aplicacion_a_la_aeronave,fuente. Incluye G01 a G16 (cargas por ráfaga) y P01 a P09 (propuesta de Subparts) | redacción de la CS |
| `cs/datos/auditoria_normativa.md` | Registro de la auditoría de `normativa_cs.csv`: filas verificadas, corregidas y dudosas | redacción |
| `cs/datos/parametros_aeronave.csv` | Entradas de diseño: id,valor,unidad,etiqueta (R, E, C),descripcion,respaldo_csv. Ningún derivado guardado | `core/dimensionado.py` |
| `cs/datos/siglas.csv`, `refs_map.csv`, `referencias.bib` | Desarrollo de siglas verificado; mapa url a clave (`r`+sha1[:8]); bibliografía con autores y DOI | redacción, BibTeX |

## Código (`cs/scripts/`)
| Ruta | Capa | Qué hace | Pruebas |
|---|---|---|---|
| `core/fuentes.py` | core | Lectura del CSV por (sistema, parámetro); claves BibTeX | `cs/tests/test_fuentes_latex_siglas.py` |
| `core/parametros.py` | core | `Valor`, `Derivado`, `leer_filas`, `comprobar_respaldo` y `Diseno`: resuelve cada valor por nombre y arrastra el respaldo para las citas; comprueba que cada fila R, E o C apunte a una fila existente de los CSV | `test_dimensionado.py` |
| `core/dimensionado.py` | core | `Hepperle` (ecuaciones 2, 6 y 8 de la autonomía eléctrica), `Atmosfera` (estándar), `Ala`, `Planta` (potencia por régimen) y `Mision` (segmentos) | `test_dimensionado.py` |
| `core/derivados.py` | core | Lista de derivados con su fórmula legible, validación frente a Penguin BE y Velis Electro, y sensibilidad al producto L/D por eficiencia | `test_dimensionado.py` |
| `output/latex.py` | output | Escribe `valores.tex` (macros) y tablas (matriz y ficha, con formato literal) | `test_fuentes_latex_siglas.py` |
| `output/siglas.py` | output | Desarrollo de siglas desde `siglas.csv` | `test_fuentes_latex_siglas.py` |
| `output/salidas.py` | output | `Generador`: escribe `valores.tex` y las tablas desde el spec | demo de devlogs |
| `cli.py` | cli | Entrada con `--json` y `--config` (`cs/scripts/config.json`): `.venv/bin/python cs/scripts/cli.py --json` | demo de devlogs |

Tablas generadas en `cs/tablas/`: `valores.tex` (macros `\v...`), `ficha_diseno.tex`, `balance_energia.tex`, `validacion.tex` y `sensibilidad.tex`. Qué celda lee cada una: `cs/datos/tablas_spec.csv`.

## Salidas y documento
`cs/tablas/` (macros y tablas generadas), `cs/figuras/`, `cs/preambulo.tex` (paquetes, paleta, estilos). El documento principal, la CS, aún no está redactado (`cs/CS_ala_fija.tex`, por crear).

## Otros
- `ConfiguracióndeAeronavesnoTripuladasUAS/`: asignatura (UD0 a UD5 y enunciado en `Pr_ctica/`). Solo lectura.
- `previo/`: material archivado, no entregable: `white_paper_multirrotor_2026-12-13/` (white paper del multirrotor con su generador), `v1_2026-11-30/` (copia de seguridad previa), `esquema_parcial_sin_revisar_2026-11-30/`, y el plan y la configuración iniciales.

Devlogs de `cs/scripts/`: pendientes `devlogs.py prove` y `strip` (commit aparte).

## Optimización (NSGA-II, bibiga propulsora)
- `cs/scripts/core/nsga2.py` (algoritmo), `frente.py` (hipervolumen 2D exacto, ZDT1, distancia generacional), `aerodinamica.py`, `estructura.py`, `estabilidad.py`, `optimizacion.py` (diseño candidato y problema), `estudio.py` (semillas, frente, elección, sensibilidad). Pruebas: `cs/tests/test_optimizacion.py`.
- `cs/scripts/output/resultado.py` (lee y escribe el CSV de resultados), `optimizacion_tex.py` (macros `\vOpt...`, tablas `opt_*` y figuras `opt_pareto`, `opt_convergencia`).
- Datos: `cs/datos/parametros_optimizacion.csv` (168 parámetros con fuente), `resultado_optimizacion.csv` (generado), `base_optimizacion.md` y `diseno_conceptual.csv` (estudio con Raymer).
- Comandos: `.venv/bin/python cs/scripts/cli.py optimizar --json` (unos 2,5 min); `cli.py --json` regenera las salidas.
