# dVRK: exposición y división de un fantoma sintético

Dos PSM clásicos del da Vinci Research Kit sujetan y exponen un tubo masa-muelles; el segundo contacta un parche separado y divide una sección autorizada. Se verifica separación física y agarre, con autorización, pausa y parada. La revisión 3 usa contacto de penalización elástico en núcleo y mordazas, observación ampliada y control con estado exacto del simulador. [Modelo y límites](docs/ROBUSTEZ_V3.md).

**Resultados: 10/10 regresiones, 8/10 situaciones nuevas y 10/10 controles.** +12° y los fallos de agarre anteriores completan ahora la tarea. Los dos fallos nuevos dejan 38/40 enlaces de sección cortados y parada: no son tareas completadas. Se conservan íntegros, sin ajustar el controlador al lote nuevo. El cambio de contacto no es calibración frente a hardware ni validación quirúrgica.

## Ver la escena

![Cámara virtual: división del fantoma en +12°](results/operative-v3/demo.gif)

[Animación de +12°](results/operative-v3/demo.gif), [sección separada](results/operative-v3/demo-division.png) y [mediciones](results/operative-v3/measurements.png). El vídeo usa física DIRECT, renderizado CPU y tiempo simulado; el cálculo es más lento que tiempo real.

## Abrir la ventana

```powershell
.\.venv\Scripts\python.exe src\robust_ui.py
```

Con la ventana enfocada: **A** autoriza movimientos; **K**, división; **P/R**, pausa/reanudar; **S**, parada bloqueada de ambos brazos; **C/O**, vistas. La parada mantiene consignas y deja evolucionar la física. La GUI se verificó con A/P/R/K/P/S antes del corte; no se atribuye a esa prueba una división completa.

`iniciar.ps1` abre esta interfaz. `-Demo` autoriza una demostración automática; `-Rapido` ejecuta DIRECT. `-Escena division-v2` conserva la versión previa; `bimanual`, `apendice` y `precision` conservan los bancos anteriores. [Animación v2](results/operative-v2/demo.gif) y [bimanual inicial](results/bimanual/demo.gif).

## Alcance y continuidad

Hay dos Classic PSM y cámara virtual sin ECM. El núcleo sigue rígido; el contacto elástico es un modelo de ingeniería sin validación de tejido. El parche no es mesoapéndice y la pinza con envolvente virtual no equivale a tijeras validadas. No hay anatomía calibrada, vasos/hemostasia, cierre del muñón, puertos funcionales ni extracción en bolsa. No es una apendicectomía validada ni una réplica Xi/da Vinci 5.

Las cinco fases solicitadas están especificadas en [FLUJO_OPERATORIO.md](docs/FLUJO_OPERATORIO.md), con criterios y carencias. Para retomar: [ESTADO](docs/ESTADO.md), [PLAN](docs/PLAN.md), [DECISIONES](docs/DECISIONES.md), [DIARIO](docs/DIARIO.md) y [AGENTS.md](AGENTS.md). La próxima corrección debe abordar acceso/seguimiento tras corte parcial, antes de ampliar las subtareas destructivas.

`scripts/verify_operative_v3.py` verifica treinta informes y sus fuentes, GUI y grabación sin repetir física. Integridad verdadera no significa todas las tareas superadas. Las suites `validate_operative_v3.py --group regression`, `--group new` y `--group controls` reproducen física; un lote con tareas fallidas devuelve 1. No mezclar fuentes o parámetros diferentes en la carpeta validada.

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

- `src/contact_stable_division.py` y `src/robust_ui.py`: banco actual de contacto/exposición/división e interfaz nativa.
- `src/observed_division.py` y `src/robust_division.py`: observación, acceso y componentes de control usados por la revisión actual; los otros controladores experimentales no se promocionan sin pruebas.
- `scripts/validate_operative_v3.py` y `scripts/verify_operative_v3.py`: reproducción física y auditoría de la matriz actual.
- `docs/FLUJO_OPERATORIO.md`: requisitos de las cinco fases anatómicas, con capacidades aún pendientes.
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

Los JSON guardan eventos, medidas, condiciones y huellas del código. La gráfica actual se recrea con `.tools/analysis/Scripts/python.exe scripts/plot_operative_v3.py`; `scripts/plot_exposure.py` conserva la gráfica de un brazo. Las dependencias opcionales de `requirements-analysis.txt` y el entorno de análisis están separados del simulador.

## Referencias

- [PyBullet y su distribución oficial](https://pypi.org/project/pybullet/)
- [Guía de PyBullet](https://github.com/bulletphysics/bullet3/blob/master/docs/pybullet_quickstart_guide/PyBulletQuickstartGuide.md.html)
- [SurRoL, procedencia del modelo PSM utilizado](https://github.com/med-air/SurRoL)
- [Modelos oficiales de la comunidad dVRK, Classic y Si](https://github.com/jhu-dvrk/dvrk_model)

Repositorio privado: [Bilzarbe/robot-pybullet-pick-place](https://github.com/Bilzarbe/robot-pybullet-pick-place). El modelo externo conserva su licencia MIT y atribución; no se ha asignado una licencia de redistribución al código propio.
