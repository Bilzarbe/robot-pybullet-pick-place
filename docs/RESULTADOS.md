# Pruebas del prototipo

9 de diciembre de 2026. Equipo: Intel Core i5-8265U, 8 GB de RAM, Intel UHD 620, Windows 11 Pro. Python 3.11.15, PyBullet 3.2.7 y Pillow 11.3.0.

## Ampliación del 10 de diciembre: agarre, planificación y división

−18 grados completó el mantenimiento bimanual corregido con 2,5 s adicionales. La primera ampliación dio 3/5 regresiones y 3/8 nuevas, con 7/7 controles. El planificador posterior recuperó dos casos de proximidad, pero su validación quedó en 2/3 regresiones y 3/6 nuevas de otro rango, con 3/3 controles. Aún se abstiene en el acceso de −18, sin perder el agarre. No sumar tasas entre versiones.

La división del propio tubo completó 2/4 geometrías y 5/5 controles negativos, todos sin cortar ni desconectar cuando no correspondía. En el nominal se cortaron 40 enlaces en dos pasos locales, se comprobó la desconexión de la base y el primer brazo elevó el segmento; la distancia entre centros de anillos pasó de unos 3,04 a 9,70 mm. No es un modelo de fuerzas de tijeras ni de apendicectomía.

La GUI soportada recibió P/R/K/S y detuvo ambos instrumentos antes del corte, conservando el tubo conectado y consignas constantes. [Método y límites](COORDINACION_Y_DIVISION.md), [verificación de 41 informes](../results/research-status.json), [vídeo desde cámara](../results/division/demo.gif) y [gráficas](../results/division/measurements.png). Los resúmenes mantienen las tareas fallidas como fallidas; integridad no significa éxito total.

## Coordinación inicial de dos instrumentos, 9 de diciembre

**4/5 tareas completadas; 7/7 controles correctos.** Tres geometrías de regresión pasaron y de dos nuevas pasó una. El caso nuevo −18 grados perdió el agarre durante el trabajo, antes del primer contacto: ambos brazos se detuvieron con consignas constantes. Ese caso sigue siendo una tarea fallida. El resumen mantiene `all_passed: false`, con integridad de informes verificada.

En los cuatro éxitos el primer PSM mantuvo agarre y exposición y el segundo realizó dos contactos romos con al menos 70 pasos de contacto por punto y se retiró. Fuerza normal máxima del segundo instrumento: aproximadamente 0,00135 N; desplazamiento del parche: 0,090 mm. Exposición mínima sin oclusión del segundo instrumento: 100 %; contexto mínimo: 50–56,25 %. La visibilidad directa del punto de contacto llegó a cero por la herramienta, por lo que la exposición no equivale a visión directa. Se seleccionó otro encuadre virtual cuando fue necesario, sin simular un ECM.

Los siete controles comprueban orden de parada, falta de agarre, límite de fuerza, región protegida, contacto entre brazos, fuera de dominio y falta de autorización. Las derivas tras parar fueron inferiores a 0,5 mm y no hubo cambios de consignas. El control de contacto entre brazos llegó a contacto antes de parar: no demuestra evitación garantizada. La prueba GUI adicional con P/R/S pasó; la deriva de la segunda punta tras S fue aproximadamente 0,018 mm.

El parche elástico es un banco separado mecánicamente del tubo, no mesoapéndice. Las pinzas cerradas representan contacto romo, sin corte, energía ni anatomía calibrada. Los ensayos físicos usan la fuente conservada; el único cambio posterior es la conversión del búfer estéreo, verificada como diferencia exacta. La demostración completa con grabación pasó con la fuente actual. Condiciones, fuentes y resultados: [BIMANUAL.md](BIMANUAL.md), [resumen](../results/bimanual/summary.json), [animación](../results/bimanual/demo.gif), [estéreo en contacto](../results/bimanual/demo-contact-stereo.png) y [gráficas](../results/bimanual/measurements.png).

## Exposición del fantoma deformable: referencia anterior de un brazo

El fantoma híbrido masa-muelles incorpora un núcleo distal macizo de agarre. La referencia programada superó 11/11 comprobaciones de exposición y supervisión, registradas en [results/appendix/summary.json](../results/appendix/summary.json). El controlador con realimentación superó 9/9: seis exposiciones geométricas y tres controles de parada o abstención, en [results/appendix-adaptive/summary.json](../results/appendix-adaptive/summary.json).

Las seis exposiciones mantuvieron 96–100 % de visibilidad según los 25 rayos del ensayo y necesitaron entre tres y nueve acciones. Al invertir el obstáculo cambió el signo de la primera acción lateral. Dos geometrías se añadieron después de corregir las anteriores. La tracción máxima estuvo aproximadamente entre 0,031 y 0,051 N y la extensión axial máxima entre 23,7 % y 35,5 %. No son valores validados para tejido humano.

Se verificó la tecla S mediante entrada en la ventana nativa de la interfaz soportada: `operator_stop`, sin nuevas consignas y desplazamiento residual de la punta de 0,187 mm aproximadamente. El [informe GUI](../results/appendix-adaptive/operator-keyboard-gui.json) registra esa prueba por separado de las paradas inyectadas por guion.

[Animación de un brazo](../results/appendix-adaptive/demo.gif), [gráfica de medidas](../results/appendix-adaptive/measurements.png) y [definiciones, condiciones y límites](APENDICE_SINTETICO.md). En esta referencia anterior hay un PSM y geometría exacta del simulador. Estos resultados no evalúan percepción anatómica, tejido humano ni una operación completa.

