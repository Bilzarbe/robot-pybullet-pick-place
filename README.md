# dVRK: agarre, coordinación y división de un tubo sintético

**Revisión 3 en validación:** contacto de penalización elástico y observación ampliada. Pasan las cuatro geometrías conocidas, incluida +12°; los lotes completos de regresión, situaciones nuevas y controles siguen en ejecución. `iniciar.ps1` abre la candidata `src/robust_ui.py`; `-Escena division-v2` conserva la escena anterior. [Método y límites](docs/ROBUSTEZ_V3.md), [estado](docs/ESTADO.md) y [cinco fases objetivo](docs/FLUJO_OPERATORIO.md). Las cifras y medios previos que siguen son históricos hasta cerrar la matriz.

Laboratorio con dos PSM clásicos del da Vinci Research Kit y un tubo deformable masa-muelles. El primero agarra y expone; el segundo contacta un parche de ensayo y puede dividir una sección del tubo mediante una envolvente virtual de corte. Se eliminan conexiones físicas y caras, se verifica que el segmento quede desconectado y se eleva conservando el agarre. La vista principal procede de una cámara virtual. Hay autorización, pausa y parada de ambos brazos. [Modelo, pruebas y límites](docs/ACCESO_Y_CORTE_V2.md).

Hay **dos PSM activos y una cámara virtual sin brazo ECM**. El corte usa la pinza original con una envolvente virtual, sin un modelo de fuerzas de tijeras. No hay cierre del muñón, vasos, hemostasia ni anatomía calibrada; no es una apendicectomía validada. El parche de contacto sigue separado del tubo; la división sí cambia la conectividad del propio tubo. Véanse [la versión bimanual anterior](docs/BIMANUAL.md) y [el fantoma](docs/APENDICE_SINTETICO.md).

## Ver la escena actual

![Cámara virtual: división mecánica del tubo](results/operative-v2/demo.gif)

[Animación de división](results/operative-v2/demo.gif) e [imagen del segmento separado](results/operative-v2/demo.png). Se conservan la [animación bimanual anterior](results/bimanual/demo.gif) y sus [gráficas](results/bimanual/measurements.png). Los GIF usan renderizado CPU y tiempo simulado; el cálculo es más lento que tiempo real.

Para abrir la ventana con controles de operador:

```powershell
.\.venv\Scripts\python.exe src\operative_ui.py
```

Con la ventana enfocada: **A** autoriza movimientos, **K** autoriza la división, **P** pausa, **R** continúa y **S** enclava la parada de ambos brazos. **C/O** alterna cámara y vista general. `iniciar.ps1` abre esta interfaz y espera A y K; `-Demo` autoriza una demostración automática y `-Rapido` la ejecuta sin ventana. `-Escena bimanual` conserva la primera escena de dos contactos, `-Escena apendice` la exposición de un brazo y `-Escena precision` el cubo.

La referencia anterior de un brazo pasó **11/11 comprobaciones** y su suite adaptable **9/9**: seis exposiciones y tres controles. Mantuvo un **96–100 % de visibilidad geométrica**, con entre tres y nueve acciones. Se conserva como regresión: [resumen](results/appendix-adaptive/summary.json) y [animación de un brazo](results/appendix-adaptive/demo.gif). Las suites bimanuales se registran por separado y distinguen exposición del tejido, visibilidad directa con herramientas y contexto; la herramienta puede ocultar el punto de contacto. Son pruebas finitas con estado conocido, sin evidencia de autonomía quirúrgica general.

La versión integrada corrige el acceso del planificador en −18° y completa **3/4 geometrías conocidas de división** (nominal, invertida y −18°). +12° se detiene por exposición antes del corte, una regresión respecto a la versión anterior. Solo **1/6 situaciones nuevas** se completa; persisten fallos de agarre, deformación y exposición. No hay autonomía general. Las huellas, condiciones y fallos se conservan en `results/operative-v2/`; los resultados históricos siguen disponibles.

El segundo instrumento sigue la sección y los puentes que continúan unidos tras un corte parcial; la cámara se centra en la fase activa y se mide contacto con el fantoma. La envolvente y la pinza no equivalen a tijeras validadas. [Estado y próximos pasos](docs/ESTADO.md).

## Regresión de precisión anterior

Prototipo educativo con un modelo abierto del brazo PSM del **da Vinci Research Kit (dVRK)** procedente de SurRoL. Recoge un cubo rígido de 4 mm y 1 g y lo deposita en una base verde de 18 mm. Funciona a escala 1:1, con articulaciones, cinemática inversa y agarre por contactos y fricción. No se fija ni se teletransporta el objeto durante la tarea.

