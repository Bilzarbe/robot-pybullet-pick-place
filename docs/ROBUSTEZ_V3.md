# Robustez de contacto, exposición y división: revisión 3

10 de diciembre de 2026. La matriz final está completa: 10/10 regresiones, 8/10 casos nuevos y 10/10 controles. No confundir los éxitos de desarrollo con validación independiente ni una pinza que sostiene el núcleo con una tarea completa.

## Modelo de contacto y alcance

La candidata congelada es `src/contact_stable_division.py`. Mantiene el tubo masa-muelles y núcleo rígido; introduce contacto elástico de penalización entre núcleo y mordazas: rigidez declarada 5.000 N/m y amortiguación 2 N·s/m en cada cuerpo configurado. No convierte el núcleo en tejido deformable ni valida una pinza atraumática. Las propiedades combinadas las resuelve Bullet. No hay restricciones que unan tejido al robot ni cambios de posición del fantoma durante el ensayo.

Se fija la renovación de contactos en 0,5 mm antes de la primera integración y se mantienen 80 iteraciones, pasos físicos de 1 ms y sin subpasos añadidos. El cambio numérico y la compliancia alteran el modelo: una mejora de resultados no equivale a mayor precisión o seguridad en hardware. La escena rígida anterior permanece intacta y no se repite por estos cambios.

Se conservan fricción y radio angular de 0,8 mm, esfuerzo regulado anterior, y alarmas de resultante 0,25 N, suma normal 0,8 N y deformación axial 0,65. Se añade medición de penetración nativa del núcleo y parada si supera 0,4 mm. Esa cota de ingeniería impide presentar una penetración grande como un agarre correcto; no es un umbral de lesión. Las fuerzas y contactos se consultan cada paso. Las alarmas siguen siendo reactivas y no garantizan una cota estricta.

## Control y observación

Se estabiliza exposición con el mínimo existente del 80 %, se consulta el acceso de la segunda herramienta y se observan acciones tras ejecutarlas con motores. Se conserva la elección geométrica anterior cuando ofrece una acción; si su extrapolación larga no es viable se evalúan acciones menores y su deformación prevista. La reserva del predictor es 0,62, separada de la alarma física de 0,65. La anticipación de obstáculos de 10 mm evita escoger un paso corto que conduzca a una zona sin salida.

Antes de trabajar, si la deformación es alta, se prueba una alimentación proximal de hasta seis pasos de 0,4 mm, manteniendo el desplazamiento lateral de exposición. Si un paso pierde el corredor se vuelve mediante movimiento físico al punto anterior; no se restauran poses ni tejido. La primera versión de alivio devolvía la pinza hacia su inicio y cerraba el corredor de −18°. Se conservan esos fallos.

El segundo PSM busca orientaciones adicionales solo cuando falla el banco previo. Las rutas conservan 31 muestras y márgenes de 0,75 mm entre brazos y 0,15 mm frente al entorno. Ante una ruta no disponible se mantiene la consigna, evoluciona la física durante intervalos de 100 ms y se vuelve a observar, hasta dos veces. No se ignora una colisión ni se reduce el margen; las guardas siguen activas durante la espera.

Se amplía el banco virtual de cámara a 96 poses para suelo/parche y sección. Se seleccionan vistas con exposición ≥ 80 % y contexto ≥ 50 %; continuidad de contexto ≥ 40 %. Exposición sin oclusión intencional de la segunda herramienta, visibilidad directa y contexto siguen separados. En división se muestrean caras de labios y superficie vecina, no el antiguo objetivo del suelo. No hay ECM, trayecto validado de endoscopio ni percepción desde imagen; la vista nativa es una previsualización, sin calibración óptica.

Los dos contactos sobre el parche siguen requiriendo ≥ 1 mN durante ≥ 70 pasos cada uno. El parche continúa separado del tubo y no representa mesoapéndice. El corte sigue limitado a 40 enlaces autorizados, radio 3,5 mm y distancia de punta ≤ 1,5 mm al objetivo material local; tras un corte parcial se sigue un puente que permanezca unido. Se comprueban grafo desconectado, elevación > 2 mm entre anillos y agarre mantenido. Sigue siendo una pinza con envolvente virtual, sin tijeras ni fuerzas de fractura validadas.

## Diagnóstico conservado

`results/robust-development/` contiene intentos completos y fuentes exactas; `scripts/summarize_robust_development.py` verifica sus instantáneas y los separa por versión. No se suman como una tasa de éxito. Las colas interrumpidas sin informe final no cuentan como ensayos completos.

