# Agarre mantenido, planificación bimanual y división del fantoma

Actualización integrada: consultar [ACCESO_Y_CORTE_V2.md](ACCESO_Y_CORTE_V2.md) y [ESTADO.md](ESTADO.md). Los resultados previos de esta guía son históricos y se conservan por versión.

Actualizado: 10 de diciembre de 2026. Investigación en simulación. No es una operación sobre tejido humano ni un modelo anatómico validado.

## Qué cambió respecto al banco de dos contactos

Se conserva la versión bimanual inicial en el commit `fc09f8a`: cuatro de cinco tareas completadas y una pérdida de agarre en el caso −18 grados. Sus informes permanecen en `results/bimanual/`. Tras utilizar ese caso para corregir, **ya es regresión, no un caso independiente**.

La ampliación está separada en tres módulos:

| Módulo | Función |
|---|---|
| `coordinated_exposure.py` | Mantenimiento del agarre, esfuerzo acotado y telemetría de deslizamiento relativo |
| `planned_coordination.py` | Preparar acceso bimanual y comprobar rutas del segundo instrumento en una copia cinemática |
| `synthetic_division.py` | División topológica local, separación del segmento y vista principal desde cámara |

La división predeterminada usa el controlador de mantenimiento y guardas nativas; el planificador conservador se evalúa por separado. Sus resultados y límites no se atribuyen automáticamente a la escena de división.

