# da Vinci Research Kit en PyBullet

Prototipo educativo con un modelo abierto del brazo PSM del **da Vinci Research Kit (dVRK)** procedente de SurRoL. Recoge un cubo rígido de 4 mm y 1 g y lo deposita en una base verde de 18 mm. Funciona a escala 1:1, con articulaciones, cinemática inversa y agarre por contactos y fricción. No se fija ni se teletransporta el objeto durante la tarea.

En la prueba de referencia: **20/20 tareas completadas**, error medio de 1,56 mm y máximo de 2,95 mm. La meta adicional de precisión inferior a 2 mm se alcanzó en **9/20**. El modo gráfico funciona en la Intel UHD 620, aunque el ciclo de 9,8 segundos simulados tardó 15,15 segundos reales después de preparar la escena. Ver [resultados y límites](docs/RESULTADOS.md).

**Para retomar el trabajo:** leer [Estado del proyecto](docs/ESTADO.md), [Plan](docs/PLAN.md), [Decisiones](docs/DECISIONES.md) y [Diario](docs/DIARIO.md). Las instrucciones para futuros agentes están en [AGENTS.md](AGENTS.md).

## Ejecutar en este ordenador

Desde la carpeta del proyecto, en PowerShell:

```powershell
.\.venv\Scripts\python.exe src\dvrk_pick_place.py --gui --realtime --hold 5 --output results\dvrk-gui.json
```

También se puede ejecutar `iniciar.ps1` en PowerShell. No es necesario activar el entorno ni cambiar la política de ejecución de Windows; el comando directo anterior es suficiente.

Para medir la física sin abrir ventana:

```powershell
.\.venv\Scripts\python.exe src\dvrk_pick_place.py --trials 20 --seed 42 --output results\dvrk-benchmark.json
```

Para grabar una animación mediante renderizado CPU:

```powershell
.\.venv\Scripts\python.exe src\dvrk_pick_place.py --record results\dvrk-demo.gif --overview results\dvrk-model.png --output results\dvrk-demo.json
```

Control negativo: dejar los dedos abiertos debe producir un fallo de recogida. El comando devuelve éxito si la tarea falla como se espera:

```powershell
.\.venv\Scripts\python.exe src\dvrk_pick_place.py --trials 3 --no-grip --output results\dvrk-negative-control.json
```

## Instalar en otro ordenador

Se utiliza Python 3.11. Crear un entorno virtual y ejecutar `python -m pip install -r requirements.txt` dentro de él. También se ofrece `instalar.ps1` si se dispone de uv. En Windows, PyBullet 3.2.7 se compila desde código fuente y puede requerir Visual C++ Build Tools; aquí su preparación tardó unos 12 minutos. Python, entorno y caché se guardan localmente y no se suben a GitHub. Las mallas del modelo ya están incluidas y no requieren una descarga al ejecutar.

## Qué comprueba cada ensayo

La tarea básica exige elevación superior a 25 mm con contacto simultáneo de ambas mordazas, objeto completamente dentro de la base al soltarlo, error horizontal inferior a 6 mm, apoyo estable tras un segundo y separación completa del instrumento. Se rechazan contactos con fuerza superior a 0,01 N entre el robot y la mesa o la base. Se informa por separado si el error queda por debajo de 2 mm: esa precisión todavía no se consigue de forma consistente. Las posiciones de origen y destino varían con una semilla reproducible.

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
