# Código MATLAB: ruta LEMD 36R -> LLBG 21 (B738, BADA 3.14)

## Requisitos

- MATLAB R2026b (versión 26.2, con la que se ha ejecutado todo). Las figuras usan
  `figure('Theme','light')`, que no existe en versiones anteriores a R2025a.
- Mapping Toolbox: opcional. Solo la usa `plot_enroute_mercator` (figura Mercator del
  en-ruta, que además descarga el mapa base de Esri); sin ella `main_enroute.m` avisa y
  escribe igualmente todas las tablas y KML.

## Bibliotecas del curso y BADA (no se entregan)

BADA 3.14 tiene licencia de EUROCONTROL y no puede redistribuirse; las bibliotecas
`kgbx-lib`, `matlab_utilities` y `simbrief-flightplan-example` son las del curso. Los
`addpath` de `main_*.m` y `test_*.m` las buscan en la carpeta hermana de `matlab/`:

```
trabajo/
  matlab/                         este código
  simbrief/LEMDLLBG_XML_1793965869.xml
  Bada-matlab-Fatzip/
    kgbx-lib/geo, kgbx-lib/kml, kgbx-lib/bada
    matlab_utilities/                       (maxCruiseAlt)
    simbrief-flightplan-example/            (fill_wp)
    BADA_3.14/bada_314_96b6f733f5b65f32a5e7/B738__.OPF   (y B738__.APF, B738__.PTF)
```

Es decir, la ruta relativa que esperan es `../Bada-matlab-Fatzip/...` desde `matlab/`.

## Ejecución

Desde `matlab/`, en este orden obligado (cada programa lee las tablas de `out/` que
escriben los anteriores):

```
matlab -batch main_sid        % SID NANDO3R
matlab -batch main_enroute    % en-ruta NANDO-ZUKKO, sin y con viento
matlab -batch main_star_app   % AMMOS1B, ILS 21 y frustrada, RNP Y 21, KML completo
matlab -batch main_vertical   % perfil vertical BADA, comprobación y consumo
```

Las salidas (KML, Excel y PNG) van a `matlab/out/`. `main_vertical` vuela además la rama
RNP Y 21 desde TADOV (`VERTICAL-RNPY21-tramos.xlsx`, `-comprobacion.xlsx` y `-perfil.png`). Los datos con fuente están en
`matlab/data/*.csv` y las constantes en `matlab/lib/constants.m`.

## Pruebas

Desde `matlab/`, una a una (`matlab -batch test_xxx`):

```
test_add_flyby_turns  test_apply_restrictions  test_bada_leg_config  test_computeWT
test_fly_leg_stop     test_plot_fix_limits     test_turn_to_fix      test_insert_slopes
test_profile
```

`test_profile` ejecuta `main_vertical` (reescribe sus salidas), así que va después de
`main_sid`, `main_enroute` y `main_star_app`.
