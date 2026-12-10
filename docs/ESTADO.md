# Estado del proyecto

Actualizado: 9 de diciembre de 2026, Europe/Madrid.

## Objetivo y alcance autorizado

El usuario quiere empezar un proyecto de automatización del da Vinci con una tarea sencilla en simulación: recoger y colocar un objeto. Ha autorizado instalar el entorno local, probarlo en su ordenador, crear un repositorio en GitHub y organizar documentación que permita continuar sin releer el chat. Después de la primera pinza simplificada, pidió expresamente orientarlo al da Vinci; el modelo principal se cambió al PSM del dVRK clásico procedente de SurRoL.

La motivación a largo plazo es investigar automatización quirúrgica. La fase actual no representa una apendicectomía ni permite actuar sobre un robot físico o pacientes.

## Situación actual

**Escena bimanual implementada y evaluada: 4/5 tareas completadas, 7/7 controles correctos.** Dos PSM activos: uno mantiene el agarre y otro contacta dos puntos de un parche con soporte elástico separado del tubo y se retira. Pasaron los tres casos de regresión y uno de los dos nuevos. En el caso nuevo −18 grados se perdió el agarre antes del primer contacto: ambos brazos se detuvieron, pero la tarea cuenta como fallida. No ajustar a ese caso y seguir llamándolo independiente.

Hay guardas de colisión, contacto, agarre y exposición; encuadre virtual ante oclusión y pareja de renders estéreo sin ECM. Los cuatro éxitos mantuvieron 100 % de exposición según la métrica que excluye la oclusión del segundo instrumento; la visibilidad directa llegó a cero durante el contacto. El contexto mínimo fue 50–56,25 %. La fuerza normal máxima de trabajo fue aproximadamente 0,00135 N y el desplazamiento del parche 0,090 mm. El parche no representa mesoapéndice ni está unido mecánicamente al tubo. Detalles: [BIMANUAL.md](BIMANUAL.md).

La ventana nativa registró P, R y S: pausa, reanudación y parada durante el trabajo, consignas de ambos sin cambios y 0,018 mm de deriva aproximada de la segunda punta. Los siete controles pasaron, pero una trayectoria de prueba alcanzó contacto entre brazos antes de la parada: no hay evitación garantizada. Las doce pruebas usan una fuente conservada; después solo se corrigió el búfer del render estéreo. El verificador compara esa diferencia exacta y la demostración completa prueba la fuente actual. La integridad está verificada y `all_passed` sigue siendo falso por la tarea fallida. Subida pendiente de cierre.

Medios bimanuales: [animación](../results/bimanual/demo.gif), [contacto estéreo](../results/bimanual/demo-contact-stereo.png) y [gráficas](../results/bimanual/measurements.png). [Resumen con procedencia](../results/bimanual/summary.json). No hay procesos de simulación ni ventanas del proyecto pendientes.

**Referencia anterior de un brazo conservada.** El cuerpo tubular usa masas y muelles y un núcleo distal macizo de agarre; no es tejido humano ni un modelo anatómico validado. La referencia programada pasó 11/11 comprobaciones. La suite adaptable pasó 9/9: seis exposiciones (cuatro casos de ajuste/regresión y dos nuevos) y tres controles de parada o abstención. La visibilidad mínima durante el mantenimiento fue del 96–100 % según los 25 rayos del ensayo. Los seis casos necesitaron entre tres y nueve acciones.

La parada S de la interfaz corregida se ha probado mediante teclado en la ventana nativa: `operator_stop`, consignas sin cambios y desplazamiento residual aproximado de 0,187 mm. La interfaz desactiva los atajos internos de PyBullet. Archivo: `results/appendix-adaptive/operator-keyboard-gui.json`.

Animación actual: [demo.gif](../results/appendix-adaptive/demo.gif). Gráfica de medidas: [measurements.png](../results/appendix-adaptive/measurements.png). El modelo y las once pruebas de referencia están subidos en `10c9bcd`; el controlador adaptable, la interfaz, las evidencias y la documentación ampliada están subidos en `a37dd5e`. Se verificó la igualdad del hash local y remoto en `main`.

En las seis exposiciones, la fuerza resultante máxima de contacto estuvo entre 0,031 y 0,051 N y la extensión axial máxima entre 23,7 % y 35,5 %. La resultante se usa como proxy de tracción e incluye el cierre y la inercia; no es tensión aislada del tejido. Son magnitudes de este fantoma y no límites seguros de tejido humano. Los informes guardan compresión, eventos, acciones, condiciones y huellas del código. Los límites reactivos no garantizan impedir todo exceso de fuerza.

