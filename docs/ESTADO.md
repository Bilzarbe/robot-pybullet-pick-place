# Estado del proyecto

Actualizado: 10 de diciembre de 2026, Europe/Madrid.

## Ampliación en curso: acceso y corte adaptativos

Se está evaluando una nueva versión en `src/adaptive_access.py` y `src/tracking_division.py`, con GUI `src/operative_ui.py`. El acceso de −18 grados ya completó los dos contactos y 2,5 s adicionales; una prueba integrada de ese caso completó también corte y elevación. Nominal y obstáculo invertido tienen pruebas de desarrollo completas. La matriz final con casos nuevos y controles aún no se ha cerrado; no atribuir los ensayos de desarrollo a una validación independiente.

Cambios: búsqueda de orientación de muñeca, rutas laterales, contacto medido y cámara oblicua; seguimiento de la sección y de los puentes que quedan unidos tras un corte parcial; visibilidad específica de las superficies de corte. Se mantienen los márgenes de planificación y los límites de fuerza, deformación y radio. Los 1,5 mm se comprueban respecto al objetivo material local observado; tras un corte parcial ese objetivo ya no es el promedio de los dos extremos separados. Los ensayos se guardan en `results/access-v2/` y `results/tracking-v2/`; la matriz congelada estará en `results/operative-v2/`.

Lo que sigue describe la versión entregada anterior y sus límites, que se conserva como referencia.

## Situación actual

Hay dos PSM clásicos del dVRK, un fantoma híbrido masa-muelles, una cámara virtual y una primera división mecánica del propio tubo. La escena predeterminada abre la interfaz `src/interactive_division.py`: A autoriza movimientos; K autoriza división; P/R pausa y reanudación; S parada bloqueada de ambos brazos; C/O cámara y vista general. `iniciar.ps1 -Demo` autoriza una demostración y `-Rapido` la ejecuta sin ventana.

**La pérdida de agarre de −18 grados se corrigió en el controlador de mantenimiento y pasó con 2,5 s adicionales de sujeción.** Se usa una aproximación de contacto con resistencia al giro de 0,8 mm y esfuerzo acotado, sin fijar el núcleo al robot. No es una calibración frente a hardware. Esta corrección no resuelve todas las geometrías: hay regresiones de agarre y acceso en otros casos.

El planificador experimental `planned_coordination.py` prepara un corredor y comprueba rutas en una copia cinemática aislada. Recuperó dos casos antes detenidos por cercanía. Es conservador y aún se abstiene en el propio −18 grados por falta de corredor, aunque el agarre de ese caso ya se mantiene en el controlador previo. No confundir ambas capacidades. El planificador no está integrado en la división predeterminada; los módulos son experimentos separados.

La división cambia la conectividad física: se eliminan únicamente muelles de la sección alcanzados por una envolvente virtual de 3,5 mm y las caras afectadas. En el nominal se cortaron 40 de 444 muelles en dos pasos; el segmento quedó desconectado de la base y se elevó conservando el agarre. La distancia entre anillos de la sección pasó de unos 3,04 a 9,70 mm. No se teletransporta ni se une el tejido a los instrumentos.

## Resultados actuales, separados por versión y rango

| Ensayo | Tareas completadas | Controles correctos | Observaciones |
|---|---:|---:|---|
| Mantenimiento bimanual v2: cinco regresiones | 3/5 | 7/7 | −18 grados reparado; fallos en +30 y acceso de +18 |
| Mantenimiento v2: ocho geometrías nuevas amplias | 3/8 | — | Cinco detenciones por proximidad, exposición o deformación |
| Planificador: tres regresiones | 2/3 | 3/3 | −18 se abstiene por corredor; nominal y corredor corregido pasan |
| Planificador: seis geometrías nuevas, rango más acotado | 3/6 | — | Otras tres se detienen por exposición, acceso o compresión |
| División: cuatro geometrías | 2/4 | 5/5 | Nominal y +12 pasan; obstáculo invertido fuera de zona y −18 pierde exposición |

No sumar porcentajes entre versiones o rangos distintos. Las paradas de positivos cuentan como tareas fallidas, aunque respondan a una alarma. Las seis geometrías finales fueron fijadas después de las correcciones; los casos usados para ajustar dejan de ser independientes. Los manifiestos conservan semillas y condiciones.

`results/research-status.json` verifica **41 informes**, sus huellas, conectividad, consignas tras parada y controles. `integrity_verified` es verdadero; `all_tasks_passed` sigue siendo falso. Todos los resúmenes están completos. La regresión sin cerrar pinzas está incluida; no se repitió la suite rígida porque `dvrk_pick_place.py` y sus parámetros permanecen intactos.

La GUI soportada se probó en Intel UHD 620: recibió P, R, K y S, permaneció abierta al pausar y volvió a ejecutar al reanudar. S durante la aproximación de división mantuvo las consignas de ambos brazos y dejó cero muelles cortados y el tubo conectado. Informe: `results/division/operator-interface-gui.json`. Los intentos fallidos de interfaz también se conservan. Se desactivan atajos después de preparar la escena, se registran teclas y se evita la vista vertical singular. El `--gui` del backend es de diagnóstico; usar la interfaz soportada.