La mejora de contacto v2 ha pasado **100/100 casos nuevos y 20/20 regresiones con error inferior a 2 mm**. En los cien casos variados: media de 0,194 mm y máximo inferior a 0,267 mm. Los cinco controles negativos fallaron correctamente. La suite y sus condiciones se explican en [PRECISION_V2.md](docs/PRECISION_V2.md). Es una validación de este modelo de simulación, sin calibración contra hardware. Se conserva la versión inicial, que solo conseguía 9/20 dentro de 2 mm, para comparar resultados.

**Para retomar el trabajo:** leer [Estado del proyecto](docs/ESTADO.md), [Plan](docs/PLAN.md), [Decisiones](docs/DECISIONES.md) y [Diario](docs/DIARIO.md). Las instrucciones para futuros agentes están en [AGENTS.md](AGENTS.md).

El objetivo de investigación es una apendicectomía robótica. Ya existe una primera coordinación de dos instrumentos en un banco sintético; siguen pendientes el agarre blando validado, la anatomía conectada mecánicamente, herramientas apropiadas y la percepción endoscópica: [ruta](docs/RUTA_APENDICECTOMIA.md).

## Ver la simulación de precisión anterior

La demostración del cubo está guardada como GIF animado:

![Colocación precisa con el dVRK](results/precision-v2/demo.gif)

[Abrir animación del cubo](results/precision-v2/demo.gif), [versión inicial del dVRK](results/dvrk-demo.gif) y [vista del brazo completo](results/dvrk-model.png). Los GIF muestran renderizado CPU.

## Ejecutar la regresión del cubo

Desde la carpeta del proyecto, en PowerShell:

```powershell
.\.venv\Scripts\python.exe src\dvrk_pick_place.py --gui --realtime --require-precision --hold 5 --output results\precision-v2\manual-gui.json
```

También se puede ejecutar `iniciar.ps1 -Escena precision` en PowerShell. No es necesario activar el entorno ni cambiar la política de ejecución de Windows; el comando directo anterior es suficiente.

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

- `src/dvrk_pick_place.py`: regresión de precisión, cinemática inversa, control, grabación y evaluación del PSM.
- `src/synthetic_appendix.py`: fantoma, muelles, medidas y supervisor; referencia programada.
- `src/adaptive_exposure.py`: control por realimentación y escenarios geométricos.
- `src/interactive_exposure.py`: interfaz gráfica soportada, con atajos internos de Bullet desactivados.
- `configs/platform_xi_reference.json`: cuatro funciones de referencia y estado de implementación.
- `assets/dvrk_psm/`: URDF y mallas abiertos, licencia, procedencia y huellas SHA-256.
- `src/pick_place.py` y `assets/gripper.urdf`: primera prueba con una pinza cartesiana simplificada, conservada como referencia.
- `results/`: informes JSON y animación de la demostración.
- `docs/`: estado, plan, decisiones y diario.
- `scripts/`: utilidades de gestión del proyecto.

## Alcance

El modelo mecánico representa un PSM del dVRK clásico y no una réplica del Xi o da Vinci 5. No incluye todo el carro ni la consola. Sus masas, fuerzas y contactos no se han calibrado contra hardware. Las comprobaciones de colisión usan las geometrías incluidas en el URDF; varios eslabones del brazo solo tienen geometría visual. El controlador conoce posiciones y superficies del simulador. Ya hay un fantoma deformable híbrido, pero faltan percepción desde imagen, tejido humano validado, dos instrumentos activos, cámara ECM articulada, puertos y simulación de corte o energía. Los ensayos finitos no demuestran que pueda resolver cualquier caso quirúrgico.

## Validar y generar informes del fantoma

```powershell
.\.venv\Scripts\python.exe scripts\validate_appendix.py
.\.venv\Scripts\python.exe scripts\validate_adaptive_exposure.py
.\.venv\Scripts\python.exe scripts\record_exposure.py
```

Los JSON guardan eventos, medidas, condiciones y huellas del código. Para recrear la gráfica se usa `scripts/plot_exposure.py`, con las dependencias opcionales de `requirements-analysis.txt`. Ese entorno de análisis está separado del simulador.

## Referencias

- [PyBullet y su distribución oficial](https://pypi.org/project/pybullet/)
- [Guía de PyBullet](https://github.com/bulletphysics/bullet3/blob/master/docs/pybullet_quickstart_guide/PyBulletQuickstartGuide.md.html)
- [SurRoL, procedencia del modelo PSM utilizado](https://github.com/med-air/SurRoL)
- [Modelos oficiales de la comunidad dVRK, Classic y Si](https://github.com/jhu-dvrk/dvrk_model)

Repositorio privado: [Bilzarbe/robot-pybullet-pick-place](https://github.com/Bilzarbe/robot-pybullet-pick-place). El modelo externo conserva su licencia MIT y atribución; no se ha asignado una licencia de redistribución al código propio.
