# Agarre observado, paso por válvula y contactos de cámara

14 de diciembre de 2026. Revisión experimental `ObservedGraspWorkspace`, conservando las fuentes y evidencias anteriores. No se modifica el lanzador v3 ni se afirma autonomía quirúrgica.

## Corrección del establecimiento de agarre

El caso anterior `independent-04`, yaw aproximado +15,74°, no sujetaba el núcleo. El acercamiento ahora vuelve a observar su centro físico antes del cierre, mantiene la orientación de mordazas del escenario y acota los ajustes de posición. La punta se solicita 0,6 mm por debajo del centro, con altura mínima de 2,4 mm, para evitar el acercamiento demasiado bajo. Los ajustes posteriores son de hasta 0,3 mm; se limita el número de intentos y se conserva la parada si no se alinea. Son parámetros de ingeniería para el núcleo macizo del fantoma, no valores aplicables a tejido humano.

Se descartaron dos variantes, cuyos informes y fuentes permanecen guardados: seguir también la orientación completa del núcleo provocaba fuerzas excesivas; perseguir su posición con un objetivo más bajo no convergía. La candidata conserva fricción, contacto de penalización y límites de esfuerzo/fuerza/deformación. No se fija tejido al robot ni se sobrescriben sus poses durante la tarea.

## Válvulas e inserción

La primera sonda cilíndrica reveló que las hojas rectangulares chocaban con el collar. Reducirlas permitió paso central, pero bloqueó un paso descentrado. `ClearanceLeaflet` conserva hojas de tamaño completo y eleva el alojamiento hasta 9 mm sobre la entrada para que su barrido inferior quede libre del collar. El retorno sigue siendo una aproximación con motor de esfuerzo limitado, sin presión, gas ni prueba de estanqueidad.

Cuatro ensayos físicos con una sonda cilíndrica actuada: paso central y paso a 2 mm del centro completan inserción y retirada; un desplazamiento de 8 mm y un radio excesivo de 7 mm quedan bloqueados. Las hojas vuelven aproximadamente al cierre después de retirar la sonda. Los informes contienen trayectoria, contacto y ángulos. El pico agregado del caso descentrado fue aproximadamente 50,5 mN: la prueba demuestra paso, no seguridad clínica ni una cota estricta de fuerza.

**No es una validación de inserción completa del PSM.** La sonda es un actuador independiente y los PSM de la tarea de exposición siguen comenzando insertados. Se confirmó además una limitación del modelo externo: la malla de colisión del eslabón de rotación no cubre todo el vástago visual; en la postura comprobada su AABB alcanza aproximadamente z=45–64 mm, sin colisión de ese eslabón a z=120 mm. Los elementos proximales que carecen de colisión siguen sin ella. Hay que ampliar y verificar esa geometría antes de atribuir cobertura del vástago completo.

## Cámara y contacto

`SmoothScope` limita el cambio de consignas por paso de 1 ms: hasta 0,0005 rad por eje angular y 0,1 mm de inserción. No son límites estrictos de velocidad física. La cámara no cambia de pose mediante restablecimientos durante el ensayo.

La guarda de contacto con partículas, núcleo y cinta del fantoma se consulta antes de las demás guardas: un contacto normal agregado >2 mN enclava STOP. Se mantienen los controles existentes de pared, válvulas e instrumento. Un control coloca antes de autorizar un obstáculo fijo de tejido sintético en el trayecto de la cámara; otro solicita un trayecto que intersecta la herramienta PSM. Ambos detectan contacto nativo y mantienen las consignas de cámara y los dos brazos.

El ensayo de tejido alcanzó un pico aproximado de **2,04 N**. La alarma es reactiva y STOP conserva las consignas, sin congelar la física ni garantizar que la fuerza quede limitada al umbral. Esta prueba **no demuestra contacto seguro con tejido**. Su función es comprobar detección y enclavamiento; hacen falta calibración y una política de respuesta física distinta antes de atribuir seguridad quirúrgica.

El primer control sobre un punto del eje a z=120 mm no produjo contacto por la limitación de geometría descrita; se conserva como fallo de cobertura. El control añadido cerca de la herramienta sí ejerce contacto sobre geometría existente. No presentar este último como validación del vástago entero.

## Matriz congelada y resultados

| Grupo | Resultado |
|---|---:|
| Nominal, −18° y cuatro casos antes nuevos, ahora regresión | 6/6 exposiciones |
| Ocho situaciones nuevas, semilla 926041 | 5/8 exposiciones |
| Sin agarre, STOP, oclusión opaca y sin autorización | 4/4 controles |
| Sonda física: dos pasos y dos bloqueos | 4/4 |
| Contacto de cámara con tejido sintético/herramienta | 2/2 controles, con las limitaciones anteriores |

Los nuevos varían longitud tubular 28,5–31,5 mm, radio 2,375–2,625 mm, masa dinámica total del tubo 0,95–1,05 g, rigidez 1,65–1,95 N/m, yaw ±24°, traslaciones ±0,7 mm y objetivo ±1 mm/±0,3 mm. El núcleo de agarre continúa siendo macizo de 4 mm: no se ha probado una familia de diámetros de agarre blando.

`new-03`, `new-05` y `new-06` se detienen por `observed_grasp_alignment_budget` antes de completar la tarea. No se ajustó el controlador al lote. Si se usan para corregir, pasan a regresión y deberán fijarse otros independientes. La oclusión es una placa con geometría de rayos real y contactos mecánicos desactivados solo para ese control; termina por presupuesto, sin exposición completada. Esto no es reconocimiento de oclusión desde imagen ni recuperación autónoma de visibilidad.

Los dieciocho informes y 21 archivos fuente, incluido el ejecutor que define la inyección óptica, se congelan en `results/workspace-v2/manifest.json`. Tres escritores ejecutan particiones disjuntas; comprueban huellas antes/después y rechazan sobrescribir informes. La auditoría final verifica fuentes, condiciones, agarre, límites y consignas/topología de parada. Integridad verdadera, **todas las expectativas falsas** por los tres positivos nuevos fallidos. Los controles no se suman como tareas completadas.

```powershell
.\.venv\Scripts\python.exe scripts\verify_workspace_v2.py
# Solo para casos aún sin informe, conserva las evidencias existentes:
.\.venv\Scripts\python.exe scripts\validate_workspace_v2.py --shard 0
.\.venv\Scripts\python.exe scripts\validate_workspace_v2.py --shard 1
.\.venv\Scripts\python.exe scripts\validate_workspace_v2.py --shard 2
```

Todas las pruebas son DIRECT. No hay GUI ni vídeo nuevo. El reconocimiento desde imagen, campo de visión/calibración, cobertura completa de colisión del PSM, agarre blando, sellado, vasos, cierre y bolsa siguen pendientes. El siguiente paso es investigar los tres fallos de alineación, ampliar geometría de colisión y probar inserción del instrumento completo; después tendrá sentido avanzar con superficie anatómica continua y propiedades revisadas por especialistas.