## Mejora de precisión v2

Se corrigió la resistencia al giro en el contacto. La regresión de veinte posiciones ha pasado 20/20 con error inferior a 2 mm: media 0,172 mm y máximo 0,192 mm. La validación independiente ha pasado **100/100**, variando posición, orientación, masa, rozamiento y torque de mordaza: media 0,194 mm y máximo inferior a 0,267 mm. Los cinco controles negativos fallaron correctamente. Los resultados completos están en [PRECISION_V2.md](PRECISION_V2.md) y en `results/precision-v2/`.

La mejora cambia la aproximación física del contacto en el simulador; las propiedades no están calibradas frente a un instrumento real. El ensayo del cubo se conservará como regresión y el siguiente hito de investigación se define en [RUTA_APENDICECTOMIA.md](RUTA_APENDICECTOMIA.md).

## Versión inicial del brazo da Vinci Research Kit PSM

Modelo de SurRoL, commit `a903fa6de40b41e1cad12ddd2d4a6758ec78e817`. Escala 1:1, cubo rígido de 4 mm y 1 g, base de destino de 18 mm y simulación a 480 Hz. Las mallas y el URDF originales no se han modificado. No se han calibrado las propiedades físicas contra un robot real.

| Comprobación | Resultado | Evidencia |
|---|---|---|
| Recoger, transportar y dejar dentro de la base | 20 de 20 ensayos | [Lote dVRK](../results/dvrk-benchmark.json) |
| Precisión horizontal inferior a 2 mm | 9 de 20 ensayos | [Lote dVRK](../results/dvrk-benchmark.json) |
| Error horizontal medio y máximo | 1,56 mm y 2,95 mm | [Lote dVRK](../results/dvrk-benchmark.json) |
| Control negativo, mordazas abiertas | 0 de 3 recogidas, resultado esperado | [Control negativo](../results/dvrk-negative-control.json) |
| GUI nativa OpenGL | Tarea completada con Intel UHD 620 | [Ensayo GUI](../results/dvrk-gui.json) |
| Duración de la tarea en GUI, sin preparación | 9,8 s simulados en 15,15 s reales | [Ensayo GUI](../results/dvrk-gui.json) |
| Lote sin ventana | 196 s simulados en 34,93 s reales | [Lote dVRK](../results/dvrk-benchmark.json) |

La ventana nativa fue detectada y el registro de PyBullet confirmó `Vendor = Intel`, `Renderer = Intel(R) UHD Graphics 620`, OpenGL 4.6.0 y controlador 31.0.101.2135. La animación guardada se genera por CPU con TinyRenderer y no es una grabación de la ventana OpenGL.

## Criterios de éxito y precisión

El éxito básico exige elevar el objeto por encima de 25 mm, contacto simultáneo entre ambas mordazas y el objeto durante la elevación, apoyo final en la base, objeto completo dentro de sus límites, error de centro inferior a 6 mm, liberación del instrumento y estabilidad tras un segundo. No debe haber contactos del robot con la mesa o la base superiores a 0,01 N.

La meta de precisión inferior a 2 mm se conserva como una métrica separada. En los primeros ensayos se utilizaba como único criterio; `dvrk-before-release-tuning.json` conserva aquel lote, donde todas las colocaciones estaban sobre la base pero 7 no cumplían 2 mm. Se distinguieron posteriormente la tarea de colocación y la precisión para informar ambas por separado. Los ajustes de la versión inicial redujeron el error máximo, pero no resolvieron entonces la precisión consistente. La evaluación v2 se presenta al principio de este documento.

El centro remoto de movimiento no cambió en las poses inicial y final registradas. El seguimiento de la punta en los finales de movimiento fue muy preciso dentro del modelo; esto no mide la precisión de un robot físico. En la versión inicial, el giro del cubo y su desplazamiento al abrir las mordazas fueron el principal problema observado.

## Condiciones cubiertas y límites

Semilla 42. Origen: x entre −20 y −10 mm, y entre −12 y 8 mm. Destino: x entre 10 y 20 mm, y entre −8 y 12 mm. Se varían las posiciones, manteniendo tamaño, masa, rozamiento y geometría. No son veinte escenarios quirúrgicos diferentes.

El controlador obtiene directamente el estado del simulador, incluyendo el desplazamiento del cubo respecto a la punta y la altura de su parte inferior antes de soltar. No hay percepción mediante cámara. Los factores de velocidad física excluyen comprobaciones, pausas y renderizado; no equivalen a fotogramas por segundo.

La comprobación de contactos utiliza las geometrías de colisión que contiene el URDF. Varios eslabones superiores solo disponen de malla visual, por lo que este ensayo no valida autocolisiones ni contactos del brazo completo. Las masas, inercias y superficies de contacto del modelo son aproximaciones para simulación.

## Prueba inicial con pinza cartesiana

Antes de incorporar el PSM se comprobó el ordenador con una pinza propia de tres ejes lineales y un cubo de 36 mm. El lote completó 20 de 20 ensayos, con error aproximado de 10,99 mm. Tres controles negativos fallaron correctamente. Se conservan [lote](../results/benchmark.json), [control negativo](../results/negative-control.json), [GUI](../results/gui.json) y [animación](../results/demo.gif).

Estos resultados pertenecen a la pinza cartesiana y no se atribuyen al dVRK.
