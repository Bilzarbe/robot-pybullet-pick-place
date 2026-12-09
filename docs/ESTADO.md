# Estado del proyecto

Actualizado: 9 de diciembre de 2026, Europe/Madrid.

## Objetivo y alcance autorizado

El usuario quiere empezar un proyecto de automatización del da Vinci con una tarea sencilla en simulación: recoger y colocar un objeto. Ha autorizado instalar el entorno local, probarlo en su ordenador, crear un repositorio en GitHub y organizar documentación que permita continuar sin releer el chat. Después de la primera pinza simplificada, pidió expresamente orientarlo al da Vinci; el modelo principal se cambió al PSM del dVRK clásico procedente de SurRoL.

La motivación a largo plazo es investigar automatización quirúrgica. La fase actual no representa una apendicectomía ni permite actuar sobre un robot físico o pacientes.

## Situación actual

**Precisión v2 verificada:** 20/20 regresiones y 100/100 casos nuevos con condiciones variadas quedaron por debajo de 2 mm. En los cien casos nuevos: error medio de 0,194 mm y máximo inferior a 0,267 mm. Los cinco controles negativos fallaron correctamente. Se corrigió la resistencia al giro en el contacto; es una mejora de la aproximación física del simulador, sin calibración frente a hardware. Véase [PRECISION_V2.md](PRECISION_V2.md).

**Primer prototipo dVRK operativo.** Python 3.11.15 está instalado en `.tools/python`, con entorno `.venv`, PyBullet 3.2.7 y Pillow 11.3.0. La compilación terminó correctamente. Se verificaron la física en CPU, la ventana nativa OpenGL con la gráfica Intel y el agarre por contacto sin uniones artificiales al objeto.

GitHub: [Bilzarbe/robot-pybullet-pick-place](https://github.com/Bilzarbe/robot-pybullet-pick-place), privado y vinculado como `origin`. Código, modelo, resultados y documentación subidos a `main`. La versión v2 comprobada es `ddd9485`: se verificó el mismo hash local y remoto después de subirla. Primera versión histórica: `42a3d3b`. Los commits posteriores de cierre de documentación no modifican el controlador probado.

Carpeta local: `C:\Users\Beñat\OneDrive\Documentos\ChatGPT\Beñat Proyecto Robot`. La escena principal es `src/dvrk_pick_place.py`. El comando de arranque está en `README.md`; `iniciar.ps1` ya apunta al dVRK. La pinza cartesiana anterior se conserva como referencia en `src/pick_place.py`.

## Equipo revisado

Windows 11 Pro, Intel Core i5-8265U de cuatro núcleos y ocho hilos, aproximadamente 8 GB de RAM y gráfica integrada Intel UHD 620. En la revisión inicial había 17,2 GB libres en C:. No hay GPU NVIDIA dedicada. Se descarta Isaac Sim para esta fase y se prueba PyBullet con una escena pequeña.

## Resultado comprobado y evidencias

Versión v2: [resumen de la suite](../results/precision-v2/summary.json), [cien casos independientes](../results/precision-v2/holdout-randomized.json), [regresión](../results/precision-v2/regression.json) y [control negativo](../results/precision-v2/negative-control.json). Se variaron masa, orientación, rozamiento y torque de mordaza dentro de los rangos de `PRECISION_V2.md`.

La GUI v2 también pasó la comprobación de precisión en la gráfica Intel. Animación actual: [results/precision-v2/demo.gif](../results/precision-v2/demo.gif). Las animaciones son GIF generados con TinyRenderer, no grabaciones de la ventana OpenGL. El script `iniciar.ps1` exige ahora precisión inferior a 2 mm y guarda sus informes manuales por separado.

### Histórico de la versión inicial

- dVRK PSM a escala 1:1, cubo de 4 mm y 1 g y base de destino de 18 mm.
- **20/20 tareas completadas:** objeto elevado por las mordazas, transportado, apoyado, totalmente dentro de la base y liberado de forma estable.
- **9/20 con error inferior a 2 mm en aquella versión.** Error medio de 1,56 mm y máximo de 2,95 mm. Ese resultado ha sido superado por la validación v2.
- **0/3 recogidas con las mordazas abiertas:** control negativo correcto.
- GUI con Intel UHD 620: tarea completada; 9,8 segundos simulados en 15,15 segundos reales después de preparar la escena. El modo gráfico es más lento que tiempo real en esta prueba.
- Lote sin ventana: 196 segundos simulados en 34,93 segundos reales.

Evidencias y condiciones completas: [RESULTADOS.md](RESULTADOS.md), `results/dvrk-benchmark.json`, `results/dvrk-negative-control.json` y `results/dvrk-gui.json`. La animación por CPU está en `results/dvrk-demo.gif`, con vista general del brazo en `results/dvrk-model.png`.

Modelo externo: `assets/dvrk_psm/`, SurRoL commit `a903fa6de40b41e1cad12ddd2d4a6758ec78e817`. Incluye licencia y SHA-256. No corresponde a un Xi ni a un da Vinci 5. No incluye todo el carro y la consola. Sus propiedades físicas no están calibradas frente a hardware.

## Próximo paso exacto

La validación de precisión v2 y su subida a GitHub han terminado. El siguiente desarrollo funcional propuesto es la exposición supervisada de un modelo anatómico sintético: [RUTA_APENDICECTOMIA.md](RUTA_APENDICECTOMIA.md).

1. Conservar el cubo como regresión del control. La meta de 2 mm está superada en esta prueba finita y condiciones declaradas, sin extender el resultado a tejido o hardware.
2. Especificar con asesoramiento quirúrgico estructuras, instrumento, agarres permitidos y zona que se desea exponer de un apéndice sintético.
3. Probar un tejido deformable pequeño y medir estabilidad y carga de CPU/memoria; evaluar PyBullet y SOFA/LapGym antes de integrar la anatomía.
4. Incorporar métricas de visibilidad, fuerzas, deformación, contactos, autorización y parada supervisada. La anatomía, percepción y el tejido no están implementados todavía.

Se puede retomar el estudio técnico de tejido deformable con esta documentación. La definición anatómica y los criterios con significado clínico necesitan revisión especializada. Si más adelante se quiere un Xi, Si o da Vinci 5 concreto, habrá que fijar ese modelo y comprobar sus datos; el dVRK clásico es la elección de esta fase.

## Cómo continuar en otra sesión

Leer este documento y `PLAN.md`, comprobar `git status` y consultar los JSON de resultados. Usar los comandos de `README.md`. Al terminar cada avance, actualizar este estado, el plan y el diario. No depender de recuerdos de la conversación.
