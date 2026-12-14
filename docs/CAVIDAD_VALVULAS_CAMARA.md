# Cavidad, hojas de válvula y cámara motorizada: investigación

14 de diciembre de 2026. `workspace_exposure.py` integra componentes físicos originales de ingeniería con el fantoma conectado. No es una pared abdominal calibrada ni un modelo dVRK ECM del fabricante. No hay paciente, robot real ni validación quirúrgica.

## Agarre y control

El caso −18° conectado perdía agarre. Pasos menores y una elevación inicial no bastaron; se conservan ambos intentos. Se identificó una incoherencia: el fantoma y la orientación de mordazas se giraban con el escenario, mientras que el desplazamiento de aproximación de −1 mm seguía en X global. `gentle_exposure.py` gira ese desplazamiento en el mismo sistema antes de ejecutar la trayectoria con motores. No cambia la pose del tejido durante el ensayo, el esfuerzo límite ni la fricción.

La tracción usa solicitudes de un cuarto del paso anterior y movimientos de 180 ms, seguidos de observación. Comprueba estabilidad de seis muestras cuando la exposición observada alcanza el objetivo declarado del 80 %, sin exigir primero la exposición transitoria del 96 % del controlador anterior. Mantiene el criterio final ≥80 %, las diez muestras de mantenimiento y todas las alarmas de fuerza/deformación. Este cambio de política y criterio de asentamiento se declara; no equivale a mejor precisión en hardware.

Nominal y −18° completaron exposición en el banco integrado. El fallo antiguo permanece en sus informes históricos y fuentes.

## Componentes nuevos

| Componente | Física implementada | Límites |
|---|---|---|
| Pared/cavidad | Caja rígida con techo, suelo y cuatro paredes; techo dividido en rectángulos alrededor de tres aberturas, acopladas a collares de acceso | Volumen de ingeniería de aproximadamente 200×160×220 mm, sin capas anatómicas, deformación, incisión ni insuflación |
| Hojas de válvula | Dos hojas articuladas por entrada, con contactos y retorno al cierre mediante motores de esfuerzo constante limitado a 1 µN·m | Aproximación de retorno elástico; sin modelo de gas, fuga, presión, estanqueidad o trócar validado |
| Cámara física simulada | Tres articulaciones motorizadas: dos angulares y una de inserción; vástago cilíndrico con colisiones, posición y orientación observadas desde la física | Mecanismo propio, no reproducción del ECM dVRK ni Xi; sin carro, óptica calibrada ni percepción desde imagen |

El techo y paredes son cuerpos con colisión; las hojas se desplazan por contacto. Los elementos proximales del URDF PSM que carecen de geometría de colisión siguen sin ella: no afirmar vigilancia de un carro o brazo completo. El antiguo parche separado se conserva y no representa mesoapéndice.

Los instrumentos y cámara comienzan insertados durante inicialización, antes de autorización. No se ha validado una entrada automática a través de pared ni una trayectoria completa de introducción de todos los instrumentos. Los collares permanecen en los centros remotos nativos, no en posiciones prescritas clínicamente.

La cámara utiliza la posición del eslabón real como ojo y su eje físico como dirección de vista. Los cambios solicitados se ejecutan con motores, sin restablecer articulaciones durante la tarea. Los objetivos se limitan a ±20° y 40–200 mm de inserción; son límites de comandos, no topes mecánicos validados. Se monitorizan contactos con instrumentos/pared, holgura de acceso y fuerza sobre hojas. STOP bloquea nuevas solicitudes de cámara, mantiene sus consignas y deja evolucionar la física. Las fuerzas y alarmas siguen siendo aproximaciones reactivas de ingeniería, no umbrales de lesión.

La exposición sigue midiendo rayos de oclusión desde el ojo, con estado exacto; no verifica por sí sola el campo angular del sensor ni reconocimiento en imagen. Falta ampliar las guardas específicas de cámara frente a tejido/órganos y probarlas con contactos inyectados. El banco actual no demuestra esas capacidades por haber mantenido distancia sin contactos de pared.

## Evidencia congelada

| Grupo | Resultado |
|---|---:|
| Regresiones nominal y −18° | 2/2 exposiciones |
| Cuatro geometrías independientes, semilla 740913 | 3/4 exposiciones |
| Controles sin agarre y parada a 2 s | 2/2 |
| Pruebas aisladas de techo, abertura, hojas y cámara | 5/5 |

Las cuatro nuevas varían orientación ±24°, traslaciones ±0,7 mm y objetivo longitudinal ±1 mm/transversal ±0,3 mm; masa y rigidez permanecen nominales. No se ajustó el controlador al lote. `independent-04`, yaw aproximado +15,74°, falla por `grasp_not_established`: es una tarea fallida, no un éxito de exposición. Si se usa para corregir, será regresión y deberán fijarse otros casos independientes.

En los positivos no hubo contacto normal medido con paredes; el máximo agregado sobre hojas fue aproximadamente 3,002 mN. No convertir ausencia de contacto en validación general de acceso ni esa fuerza en seguridad tisular. Las dos consignas PSM, el esfuerzo de agarre, la cámara y la topología se mantienen tras parada. No se corta ningún enlace ni se crea unión del tejido al robot.

`results/workspace-development/status.json` verifica ocho informes actuales, seis módulos nuevos/conectados con huellas antes/después, criterios y las cinco pruebas de componentes. Integridad verdadera, **todas las expectativas falsas** por el agarre nuevo fallido. Los positivos, controles y componentes se cuentan aparte.

Tres informes iniciales se excluyen de la validación congelada: se editó un controlador compartido mientras sus escritores seguían activos, por lo que su huella al retornar no identifica lo cargado al iniciar. Se conservan las fuentes, informes y la explicación en `execution-notes.json`; los ocho ensayos finales se ejecutaron después con huellas verificadas antes y después y sin cambiar fuentes. No mezclar sus cifras ni borrar esos diagnósticos.

```powershell
.\.venv\Scripts\python.exe scripts\verify_workspace_development.py
# Reproducción por caso; el programa rechaza sobrescribir evidencia existente.
.\.venv\Scripts\python.exe scripts\probe_workspace_exposure.py --yaw -18
.\.venv\Scripts\python.exe scripts\probe_workspace_exposure.py --new-case 3
```

Todas las pruebas son DIRECT. No hay nueva GUI ni grabación; el lanzador soportado sigue en v3. Los modelos y fuentes históricos permanecen intactos. Las instantáneas de `source-snapshots/` deben conservarse byte a byte, no ejecutarse como controlador vigente.

## Próximo paso

Investigar el establecimiento de agarre en `independent-04`, ampliar el lote de acceso y comprobar inserción/retirada de instrumentos a través de las hojas. Medir fuga/retención solo cuando exista un modelo de presión y sellado independiente. Para avanzar hacia la operación aún faltan anatomía continua y calibrada, adherencias, vasos y hemostasia, luz/cierre/prueba de fuga, bolsa, percepción y revisión con especialistas. Esta cavidad rígida y la cámara de ingeniería no completan esas fases.
