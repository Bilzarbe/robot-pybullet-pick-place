# da Vinci Research Kit en PyBullet

Prototipo educativo con un modelo abierto del brazo PSM del **da Vinci Research Kit (dVRK)** procedente de SurRoL. Recoge un cubo rígido de 4 mm y 1 g y lo deposita en una base verde de 18 mm. Funciona a escala 1:1, con articulaciones, cinemática inversa y agarre por contactos y fricción. No se fija ni se teletransporta el objeto durante la tarea.

La mejora de contacto v2 ha pasado **100/100 casos nuevos y 20/20 regresiones con error inferior a 2 mm**. En los cien casos variados: media de 0,194 mm y máximo inferior a 0,267 mm. Los cinco controles negativos fallaron correctamente. La suite y sus condiciones se explican en [PRECISION_V2.md](docs/PRECISION_V2.md). Es una validación de este modelo de simulación, sin calibración contra hardware. Se conserva la versión inicial, que solo conseguía 9/20 dentro de 2 mm, para comparar resultados.

**Para retomar el trabajo:** leer [Estado del proyecto](docs/ESTADO.md), [Plan](docs/PLAN.md), [Decisiones](docs/DECISIONES.md) y [Diario](docs/DIARIO.md). Las instrucciones para futuros agentes están en [AGENTS.md](AGENTS.md).

El objetivo de investigación es una apendicectomía robótica. La siguiente capacidad propuesta es exponer una zona de un apéndice sintético mediante manipulación de tejido deformable con supervisión: [ruta de desarrollo](docs/RUTA_APENDICECTOMIA.md).

## Ver las simulaciones

La demostración actual está guardada como GIF animado:

![Colocación precisa con el dVRK](results/precision-v2/demo.gif)

[Abrir animación actual](results/precision-v2/demo.gif), [versión inicial del dVRK](results/dvrk-demo.gif) y [vista del brazo completo](results/dvrk-model.png). Los GIF muestran renderizado CPU; para ver la ventana 3D nativa, ejecutar el comando de abajo.

## Ejecutar en este ordenador

Desde la carpeta del proyecto, en PowerShell:

```powershell
.\.venv\Scripts\python.exe src\dvrk_pick_place.py --gui --realtime --require-precision --hold 5 --output results\precision-v2\manual-gui.json
```

También se puede ejecutar `iniciar.ps1` en PowerShell. No es necesario activar el entorno ni cambiar la política de ejecución de Windows; el comando directo anterior es suficiente.

Para medir la física sin abrir ventana:

```powershell
.\.venv\Scripts\python.exe src\dvrk_pick_place.py --trials 20 --seed 42 --require-precision --output results\precision-v2\manual-benchmark.json
```

Para grabar una animación mediante renderizado CPU:

```powershell
.\.venv\Scripts\python.exe src\dvrk_pick_place.py --require-precision --record results\precision-v2\manual-demo.gif --output results\precision-v2\manual-demo.json
```

Control negativo: dejar los dedos abiertos debe producir un fallo de recogida. El comando devuelve éxito si la tarea falla como se espera:

```powershell
.\.venv\Scripts\python.exe src\dvrk_pick_place.py --trials 5 --no-grip --randomize --output results\precision-v2\manual-negative.json
```

La validación completa de veinte regresiones, cien casos independientes y cinco controles negativos se ejecuta con `.\.venv\Scripts\python.exe scripts\validate_precision.py`. Usa `--randomize` en la escena para variar las condiciones y registrar los valores de cada ensayo.

## Instalar en otro ordenador

Se utiliza Python 3.11. Crear un entorno virtual y ejecutar `python -m pip install -r requirements.txt` dentro de él. También se ofrece `instalar.ps1` si se dispone de uv. En Windows, PyBullet 3.2.7 se compila desde código fuente y puede requerir Visual C++ Build Tools; aquí su preparación tardó unos 12 minutos. Python, entorno y caché se guardan localmente y no se suben a GitHub. Las mallas del modelo ya están incluidas y no requieren una descarga al ejecutar.

## Qué comprueba cada ensayo

La tarea básica exige elevación superior a 25 mm con contacto simultáneo de ambas mordazas, objeto completamente dentro de la base al soltarlo, error horizontal inferior a 6 mm, apoyo estable tras un segundo y separación completa del instrumento. Se rechazan contactos con fuerza superior a 0,01 N entre el robot y la mesa o la base. Se informa por separado si el error queda por debajo de 2 mm; `--require-precision` convierte cualquier incumplimiento de ese límite en un fallo del programa. Los JSON incluyen condiciones, inclinación del cubo, desplazamiento al soltar y huella del código ejecutado.

El factor de tiempo real del informe mide solo el cálculo de controles y pasos físicos; no equivale a imágenes por segundo y excluye grabación, comprobaciones y pausas. El tiempo total incluye esas operaciones.

## Estructura

- `src/dvrk_pick_place.py`: escena principal, cinemática inversa, control, grabación y evaluación del PSM.
- `assets/dvrk_psm/`: URDF y mallas abiertos, licencia, procedencia y huellas SHA-256.
- `src/pick_place.py` y `assets/gripper.urdf`: primera prueba con una pinza cartesiana simplificada, conservada como referencia.
- `results/`: informes JSON y animación de la demostración.
- `docs/`: estado, plan, decisiones y diario.
- `scripts/`: utilidades de gestión del proyecto.

## Alcance

El modelo principal representa un PSM del dVRK clásico, no un da Vinci Xi o un da Vinci 5. No incluye todo el carro ni la consola. Sus masas, fuerzas y contactos no se han calibrado contra hardware. Las comprobaciones de colisión usan las geometrías incluidas en el URDF; varios eslabones del brazo solo tienen geometría visual, por lo que no se valida la colisión del brazo completo. El controlador conoce las posiciones de los objetos por el simulador y corrige el desplazamiento del objeto respecto a la punta después de agarrarlo. Todavía no hay visión artificial, aprendizaje, tejido deformable ni validación quirúrgica. Las colisiones con el cubo son intencionadas y necesarias para agarrarlo.

## Referencias

- [PyBullet y su distribución oficial](https://pypi.org/project/pybullet/)
- [Guía de PyBullet](https://github.com/bulletphysics/bullet3/blob/master/docs/pybullet_quickstart_guide/PyBulletQuickstartGuide.md.html)
- [SurRoL, procedencia del modelo PSM utilizado](https://github.com/med-air/SurRoL)
- [Modelos oficiales de la comunidad dVRK, Classic y Si](https://github.com/jhu-dvrk/dvrk_model)

Repositorio privado: [Bilzarbe/robot-pybullet-pick-place](https://github.com/Bilzarbe/robot-pybullet-pick-place). El modelo externo conserva su licencia MIT y atribución; no se ha asignado una licencia de redistribución al código propio.
