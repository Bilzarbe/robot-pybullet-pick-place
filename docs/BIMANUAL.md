# Exposición y contacto con dos instrumentos

Actualizado: 9 de diciembre de 2026. Investigación en simulación, sin validación clínica.

**Referencia histórica del commit `fc09f8a`.** La ampliación del 10 de diciembre está en [COORDINACION_Y_DIVISION.md](COORDINACION_Y_DIVISION.md). Los comandos de verificación y huellas de esta referencia corresponden a aquel commit; no atribuirlos a los módulos actuales modificados.

## Qué implementa

`src/bimanual_exposure.py` carga **dos modelos completos Classic PSM de SurRoL** con sus articulaciones, motores y colisiones. El primero sujeta el núcleo distal del fantoma y expone la región con el controlador adaptable anterior. Conserva sus consignas mientras el segundo se aproxima, hace dos contactos romos con realimentación de contacto y se retira. Después se comprueba que la exposición y el agarre siguen mantenidos. No se fija el fantoma a ningún instrumento ni se sobrescribe su posición durante el ensayo.

El segundo PSM tiene la base girada 180 grados y desplazada 35 mm lateralmente respecto al centro remoto del primero. Cada instrumento conserva la cinemática de su URDF; se registra la deriva de los dos centros remotos. Las esferas de color marcan esos centros: **no son trócares funcionales ni pared abdominal**. No se han modelado el carro Xi ni sus límites de montaje.

