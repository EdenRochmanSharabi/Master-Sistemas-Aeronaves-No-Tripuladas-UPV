# Tema campo

Motivos del tema campo (aplicación agrícola), hechos para el trabajo UAS del caso D (pulverizador de ala fija). Trazo `currentColor` en el verde de cultivo `#6E7D52` (grupo `campo` de `../../Colores/colores.json`); en «noche» se usa `#A3B184`. En la presentación los dibuja `Presentaciones/temas/campo/fondos.js` con atributos `data-*`; estos archivos son la referencia de cada motivo. El protagonista en planta del tema es `../aeronaves/pulverizador_caso_d_planta.svg`.

| Miniatura | Archivo | Qué representa | Atributo del tema | Uso |
|---|---|---|---|---|
| ![](pasadas_bombilla.svg) | `pasadas_bombilla.svg` | Pasadas de pulverización en planta (verde discontinuo) unidas por giros en bombilla de Dubins con el radio y la franja reales de B2 (113 m y 18 m); la pasada en curso en rojo | `data-pasadas="x y n escala giro"` | Guiado, patrón de la parcela, misión |
| ![](lomas_cultivo.svg) | `lomas_cultivo.svg` | Tres planos opacos de lomas con surcos que siguen el contorno | `data-lomas="desplazamiento"` | Portada interior, índice, cierres; diapositivas con poco contenido abajo |
| ![](parcela_geovalla.svg) | `parcela_geovalla.svg` | Parcela en planta con los ejes de las pasadas y la geovalla discontinua | `data-parcela="x y ancho alto giro"` | Planificación, restricciones, SORA |
| ![](estacion_mastil.svg) | `estacion_mastil.svg` | Estación de tierra al pie de un mástil de celosía con antena omnidireccional y ondas | `data-mastil="x y escala"` | Comunicaciones, enlace C2, estación de control |