## Archivos y reproducción

- [Animación desde cámara](../results/division/demo.gif), [segmento separado](../results/division/demo.png), [gráficas](../results/division/measurements.png).
- [Modelo, métodos, controles y límites](COORDINACION_Y_DIVISION.md).
- [Verificación conjunta](../results/research-status.json); resúmenes en `results/bimanual-v2/`, `results/planned-v1/` y `results/division/`.
- `src/coordinated_exposure.py`: agarre mantenido; `src/planned_coordination.py`: planificación conservadora; `src/synthetic_division.py`: backend físico y grabación; `src/interactive_division.py`: GUI.
- `.venv/Scripts/python.exe scripts/verify_research_state.py` comprueba evidencias sin repetir física. Las suites `validate_coordination_v2.py`, `validate_planned_coordination.py` y `validate_division.py` repiten los ensayos. Devuelven código 1 ante tareas positivas fallidas conocidas; no ocultar esos resultados.

Python 3.11.15, PyBullet 3.2.7, NumPy 2.2.6 y Pillow 11.3.0. Entorno principal `.venv`; análisis gráfico opcional `.tools/analysis`. No subir entornos ni cachés. Portátil Windows 11 Pro, Intel i5-8265U, unos 8 GB de RAM e Intel UHD 620. El cálculo es más lento que tiempo real; los GIF usan tiempo simulado y renderizado CPU, no una captura de la ventana.

## Alcance y límites importantes

No hay robot físico, paciente ni autonomía quirúrgica validada. Se utiliza un núcleo macizo para el agarre y una superficie masa-muelles simplificada. El parche para los dos contactos permanece separado del tubo; la división sí modifica el tubo. La herramienta conserva la pinza original con una envolvente virtual: no es una tijera validada ni un modelo de fuerzas de corte.

Faltan anatomía conectada y calibrada, cierre del muñón, vasos, hemostasia, energía, extracción del abdomen, percepción desde imagen, ECM y puertos funcionales. Hay dos instrumentos activos, cámara virtual y estado perfecto del simulador, no una réplica del Xi completo. Las alarmas son reactivas y el muestreo de rutas no garantiza ausencia continua de colisiones. La exposición excluyendo la herramienta de trabajo no equivale a visibilidad directa del punto de contacto.

## Historial que debe preservarse

- Precisión rígida v2: 100/100 nuevos y 20/20 regresiones por debajo de 2 mm, máximo de los cien inferior a 0,267 mm; cinco negativos correctos. [PRECISION_V2.md](PRECISION_V2.md), commit de código `ddd9485`.
- Fantoma de un brazo: 11/11 controles de referencia y 9/9 de exposición adaptable; 96–100 % de visibilidad geométrica en seis casos. Versiones `10c9bcd` y `a37dd5e`.
- Primer banco bimanual: 4/5 tareas y 7/7 controles. Fuente exacta y fallos en `results/bimanual/`; versión `fc09f8a` ya subida. Su verificador histórico corresponde a ese commit; los módulos actuales han cambiado y no deben atribuirse aquellos informes como si fueran nuevos.
- Modelo externo inalterado: SurRoL Classic PSM, commit `a903fa6de40b41e1cad12ddd2d4a6758ec78e817`, licencia y huellas en `assets/dvrk_psm/PROVENANCE.json`. No es Xi ni da Vinci 5.

GitHub privado: [Bilzarbe/robot-pybullet-pick-place](https://github.com/Bilzarbe/robot-pybullet-pick-place), remoto `origin`, rama `main`. Código, 41 informes, medios y documentación subidos en `ad22ab7`; se verificó igualdad del hash local y remoto. El cierre posterior solo modifica documentación. Carpeta local: `C:\Users\Beñat\OneDrive\Documentos\ChatGPT\Beñat Proyecto Robot`. No quedan escenas ni ventanas de prueba del proyecto ejecutándose.

## Próximo paso exacto

1. Mejorar agarres y orientación con validación frente a fantomas, conservando las regresiones +30, +18 y −18. La corrección actual tiene compromisos y no permite afirmar una mejora universal.
2. Estudiar por qué el planificador niega corredores y cómo mantener exposición al acceder al corte; no reducir márgenes ni alarmas solo para aumentar éxitos. Tras usar los seis casos nuevos para corregir, tratarlos como regresión y fijar otros.
3. Mejorar seguimiento local de la sección durante la división, contacto blando y recuperación supervisada tras corte parcial. Los fallos actuales de división no deben llamarse operaciones completadas.
4. Definir anatomía y criterios con especialistas; incorporar instrumento realista y física validada de corte, estructuras conectadas y cierre antes de atribuir relevancia quirúrgica. Añadir percepción e incertidumbre, ECM y puertos con trayectos válidos.

Para continuar: leer este estado, [PLAN.md](PLAN.md), [DECISIONES.md](DECISIONES.md) y [COORDINACION_Y_DIVISION.md](COORDINACION_Y_DIVISION.md); comprobar `git status`, resúmenes, fuentes y manifiestos. No depender de recuerdos de la conversación.
