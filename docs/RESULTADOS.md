# Pruebas del prototipo

9 de diciembre de 2026. Equipo: Intel Core i5-8265U, 8 GB de RAM, Intel UHD 620, Windows 11 Pro. Python 3.11.15, PyBullet 3.2.7 y Pillow 11.3.0.

## Brazo da Vinci Research Kit PSM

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

La meta de precisión inferior a 2 mm se conserva como una métrica adicional y pendiente. En los primeros ensayos se utilizaba como único criterio; `dvrk-before-release-tuning.json` conserva aquel lote, donde todas las colocaciones estaban sobre la base pero 7 no cumplían 2 mm. Se distinguieron posteriormente la tarea de colocación y la precisión para informar ambas por separado. Los ajustes finales redujeron el error máximo, pero no resolvieron la precisión consistente.

El centro remoto de movimiento no cambió en las poses inicial y final registradas. El seguimiento de la punta en los finales de movimiento fue muy preciso dentro del modelo; esto no mide la precisión de un robot físico. El desplazamiento al abrir las mordazas sigue siendo el principal problema observado.

## Condiciones cubiertas y límites

Semilla 42. Origen: x entre −20 y −10 mm, y entre −12 y 8 mm. Destino: x entre 10 y 20 mm, y entre −8 y 12 mm. Se varían las posiciones, manteniendo tamaño, masa, rozamiento y geometría. No son veinte escenarios quirúrgicos diferentes.

El controlador obtiene directamente el estado del simulador, incluyendo el desplazamiento del cubo respecto a la punta y la altura de su parte inferior antes de soltar. No hay percepción mediante cámara. Los factores de velocidad física excluyen comprobaciones, pausas y renderizado; no equivalen a fotogramas por segundo.

La comprobación de contactos utiliza las geometrías de colisión que contiene el URDF. Varios eslabones superiores solo disponen de malla visual, por lo que este ensayo no valida autocolisiones ni contactos del brazo completo. Las masas, inercias y superficies de contacto del modelo son aproximaciones para simulación.

## Prueba inicial con pinza cartesiana

Antes de incorporar el PSM se comprobó el ordenador con una pinza propia de tres ejes lineales y un cubo de 36 mm. El lote completó 20 de 20 ensayos, con error aproximado de 10,99 mm. Tres controles negativos fallaron correctamente. Se conservan [lote](../results/benchmark.json), [control negativo](../results/negative-control.json), [GUI](../results/gui.json) y [animación](../results/demo.gif).

Estos resultados pertenecen a la pinza cartesiana y no se atribuyen al dVRK.