Documentación del modelo: [APENDICE_SINTETICO.md](APENDICE_SINTETICO.md), [BIMANUAL.md](BIMANUAL.md) y [GENERALIZACION_Y_PLATAFORMA.md](GENERALIZACION_Y_PLATAFORMA.md). La referencia Xi contempla endoscopio y hasta tres instrumentos; aquí hay dos PSM clásicos y una cámara virtual. El usuario quiere diversidad de situaciones: no atribuir capacidad universal a unos pocos fantomas.

**Precisión v2 verificada:** 20/20 regresiones y 100/100 casos nuevos con condiciones variadas quedaron por debajo de 2 mm. En los cien casos nuevos: error medio de 0,194 mm y máximo inferior a 0,267 mm. Los cinco controles negativos fallaron correctamente. Se corrigió la resistencia al giro en el contacto; es una mejora de la aproximación física del simulador, sin calibración frente a hardware. Véase [PRECISION_V2.md](PRECISION_V2.md).

**Primer prototipo dVRK operativo.** Python 3.11.15 está instalado en `.tools/python`, con entorno `.venv`, PyBullet 3.2.7 y Pillow 11.3.0. La compilación terminó correctamente. Se verificaron la física en CPU, la ventana nativa OpenGL con la gráfica Intel y el agarre por contacto sin uniones artificiales al objeto.

GitHub: [Bilzarbe/robot-pybullet-pick-place](https://github.com/Bilzarbe/robot-pybullet-pick-place), privado y vinculado como `origin`. Código, modelo, resultados y documentación subidos a `main`. La versión adaptable comprobada es `a37dd5e`; la versión de precisión rígida es `ddd9485`. Primera versión histórica: `42a3d3b`. Los commits posteriores de cierre de documentación no modifican el controlador probado.

Carpeta local: `C:\Users\Beñat\OneDrive\Documentos\ChatGPT\Beñat Proyecto Robot`. Escena principal: `src/bimanual_exposure.py`; interfaz manual: `src/interactive_bimanual.py`. `iniciar.ps1` abre los dos instrumentos y espera A para autorizar. `-Escena apendice` conserva un brazo; `-Escena precision` el cubo. La precisión rígida queda en `src/dvrk_pick_place.py`; la pinza cartesiana anterior permanece en `src/pick_place.py`.

## Equipo revisado

Windows 11 Pro, Intel Core i5-8265U de cuatro núcleos y ocho hilos, aproximadamente 8 GB de RAM y gráfica integrada Intel UHD 620. En la revisión inicial había 17,2 GB libres en C:. No hay GPU NVIDIA dedicada. Se descarta Isaac Sim para esta fase y se prueba PyBullet con una escena pequeña.

## Resultado comprobado y evidencias

Versión v2: [resumen de la suite](../results/precision-v2/summary.json), [cien casos independientes](../results/precision-v2/holdout-randomized.json), [regresión](../results/precision-v2/regression.json) y [control negativo](../results/precision-v2/negative-control.json). Se variaron masa, orientación, rozamiento y torque de mordaza dentro de los rangos de `PRECISION_V2.md`.

La GUI v2 también pasó la comprobación de precisión en la gráfica Intel. Animación de esa regresión: [results/precision-v2/demo.gif](../results/precision-v2/demo.gif). Las animaciones son GIF generados con TinyRenderer, no grabaciones de la ventana OpenGL. `iniciar.ps1 -Escena precision` exige precisión inferior a 2 mm y guarda sus informes manuales por separado.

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

La evaluación bimanual terminó con una pérdida de agarre pendiente de resolver. El controlador de exposición previo queda intacto; sus dos fallos históricos de orientación y estabilidad se conservan como `initial-`. Los nuevos ensayos de desarrollo se conservan como `development-`, sin contarlos como validaciones terminadas.

1. Investigar la pérdida de agarre del caso bimanual −18 grados y el mantenimiento prolongado, sin rebajar criterios. Tras usar ese caso para corregir, tratarlo como regresión y fijar otros casos independientes.
2. Especificar anatomía, instrumentos y métricas con un especialista; sustituir núcleo macizo y parche separado por contacto blando y estructuras conectadas validadas. Calibrar material y estudiar recuperación supervisada.
3. Añadir percepción desde imagen e incertidumbre, cámara ECM con trayectoria válida, puertos y pared abdominal. Mejorar planificación entre brazos antes del contacto. La configuración completa Xi aún no está implementada.

La definición anatómica y los criterios con significado clínico necesitan revisión especializada. Se usa Xi como referencia de arquitectura y dVRK clásico como modelo mecánico disponible; no son equivalentes ni se pretende una réplica completa del Xi.

## Cómo continuar en otra sesión

Leer este documento y `PLAN.md`, comprobar `git status` y consultar los JSON de resultados. Usar los comandos de `README.md`. Al terminar cada avance, actualizar este estado, el plan y el diario. No depender de recuerdos de la conversación.