Se exploraron amplitudes/tiempos de movimiento, cierre, centrado, esfuerzo según brazo de palanca, preparación del agarre, orientación y parámetros numéricos. Algunos agarres oblicuos pasaron cuatro comprobaciones aisladas y luego fallaron al trabajar con el segundo PSM. No se promocionan esos diagnósticos como tareas completas. Los prototipos permanecen disponibles para investigar; la interfaz candidata usa únicamente `ContactStableDivision`.

El diagnóstico de contactos de `fresh-01` identificó un pico de 1,212 N en contactos del núcleo con las mordazas durante un cambio de geometría del contacto. En la primera revisión con contacto elástico, ese caso conservó agarre bilateral y máximo normal 0,424 N, con penetración máxima 0,097 mm, pero se detuvo por contexto visual: aún era una tarea fallida. Otro caso antes perdido por agarre completó corte y elevación. Esas observaciones son desarrollo; motivaron la última ampliación de vistas y el alivio proximal antes de congelar la matriz.

## Matriz final y reproducción

Diez geometrías conocidas (cuatro antiguas y los seis casos observados), diez nuevas con semilla `914027` y diez controles. Los nuevos conservan los rangos de la revisión 2: orientación ±24°, traslaciones ±1,4 mm, objetivo longitudinal ±2 mm/transversal ±0,6 mm, cámara inicial ±5 mm, rigidez 1,65–1,95 N/m y masa nodal 0,95–1,05 g. Son variaciones del fantoma, no anatomías clínicas.

Los controles prueban falta de autorizaciones, pinza abierta, corte deshabilitado, zona incorrecta, oclusión, fuerza, dominio y paradas antes/después del primer paso. Con las nuevas vistas, la antigua placa plana no cubre toda la observación: el control de oclusión usa además una envolvente opaca de radio 20 mm, con contactos mecánicos desactivados solo para ese ensayo. El cambio está declarado en el manifiesto; no se atribuye al control previo una cobertura que no tenía.

```powershell
.\.venv\Scripts\python.exe scripts\validate_operative_v3.py --group regression
.\.venv\Scripts\python.exe scripts\validate_operative_v3.py --group new
.\.venv\Scripts\python.exe scripts\validate_operative_v3.py --group controls
.\.venv\Scripts\python.exe scripts\verify_operative_v3.py
.\.venv\Scripts\python.exe src\robust_ui.py
```

La GUI mantiene A movimientos, K división, P/R pausa/reanudar, S parada bloqueada y C/O vistas. Se probó A/P/R/K/P/S en OpenGL, parando desde PAUSED durante la aproximación y antes de cortar; el informe está en `results/operative-v3/operator-gui.json`. No fue una división completa en GUI. La grabación de +12° usa física DIRECT y renderizado CPU; ambas evidencias se verifican por separado.

## Ruta anatómica solicitada

[FLUJO_OPERATORIO.md](FLUJO_OPERATORIO.md) conserva las cinco fases: acceso por puertos, exposición/liberación, control del mesoapéndice, cierre antes de sección de base y extracción en bolsa. Se especifican evidencias físicas y condiciones de paso. El banco actual carece de anatomía conectada y calibrada, vasos, hemostasia, cierre de base, bolsa, puertos funcionales y ECM. No es una apendicectomía validada.

## Cierre de la validación

Las cuatro geometrías conocidas y los seis casos observados de la revisión previa completan ahora la tarea. En las diez situaciones nuevas, `unseen-05` y `unseen-06` se detienen después de 38 cortes; el grafo sigue conectado y el agarre se mantiene. Motivos: contacto no previsto de la herramienta y límite del seguimiento, respectivamente. Ambos son fallos de tarea y requieren recuperación supervisada aún no implementada.

La auditoría final verifica treinta casos únicos y doce fuentes comunes, además de GUI y grabación. `integrity_verified=true` y `all_expectations_passed=false`. Se hicieron algunos ensayos por caso en paralelo con idéntico manifiesto. `unseen-09` se repitió al coordinar los escritores; ambas ejecuciones completaron con las mismas métricas mecánicas registradas y solo cuenta como un caso. Su primer resumen y el segundo informe se conservan; los detalles están en `execution-notes.json`. Las inicializaciones redundantes interrumpidas no se cuentan como ensayos completos.

Los casos nuevos no se usaron para ajustar esta versión. Si se usan ahora para corregir, deben pasar a regresión y fijarse otros independientes. Los manifiestos y protecciones de escritura preservan fuentes/condiciones anteriores. El script de resumen solo debe ejecutarse tras terminar los escritores, y no repite física.