La base sigue siendo el modelo abierto Classic PSM de SurRoL: dos instrumentos activos, cámara virtual, fantoma masa-muelles y núcleo distal macizo sujeto por fricción. No hay uniones del fantoma al robot, sobrescritura de sus poses ni réplica del Xi completo. La [referencia de instrumental de Intuitive](https://www.intuitive.com/en-gb/products-and-services/da-vinci/instruments) incluye herramientas específicas para agarre y corte; nuestro segundo PSM conserva la pinza original y emplea una envolvente virtual de corte. No se atribuye geometría ni respuesta física de tijeras EndoWrist a esa pinza.

## Investigación del agarre

El núcleo giraba y salía de las mordazas al mantener tracción. Aumentar solo el límite de esfuerzo no resolvió el fallo. Se añadieron medidas del movimiento del núcleo respecto a la punta, compresión nativa y esfuerzo de mordaza. La resistencia al giro de un contacto puntual resultaba insuficiente para el momento del tubo largo. La nueva aproximación usa una longitud de resistencia al giro de 0,8 mm, constante desde la preparación del ensayo y menor que la semianchura de 2 mm del núcleo. También limita el esfuerzo de las mordazas a 0,0008–0,0016 N·m según la compresión medida, con objetivo de ingeniería de 0,45 N. La alarma original de compresión de 0,8 N permanece activa.

No se ha calibrado esa resistencia frente a hardware ni tejido. No equivale a descubrir una fuerza clínica segura ni a garantizar agarre en toda geometría. Se conservaron intentos fallidos con esfuerzo fijo y otras longitudes de contacto, incluyendo casos que empeoran. El caso −18 grados pasó una prueba con 2,5 segundos de mantenimiento adicional, pero la primera ampliación también encontró otros fallos de agarre, deformación, acceso y exposición. Se informan por separado y no se ocultan por el éxito de la corrección solicitada.

La selección de acciones mantiene los límites de fuerza y deformación. Los intervalos de asentamiento del controlador adaptable ahora llaman al método de avance de la escena derivada, para que el esfuerzo configurado se aplique también durante esos intervalos.

## Coordinación que tiene en cuenta el volumen de la herramienta

Ver una región por rayos no garantiza que las mordazas y el vástago tengan acceso. El planificador carga una copia aislada de ambos PSM, la región protegida, el suelo, el núcleo y la superficie deformada actual. **Solo en esa copia** se colocan articulaciones hipotéticas para comprobar rutas. La escena física y el fantoma no se teletransportan.

Antes de trabajar se comprueba el volumen completo del segundo instrumento en los dos puntos de contacto. Si falta acceso, el primer brazo puede ampliar la exposición con pasos de 1 mm en el plano y 0,8 mm de elevación, hasta cuatro acciones y únicamente si la extensión medida sigue por debajo del criterio preventivo del 50 %. Las alarmas originales siguen activas. No se aumenta el límite de deformación para hacer pasar un caso.

Cada segmento de ruta se consulta en 31 configuraciones intermedias. Se prueban rutas con puntos intermedios laterales y elevados; las aproximaciones y retiradas pueden usar otra posición de espera. Hay un margen geométrico de 0,75 mm entre brazos y de 0,15 mm frente a los demás obstáculos de planificación. El parche de contacto permitido se excluye de esa prueba de obstáculos. Las guardas de contacto reales permanecen activas durante el movimiento.

La superficie del tejido en la copia es un obstáculo estático por instante, no otro solver deformable. El muestreo no demuestra ausencia continua de colisiones ni cubre toda evolución del tejido. Si no encuentra acceso o ruta, la escena se detiene. Las inyecciones deliberadas de trayectorias peligrosas evitan el planificador para comprobar las alarmas nativas; no se cuentan como movimientos seguros planificados.

## Qué significa el corte implementado

La división actúa sobre el tubo que mantiene el primer brazo, no sobre el parche separado del ensayo de contacto. El segundo instrumento se aproxima a una sección sintética entre los anillos 2 y 3. Su pinza se abre y se cierra; una envolvente de radio 3,5 mm elimina únicamente los muelles que cruzan esa sección y cuyos puntos medios quedan dentro de su alcance. También se eliminan las caras de superficie afectadas. Se realizan pasos locales adicionales si quedan conexiones.

Se comprueban autorización de división, estado de ejecución, agarre bilateral y distancia de punta al centro de sección ≤ 1,5 mm. Ningún muelle situado fuera de la envolvente se elimina en ese paso. **No se elimina todo el tubo ni se muestra una separación ficticia manteniendo conexiones ocultas.** Los enlaces de flexión y diagonales cuentan igual que los axiales. Tras cortar, se comprueba el grafo: la base fija debe quedar desconectada del extremo distal. La masa de las partículas y del núcleo permanece en la física.

Después, el segundo instrumento se retira y el primero eleva 4 mm el segmento sujeto. El éxito requiere que el aumento de separación entre los dos anillos de la sección supere 2 mm, que el segmento siga sujeto y que no exista camino de muelles hasta la base. Se registran cantidad de enlaces, caras retiradas, posiciones, alcance y conectividad por cada paso de corte.

La primera prueba completa eliminó 40 de los 444 muelles en dos pasos locales, desconectó el segmento y aumentó la separación entre anillos de unos 3,04 a 9,70 mm. Es una división de un tubo sintético: **no hay cierre del muñón, mesoapéndice anatómico, vasos, hemostasia, energía, sangrado ni extracción del abdomen**. No constituye una especificación de apendicectomía. La pinza con envolvente virtual tampoco es un modelo de fuerzas de corte de tijeras. Como referencia conceptual de cambios topológicos, la [documentación de SOFA](https://sofa-framework.github.io/doc/simulation-principles/topology/) describe topología de mallas; aquí no se ha instalado ni utilizado SOFA.

## Cámara y operador

La vista principal de la división es una cámara virtual en perspectiva, campo de visión de 35 grados. Se conserva la selección de encuadre ante oclusión. La GUI puede alternar cámara y vista general. No hay brazo ECM, óptica calibrada, trayectoria del endoscopio ni reconocimiento anatómico desde imagen; las decisiones siguen usando el estado del simulador.

En ventana: A autoriza el movimiento, K autoriza la división, P pausa, R reanuda y S enclava la parada de ambos brazos. C selecciona cámara y O vista general. La autorización de corte es independiente de empezar a mover instrumentos. En modo sin ventana se debe proporcionar `--authorize-division` explícitamente; de lo contrario, se detiene antes de cortar.

```powershell
.\.venv\Scripts\python.exe src\interactive_division.py
.\.venv\Scripts\python.exe src\synthetic_division.py --auto-authorize --authorize-division --record results\division\demo.gif --output results\division\demo.json
```

Los GIF son renderizado CPU con tiempo simulado. No representan ejecución en tiempo real. El suelo y las estructuras siguen siendo un banco esquemático: la cámara y la división mecánica añaden capacidades, sin validar anatomía por su apariencia.

La GUI soportada es `interactive_division.py`, también usada por `iniciar.ps1`. Desactiva los atajos del visor después de preparar la escena, acepta eventos de pulsación o liberación y mantiene la ventana abierta durante una pausa aunque termine un intervalo de asentamiento. Limita la inclinación vertical del visor para evitar su singularidad. Registra las teclas y transiciones para verificar su recepción. El `--gui` del backend queda para diagnóstico, sin esas correcciones. La vista nativa es una previsualización, no óptica calibrada ni la misma proyección de 35 grados del GIF.

## Evidencias y límites de diversidad

Se conservan los ensayos intermedios en `results/bimanual-v2/`: cinco regresiones, ocho casos nuevos amplios y siete controles. La primera ampliación corrigió el −18 grados, pero solo completó tres de cinco regresiones y tres de ocho casos nuevos; los siete controles respondieron como se esperaba. Los demás se detuvieron por pérdida de agarre, cercanía entre brazos, pérdida de exposición o deformación. Esos casos revelan límites y no se cuentan como éxitos.

Dos casos con detención por cercanía pasaron después con preparación de corredor y planificación; al usarlos para corregir, se consideran desarrollo/regresión. Se fijó otra semilla para seis situaciones nuevas del planificador, con un rango más acotado y declarado en su manifiesto. No se suman los resultados de ese rango a los anteriores para aparentar una única tasa de éxito.

Las suites finales se guardan por separado, con manifiestos, huellas y resúmenes:

| Suite | Tareas completadas | Controles correctos |
|---|---:|---:|
| Planificador, tres regresiones | 2/3 | 3/3 |
| Planificador, seis casos nuevos con rango más acotado | 3/6 | — |
| División, cuatro geometrías | 2/4 | 5/5 |

En el planificador, −18 grados se detiene por falta de corredor: no por pérdida de agarre. Los seis casos nuevos tienen tres detenciones por ausencia de acción de exposición, acceso o compresión. La división pasa en nominal y +12 grados; se detiene ante obstáculo invertido por herramienta fuera de zona y en −18 por pérdida de exposición. Esos positivos fallidos siguen siendo fallos. Las cinco pruebas negativas de división conservan el grafo conectado y cero muelles cortados: sin autorización, pinza abierta, corte deshabilitado, parada previa y herramienta fuera de zona.

La interfaz corregida recibió P/R/K/S en ventana nativa, mantuvo la pausa sin cerrar, reanudó y se detuvo durante la aproximación del corte. El tubo quedó conectado y las consignas de ambos brazos no cambiaron tras S. El intento anterior que acabó prematuramente en `PAUSED` y el visor inicial con cámara singular se conservaron; no se cuentan como pruebas correctas. [Informe final GUI](../results/division/operator-interface-gui.json).

`scripts/verify_research_state.py` verifica 41 informes y sus huellas; conserva `all_tasks_passed: false`, separado de la integridad de las evidencias. [Resumen conjunto](../results/research-status.json). [Animación](../results/division/demo.gif), [segmento separado](../results/division/demo.png) y [medidas](../results/division/measurements.png).

```powershell
.\.venv\Scripts\python.exe scripts\validate_coordination_v2.py --group reference
.\.venv\Scripts\python.exe scripts\validate_coordination_v2.py --group new
.\.venv\Scripts\python.exe scripts\validate_planned_coordination.py --group reference
.\.venv\Scripts\python.exe scripts\validate_planned_coordination.py --group new
.\.venv\Scripts\python.exe scripts\validate_division.py
.\.venv\Scripts\python.exe scripts\verify_research_state.py
```

Las suites devuelven código 1 si un positivo se detiene, aunque sea una parada protectora correcta. Los informes antiguos corresponden a sus fuentes y commits, no se reinterpretan como pruebas del controlador actual. Cambios futuros hechos a partir de los nuevos resultados los convertirán también en regresión.
