# three.js (copia en el repositorio)

- Origen: paquete npm `three`, https://github.com/mrdoob/three.js
- Versión: 0.170.0 (r170), fichero `build/three.module.min.js` sin cambios.
- Fecha de la copia: 14-12-2026.
- SHA-256 de `three.module.min.js`: 08fd7545d13d2c7fb65ab691530a802dafefd638596501854f267d0fb13c39e7
- Licencia: MIT (copia en `LICENSE`).
- Uso: `presentacion/3d/web/deriva3d.html`, que se graba a vídeo con Playwright; no se modifica.

## GLTFLoader (15-12-2026)

- Origen: mismo paquete npm `three` 0.170.0 (https://unpkg.com/three@0.170.0/), sin cambios y con la misma ruta relativa que en el paquete.
- `examples/jsm/loaders/GLTFLoader.js`, SHA-256 45139faddd5aaf48ed2d62203d976e5cbd703db1a592de40527f9f6cf58abd44.
- `examples/jsm/utils/BufferGeometryUtils.js`, SHA-256 c25b7930e570e9ec56173cd3b866ec8d2e10016630db3937efb439daf1cedbf6: GLTFLoader lo importa (`toTrianglesDrawMode`), por eso se copia también.
- Licencia: MIT (misma `LICENSE`).
- Uso: `presentacion/3d/web/guiado.html`, que carga `generado/avion.glb`.