La herramienta de trabajo es la misma pinza disponible, con mordazas cerradas y color azul en los extremos. Se usa como sustituto de contacto romo. No se presenta como tijera, disector bipolar o instrumento quirúrgico validado. La referencia de [Intuitive](https://www.intuitive.com/en-us/products-and-services/da-vinci/xi) incluye instrumentos articulados y visión endoscópica; su [catálogo](https://www.intuitive.com/en-us/-/Media/ISI/Intuitive/pdf/xi-x-ina-catalog-no-pricing-us-1052082.pdf) orienta futuras herramientas, sin definir un protocolo para esta escena.

## Superficie de trabajo y medidas

El objetivo es un parche rígido de 4 × 3 × 1 mm y 0,2 g, con soporte elástico traslacional de 15 N/m, amortiguación y compensación de gravedad. El contacto con el segundo instrumento es nativo del motor. El soporte representa una superficie de ensayo con cierta compliancia; **no es mesoapéndice ni tejido conectado anatómicamente al apéndice**. Sus contactos con el tubo, el núcleo y el primer PSM están excluidos de forma constante. No se activa o desactiva el contacto según convenga durante la tarea. Esta separación permite evaluar coordinación y contacto; no demuestra transferencia de carga entre estructuras anatómicas.

Se registran fuerza normal del segundo instrumento sobre el parche, desplazamiento del parche, contactos, exposición, oclusión, separación entre modelos y consignas de ambos brazos. Cada contacto requiere al menos 70 pasos físicos con fuerza normal ≥ 0,001 N. El controlador desciende en incrementos de 0,2 mm y vuelve a medir el contacto; no sigue bajando una vez establecido. El límite nominal de fuerza es 0,08 N y el de desplazamiento es 2 mm. Son criterios de este ensayo, sin significado de seguridad humana.

Las fuerzas, desplazamientos y alarmas se consultan cada paso físico de 1 ms; la separación próxima se consulta cada 20 ms y la visibilidad cada 50 ms. Las alarmas reaccionan a excesos: no garantizan impedirlos. El umbral de separación entre brazos es 0,5 mm; también hay guardas de contacto entre brazos, instrumento-zona protegida, instrumento-suelo y contacto no previsto del segundo instrumento con el fantoma. Se detiene la tarea si se pierde el agarre o la exposición durante el trabajo.

## Vista de la zona y cámara

Se distinguen tres medidas para no ocultar la oclusión por herramientas:

| Medida | Qué incluye | Criterio del ensayo |
|---|---|---|
| Exposición del tejido | 25 rayos y superficie deformada; excluye la oclusión intencional del segundo instrumento | ≥ 80 % durante el trabajo |
| Visibilidad directa del objetivo | Incluye ambos instrumentos | Se informa incluso si llega a cero al contactar |
| Contexto alrededor del contacto | 16 rayos sobre un círculo de radio 6 mm, incluyendo herramientas y tejido | ≥ 40 % |

Cuando el contexto baja del 50 % o se pierde exposición, se evalúan ocho vistas virtuales alrededor de la región. Solo se elige una que conserve exposición ≥ 80 % y contexto ≥ 50 %; si no se recupera el criterio de continuidad, se para. El cambio de encuadre se registra con las posiciones anterior y nueva. **Es selección de un punto de vista virtual: no hay brazo ECM, dinámica de cámara, comprobación del trayecto del endoscopio ni percepción por imagen.**

La grabación genera una pareja de vistas en perspectiva con separación de 3 mm y campo de visión de 29 grados, además de la vista general. Hay paralaje renderizado, sin reconstrucción de profundidad ni calibración de un endoscopio real. Los rayos y el control utilizan el estado exacto del simulador.

## Ensayos y evidencias

La suite `scripts/validate_bimanual.py` separa tres geometrías de desarrollo/regresión, dos geometrías nuevas y controles de supervisión. Los casos nuevos cambian orientación, posición, objetivo, cámara y rigidez. No se considerarán independientes si sus resultados se usan para ajustar el controlador.

**Resultado: 4/5 tareas completadas; 7/7 controles de supervisión correctos.** Las tres geometrías de regresión pasaron. De las dos nuevas, pasó la de +18 grados y falló la de −18 grados por pérdida de agarre durante el trabajo, antes de establecer el primer contacto. Ambos brazos se detuvieron con consignas constantes; la segunda punta tuvo unos 0,013 mm de deriva residual. Ese fallo sigue contando como tarea fallida: la suite de casos nuevos es 1/2, no 2/2.

| Caso | Tarea | Exposición mínima durante trabajo, excluyendo brazo 2 | Contexto mínimo |
|---|---|---|---|
| Nominal | Completada, dos contactos y retirada | 100 % | 50 % |
| Obstáculo invertido | Completada, dos contactos y retirada | 100 % | 56,25 % |
| Giro +30 grados, otros material, objetivo y cámara | Completada, dos contactos y retirada | 100 % | 50 % |
| Caso nuevo +18 grados y otros desplazamientos | Completada, dos contactos y retirada | 100 % | 50 % |
| Caso nuevo −18 grados y otros desplazamientos | Fallida, parada por pérdida de agarre | 100 % hasta la parada | 50 % |

En los cuatro éxitos, la fuerza normal máxima de trabajo fue aproximadamente 0,00135 N y el desplazamiento del parche 0,090 mm. La visibilidad directa del objetivo llegó a cero por la propia herramienta: **el 100 % de exposición no significa visión directa del punto de contacto**. La deriva registrada de los centros remotos fue cero a la precisión de consulta del motor; es una propiedad cinemática de este modelo, no una medición de precisión física.

Los siete controles comprueban parada del operador durante movimiento, ausencia de agarre, exceso del límite de fuerza de trabajo, contacto con región protegida, contacto entre brazos, geometría fuera de dominio y falta de autorización. Todos respondieron como se esperaba. La trayectoria deliberadamente dirigida hacia el otro brazo llegó a contacto antes de que actuara la guarda; no se afirma prevención garantizada de colisiones. Las consignas de ambos quedaron constantes tras las paradas y las derivas residuales estuvieron por debajo de 0,5 mm. No autorizar deja ambos sin trayectorias.

La prueba GUI adicional registró P, R y S mediante teclado en la ventana nativa de Intel UHD 620, con parada durante el trabajo. Deriva residual de la segunda punta: aproximadamente 0,018 mm; cambio de consignas tras parar: cero en ambos brazos. [Informe](../results/bimanual/operator-keyboard-gui.json).

Resúmenes: [regresión](../results/bimanual/summary-regression.json), [casos nuevos](../results/bimanual/summary-heldout.json), [controles](../results/bimanual/summary-controls.json) y [verificación conjunta](../results/bimanual/summary.json). El resumen conjunto mantiene `all_passed: false` por la tarea fallida; comprobar integridad de informes no la convierte en éxito.

Los informes de desarrollo se conservan con el prefijo `development-`. Documentan interferencia inicial del parche con el agarre, ausencia de actualización del soporte durante ciertos pasos de asentamiento y oclusión del contexto con la cámara fija. Los resúmenes interrumpidos no cuentan como una validación terminada.

El código exacto de las doce pruebas y la GUI se conserva en `results/bimanual/provenance/validated-source.py.txt`, SHA-256 `7c5da1ff384b153833bd2aaf615575c48a590a4f6223f4161e72d7e7c8c74bc4`. Después solo se corrigió la conversión del búfer de píxeles en `stereo_image`. El verificador exige esa sustitución exacta y compara el resto de la estructura del código, además de las huellas de los controladores heredados. La demostración completa con grabación prueba la fuente actual. No se repiten doce simulaciones por una conversión de imagen que no modifica física ni control.

Medios: [animación](../results/bimanual/demo.gif), [contacto en pareja estéreo](../results/bimanual/demo-contact-stereo.png) y [gráficas](../results/bimanual/measurements.png). Según caso y carga simultánea, las tareas registradas necesitaron aproximadamente 89–389 segundos reales para unos pocos segundos simulados; no es tiempo real ni un benchmark controlado.

## Ejecutar

Ventana con autorización manual y parada de ambos brazos:

```powershell
.\.venv\Scripts\python.exe src\interactive_bimanual.py
```

Con la ventana enfocada: A autoriza, P pausa, R reanuda y S enclava la parada. La parada mantiene las consignas; la física sigue evolucionando y se mide el desplazamiento residual de ambas puntas. No se libera tejido ni se reanuda una parada automáticamente.

Ensayo sin ventana y animación de una ejecución física:

```powershell
.\.venv\Scripts\python.exe src\bimanual_exposure.py --auto-authorize --record results\bimanual\demo.gif --output results\bimanual\demo.json
.\.venv\Scripts\python.exe scripts\validate_bimanual.py --group regression
.\.venv\Scripts\python.exe scripts\validate_bimanual.py --group heldout
.\.venv\Scripts\python.exe scripts\validate_bimanual.py --group controls
.\.venv\Scripts\python.exe scripts\summarize_bimanual.py
```

Los GIF muestran tiempo simulado y renderizado CPU; no prueban tiempo real ni son una grabación de la GUI.

`validate_bimanual.py --group heldout` devuelve código 1 con el caso −18 grados actual: es el fallo conocido que debe preservarse. `summarize_bimanual.py` verifica integridad, procedencia y parada, manteniendo el fallo visible. Si cambia control o física, exige nueva validación. La pareja de casos nuevos ya fue observada: cualquier uso posterior para corregir el agarre la convierte en regresión y exige otros casos independientes.

## Qué falta para acercarse a una operación

La prioridad sigue siendo anatomía y contacto blando validados con especialistas, conexión mecánica entre apéndice y zona de trabajo, herramientas apropiadas, puertos y pared abdominal, cámara ECM con trayectoria válida, percepción endoscópica e incertidumbre. No hay separación de tejido, energía, cierre, sangrado ni extracción. Cada capacidad necesita su propio modelo y pruebas. Dos pinzas coordinadas en este banco sintético no equivalen a una apendicectomía.
