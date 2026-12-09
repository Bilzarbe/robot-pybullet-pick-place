# Modelo abierto del da Vinci Research Kit PSM

Este directorio contiene la descripción URDF y las mallas necesarias del modelo PSM de [SurRoL](https://github.com/med-air/SurRoL), fijado al commit `a903fa6de40b41e1cad12ddd2d4a6758ec78e817`. `PROVENANCE.json` registra el origen, la versión y los SHA-256 de los archivos descargados. Los originales no se han modificado.

La licencia MIT de Med-AIR@CUHK se conserva en `LICENSE.SurRoL`. `UPSTREAM_README.md` conserva la explicación original de los autores, incluida la procedencia WPI-AIM/AMBF de las mallas y sus advertencias sobre dinámica y límites.

El modelo representa un PSM del dVRK clásico, con seis grados de libertad de posicionamiento/orientación, apertura de mordazas y mecanismo paralelo de centro remoto de movimiento. No es un modelo exacto del da Vinci Xi o del da Vinci 5. No incluye todo el carro ni la consola.

En nuestra escena se usa escala 1:1, un cubo de 4 mm y 1 g, IK de PyBullet y control dinámico de articulaciones. Se sincronizan explícitamente las articulaciones del mecanismo paralelo porque PyBullet no aplica automáticamente las etiquetas mimic. Los parámetros de contacto, fuerza y masa sirven al ensayo de simulación y no están calibrados contra un equipo físico.

Descarga reproducible: `python scripts/fetch_dvrk_assets.py`. La escena funciona sin volver a descargar nada una vez guardados estos archivos.

Otras fuentes de referencia:

- [Modelos Classic y Si de Johns Hopkins](https://github.com/jhu-dvrk/dvrk_model).
- [Descripción del dVRK de Intuitive Foundation](https://www.intuitive-foundation.org/dvrk/).
- [Simuladores oficiales del dVRK](https://dvrk.readthedocs.io/main/pages/software/simulators.html).
