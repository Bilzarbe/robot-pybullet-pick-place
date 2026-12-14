# Puentes materiales y recuperación supervisada v4

14 de diciembre de 2026. Banco de exposición y división de fantoma híbrido, no procedimiento quirúrgico completo.

## Cambio y alcance

`BridgeDivision` conserva un enlace material por pasada para impedir alternancia de objetivos. Prioriza el puente más alejado de la base fija y se aproxima desde el lado actual hasta el alcance original de 1,5 mm, con reserva de 0,05 mm. La envolvente sigue siendo de 3,5 mm y solo se eliminan enlaces autorizados. La copia cinemática añade las partículas no permitidas después de un corte parcial: la superficie visual sola no cubría sus volúmenes de colisión. Los cuerpos físicos no se teletransportan ni se fijan al robot.

`SupervisedBridge` solicita una revisión PAUSED antes de continuar un corte parcial. Revoca el permiso anterior de división; R y A no liberan esa revisión. U solicita consentimiento nuevo para el movimiento y corte local, sujeto a agarre bilateral, fuerza, deformación, visibilidad, conectividad parcial y conservación de consignas/topología. El seguimiento dispone de tres segundos simulados, comprobados cada paso físico. Una parada por S, contacto o alarma sigue siendo terminal. No se reinicia automáticamente un STOP ni se reconstruye tejido.

En DIRECT, `recovery_action='authorize'` es una nueva autorización de test explícita y registrada, no una pulsación humana. Los controles `withhold` y `stop` conservan 38/40 enlaces cortados, grafo conectado y agarre. Las consignas de ambos brazos, esfuerzo de agarre y topología se mantienen durante revisión y parada. Las alarmas siguen siendo reactivas y los contactos de penalización no están calibrados frente a tejido o hardware.

## Evidencia

| Grupo | Resultado |
|---|---:|
| Diez regresiones v3 y dos cortes parciales anteriores | 12/12 |
| Seis nuevas, semilla 631904, mismos rangos sintéticos v3 | 6/6 |
| Diez controles previos y dos revisiones de corte parcial | 12/12 |

Treinta informes completos, catorce fuentes congeladas e instantáneas exactas en `results/operative-v4/`. Auditoría con integridad y expectativas verdaderas. No sumar estas cifras a otras versiones ni atribuir universalidad a seis geometrías. Los ocho restantes casos nuevos de v3 no forman parte de esta matriz seleccionada.

La primera ejecución fue interrumpida sin informes completos. La reanudación usa tres particiones disjuntas y conserva informes existentes, sin sobrescribirlos. No hubo ajustes a los seis nuevos. Los fallos de desarrollo, las primeras aproximaciones y sus fuentes se conservan en `results/bridge-development/`.

```powershell
.\.venv\Scripts\python.exe scripts\validate_operative_v4.py --shard 0
.\.venv\Scripts\python.exe scripts\validate_operative_v4.py --shard 1
.\.venv\Scripts\python.exe scripts\validate_operative_v4.py --shard 2
# Solo tras terminar los tres escritores:
.\.venv\Scripts\python.exe scripts\verify_operative_v4.py
.\.venv\Scripts\python.exe scripts\test_recovery_interlocks.py
```

La GUI experimental es `src/recovery_ui.py --case unseen-05`: A inicio, K división, P/R pausa ordinaria, U recuperación revisada y S parada terminal. Su teclado nuevo aún no se ha verificado en OpenGL; el intento no produjo un informe completo. No sustituye al lanzador soportado v3. La matriz usa DIRECT, sin nueva grabación ni afirmación de ejecución en tiempo real.

## Siguiente banco

`ConnectedAnatomy` añade una cinta elástica físicamente conectada al tubo. Tiene sus propias fuentes, informes y fallos; no participa en las cifras de división v4. Véase [DESARROLLO_ANATOMICO.md](DESARROLLO_ANATOMICO.md). Sigue faltando superficie anatómica continua, puertos funcionales, vasos, cierre y bolsa. Las cinco fases continúan como requisitos distintos en [FLUJO_OPERATORIO.md](FLUJO_OPERATORIO.md).
