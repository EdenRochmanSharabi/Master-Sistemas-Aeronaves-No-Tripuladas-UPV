# Modelo 3D del UAS de ala fija BRISA

Modelo simplificado de la aeronave convencional BRISA construido en Autodesk Fusion a partir de las cotas del dimensionado (cs/tablas/valores.tex, tabla cs/tablas/geometria.tex). Solo representa la geometría en sus cotas principales; no es un modelo de ingeniería de detalle.

## Archivos

| Archivo | Contenido | Unidades |
|:-|:-|:-|
| ala_fija_BRISA.step | Modelo completo (seis cuerpos sólidos) en STEP AP214 | centímetro (declarado en el propio archivo) |
| ala_fija_BRISA.stl | Malla binaria de todo el conjunto, refinamiento alto, 23 250 triángulos, para Blender | milímetro (al importar en Blender, escala 0,001 para trabajar en metros) |
| vistas/ala_fija_BRISA_planta_top.png | Vista en planta, desde arriba, morro a la izquierda | 1600 × 1000 px, fondo transparente |
| vistas/ala_fija_BRISA_frontal_front.png | Vista frontal, desde delante | 1600 × 1000 px, fondo transparente |
| vistas/ala_fija_BRISA_lateral_izquierda_left.png | Vista lateral desde el lado izquierdo, morro a la izquierda | 1600 × 1000 px, fondo transparente |
| vistas/ala_fija_BRISA_isometrica_iso_top_right.png | Vista isométrica desde delante, derecha y arriba | 1600 × 1000 px, fondo transparente |

Las vistas son proyecciones ortográficas ajustadas a la caja del modelo.

Cuerpos: Ala, Fuselaje, EstabilizadorHorizontal, Deriva, Helice y Tren. Apariencia: gris UPV #5B6770 en ala, fuselaje y cola; rojo #D73333 en hélice y tren.

## Cómo se generó

Seis guiones de Python ejecutados en Fusion por su interfaz de programación, en un documento de diseño nuevo llamado ala_fija_BRISA (no guardado en la nube):

1. Crea el documento y los parámetros de usuario; las cotas se leen del archivo valores.tex (ninguna cifra del dimensionado se teclea en el guion).
2. Construye la geometría con esos parámetros.
3. Asigna las apariencias.
4. Verifica el modelo contra las macros (caja envolvente, áreas proyectadas, cuerdas).
5. Guarda las cuatro vistas PNG.
6. Exporta STEP y STL con el exportManager.

Sistema de ejes: x desde el morro hacia la cola, y hacia el ala derecha, z hacia arriba. Origen en el morro, sobre el eje del fuselaje. Fusion trabaja internamente en centímetros; los parámetros se muestran en metros.

Grado de paramétrico: los planos de las puntas del ala (±Envergadura/2), la extrusión del estabilizador (EnvergaduraColaHorizontal/2 a cada lado) y la de la deriva (AlturaColaVertical) quedan ligados a los parámetros por expresión. Las coordenadas de los perfiles y el contorno del fuselaje se calculan con los valores de los parámetros al construir; si cambia una cota del dimensionado, se vuelve a ejecutar el guion 2 en un documento nuevo.

## Parámetros de usuario

Leídos de cs/tablas/valores.tex (etiqueta de origen tal como figura en el dimensionado: (E) escenario, (C) citado, (D) derivado):

| Parámetro Fusion | Macro | Valor |
|:-|:-|:-|
| Envergadura | \vEnvergadura (D) | 4,44 m |
| SuperficieAlar | \vSuperficieAlar (D) | 1,515 m² |
| Alargamiento | \vAlargamiento (E) | 13 |
| Estrechamiento | \vEstrechamiento (E) | 0,5 |
| CuerdaRaiz | \vCuerdaRaiz (D) | 0,455 m |
| CuerdaPunta | \vCuerdaPunta (D) | 0,228 m |
| CuerdaMedia | \vCuerdaMedia (D) | 0,341 m |
| CuerdaMediaAerodinamica | \vCuerdaMediaAerodinamica (D) | 0,354 m |
| LongitudTotal | \vLongitudTotal (D) | 2,66 m |
| BrazoCola | \vBrazoCola (D) | 1,60 m |
| SuperficieColaHorizontal | \vSuperficieColaHorizontal (D) | 0,168 m² |
| EnvergaduraColaHorizontal | \vEnvergaduraColaHorizontal (D) | 0,92 m |
| CuerdaColaHorizontal | \vCuerdaColaHorizontal (D) | 0,183 m |
| SuperficieColaVertical | \vSuperficieColaVertical (D) | 0,168 m² |
| AlturaColaVertical | \vAlturaColaVertical (D) | 0,50 m |
| CuerdaColaVertical | \vCuerdaColaVertical (D) | 0,335 m |

Valores de escenario del modelo 3D, marcados (E):

| Parámetro Fusion | Valor | Justificación |
|:-|:-|:-|
| EspesorPerfil (E) | 0,12 | Perfil NACA 2412 en el ala (curvatura del 2 % al 40 % de la cuerda) y NACA 0012 en la cola: espesor clásico del 12 %, suficiente para alojar largueros en un ala de alargamiento 13. |
| RelacionDiametroLongitud (E) | 0,10 | Fineza longitud entre diámetro de 10, fuselaje esbelto de baja resistencia que deja sección para baterías y carga útil. |
| DiametroFuselaje (E) | 0,266 m | RelacionDiametroLongitud × LongitudTotal. |
| RelacionHeliceEnvergadura (E) | 0,15 | Hélice bipala tractora de tamaño representativo para la vista; valor a revisar cuando se dimensione la planta propulsora. |
| DiametroHelice (E) | 0,666 m | RelacionHeliceEnvergadura × Envergadura. |
| PosicionCuartoCuerdaAla | 0,809 m | LongitudTotal − BrazoCola − 0,75 × CuerdaColaVertical: sitúa el centro aerodinámico del ala para que, con el brazo de cola de la macro, el borde de salida de la deriva coincida con el final del fuselaje. |

Otras decisiones de forma (E), como constantes con nombre en el guion 2:

* Posición del ala (E): ala alta, línea de cuerdas a 0,75 R sobre el eje del fuselaje (0,100 m); el extradós enrasa con el lomo del fuselaje. Ala alta porque, sin diedro, aporta estabilidad lateral y deja libre la parte inferior para la carga útil.
* Ala trapecial sin flecha en la línea del 25 % de la cuerda, diedro nulo, sin torsión; centro aerodinámico en el cuarto de cuerda.
* Cola horizontal y deriva rectangulares (cuerda constante igual a la cuerda media de la macro), centradas en el eje; sus centros aerodinámicos (cuarto de cuerda) a BrazoCola del centro aerodinámico del ala.
* Fuselaje de revolución: diámetro máximo al 30 % de la longitud, morro elíptico truncado a 0,25 R (asiento de la hélice) y cono de cola cosenoidal hasta 0,12 R.
* Hélice: dos palas como una elipse de radio DiametroHelice/2 y semicuerda 0,07 R de hélice, espesor 1,5 cm, plano a 1,5 cm del morro.
* Tren triciclo fijo: rueda de radio 0,025 L, rueda delantera a 0,15 L, principales a medio cuerda de raíz detrás del centro aerodinámico del ala, vía 0,25 L, suelo 5 cm por debajo de la punta de la hélice.

## Verificación (valores de la salida del guion 4)

| Cota | Modelo | Macro | Unidad | Error relativo |
|:-|:-|:-|:-|:-|
| Envergadura (caja del modelo, y) | 4,4401 | 4,4400 | m | 0,00 % |
| Envergadura del ala | 4,4400 | 4,4400 | m | 0,00 % |
| Longitud total (caja del modelo, x) | 2,6600 | 2,6600 | m | 0,00 % |
| Superficie alar en planta | 1,5165 | 1,5150 | m² | 0,10 % |
| Cuerda de raíz (y = 0) | 0,4551 | 0,4550 | m | 0,02 % |
| Cuerda de punta (1 mm antes del extremo) | 0,2281 | 0,2280 | m | 0,06 % |
| Superficie cola horizontal | 0,1684 | 0,1680 | m² | 0,21 % |
| Envergadura cola horizontal | 0,9200 | 0,9200 | m | 0,00 % |
| Superficie deriva | 0,1675 | 0,1680 | m² | 0,30 % |
| Altura deriva | 0,5000 | 0,5000 | m | 0,00 % |
| Brazo de cola (centro aerodinámico del ala al de la cola, 1/4 de cuerda) | 1,6000 | 1,6000 | m | 0,00 % |

Caja envolvente del modelo: x de 0 a 2,660 m, y de −2,220 a 2,220 m, z de −0,383 a 0,500 m.

Las superficies son áreas de la proyección del cuerpo sobre el plano xy (ala y cola horizontal) o xz (deriva), calculadas con TemporaryBRepManager.createProjectedBodyOutline; las cuerdas, con la intersección del cuerpo con el plano y constante. Las diferencias proceden del redondeo de las macros (por ejemplo 0,50 m × 0,335 m = 0,1675 m² frente a 0,168 m²).

## Código esencial

Lectura de las macros y parámetros de usuario (guion 1):

```python
def leer_macros(ruta):
    texto = open(ruta, encoding='utf-8').read()
    valores = {}
    for nombre in MACROS:
        m = re.search(r'\\newcommand\{\\v' + nombre + r'\}\{([0-9{},]+)\}', texto)
        valores[nombre] = float(m.group(1).replace('{,}', '.'))
    return valores

for nombre, valor in leer_macros(VALORES).items():
    params.add(nombre, adsk.core.ValueInput.createByString(f'{valor} {MACROS[nombre]}'.strip()),
               MACROS[nombre], f'macro \\v{nombre} de cs/tablas/valores.tex')
params.add('PosicionCuartoCuerdaAla',
           adsk.core.ValueInput.createByString('LongitudTotal - BrazoCola - 0.75 * CuerdaColaVertical'), 'm', '')
```

Perfil NACA de 4 cifras (guion 2):

```python
def naca(m, p, t, n):
    sup, inf = [], []
    for i in range(n + 1):
        x = 0.5 * (1 - math.cos(math.pi * i / n))
        yt = 5 * t * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x**2 + 0.2843 * x**3 - 0.1015 * x**4)
        if m == 0:
            yc, dyc = 0.0, 0.0
        elif x < p:
            yc, dyc = m / p**2 * (2 * p * x - x**2), 2 * m / p**2 * (p - x)
        else:
            yc, dyc = m / (1 - p)**2 * (1 - 2 * p + 2 * p * x - x**2), 2 * m / (1 - p)**2 * (p - x)
        th = math.atan(dyc)
        sup.append((x - yt * math.sin(th), yc + yt * math.cos(th)))
        inf.append((x + yt * math.sin(th), yc - yt * math.cos(th)))
    return list(reversed(sup)) + inf[1:]
```

Ala (guion 2): perfil de raíz en el plano xz y perfiles de punta en planos desfasados por expresión, solevado de raíz a cada punta y unión de las dos mitades:

```python
for expr in ('Envergadura / 2', '-Envergadura / 2'):
    plano = plano_desfasado(comp, comp.xZConstructionPlane, expr)
    punta = boceto_perfil(comp, plano, perfil_ala(perfil, x_cc, plano.geometry.origin.y, z, P['CuerdaPunta']))
    li = comp.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    li.loftSections.add(raiz.profiles.item(0))
    li.loftSections.add(punta.profiles.item(0))
    cuerpos.append(comp.features.loftFeatures.add(li).bodies.item(0))
```

Cola (guion 2): extrusiones simétricas o simples cuya distancia es la expresión del parámetro:

```python
ei.setSymmetricExtent(adsk.core.ValueInput.createByString('EnvergaduraColaHorizontal / 2'), False)
ei.setDistanceExtent(False, adsk.core.ValueInput.createByString('AlturaColaVertical'))
```

Exportación (guion 6):

```python
em = design.exportManager
em.execute(em.createSTEPExportOptions(SALIDA + 'ala_fija_BRISA.step', raiz))
stl = em.createSTLExportOptions(raiz, SALIDA + 'ala_fija_BRISA.stl')
stl.isBinaryFormat = True
stl.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
em.execute(stl)
```

Las vistas se guardan con Viewport.saveAsImageFileWithOptions (cámara ortográfica, ojo en la dirección de cada vista, ajuste a la caja, fondo transparente).
