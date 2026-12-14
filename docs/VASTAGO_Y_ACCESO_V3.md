# Vástago con colisión y aproximación desde arriba

14 de diciembre de 2026. Revisión experimental `workspace-v3`, distinta de la referencia histórica `operative-v3`. Es exposición de un fantoma híbrido, no una operación completa ni validación sobre hardware.

## Modelo derivado

`assets/psm_shaft/psm.urdf` conserva el PSM Classic de SurRoL y añade un cilindro de colisión al eslabón de rotación: radio 2,5 mm, longitud 260 mm, centro local Z=−130 mm. Las mallas originales se referencian desde su carpeta intacta. `PROVENANCE.json`, `README.md` y `LICENSE.SurRoL` preservan atribución, licencia MIT y huellas. No es un Xi o da Vinci 5 ni cobertura de un carro completo.

Se mantienen límites articulares y valores declarados de masa/inercia del URDF. **La inercia que calcula Bullet cambia:** en el eslabón de rotación, los términos transversales pasan de aproximadamente 1,37e−8 a 1,99e−6 kg·m², unas 146 veces. La masa declarada de ese eslabón sigue siendo 0,33225 g. El cambio de colisión altera el modelo dinámico; no equivale a calibración ni puede compararse con precisión medida en hardware. La auditoría está en `results/psm-axial-access/dynamics.json`.

`ShaftWorkspace.setup` redirige únicamente las dos cargas del modelo físico durante inicialización. No sustituye poses durante la tarea. Los planificadores históricos que cargan otras copias no están actualizados para este derivado: el banco nuevo solo hace exposición, no contacto de trabajo ni corte planificado. No usarlo para atribuir seguridad al planificador de división.

## Tres casos de alineación corregidos

Más iteraciones y una medición final actualizada no bastaron: la mordaza abierta seguía empujando el núcleo. Subir solo la punta hasta su altura tampoco lo resolvió. Se conservan esos informes y fuentes en `results/shaft-development/`.

La candidata primero pasa por un punto 12 mm sobre el objetivo observado, con apertura intermedia de 0,35 rad en los positivos. Después desciende y vuelve a observar antes del cierre. Se mantienen fricción, límites de esfuerzo y alarmas. El control sin agarre conserva la apertura original y no cierra. No se fija tejido al robot ni se sobrescribe su posición. La parada por presupuesto usa una medición nueva después del último ajuste, no el error anterior al movimiento.

Los tres antiguos fallos y todas las geometrías observadas completan ahora el ensayo con contactos bilaterales y exposición sostenida. El núcleo sigue siendo macizo, no tejido blando validado; el controlador usa estado exacto y no percepción desde imagen.

## Matriz final

| Grupo congelado | Resultado |
|---|---:|
| Todas las catorce geometrías positivas observadas de workspace-v2, ahora regresión | 14/14 exposiciones |
| Seis geometrías nuevas, semilla 508219 | 6/6 exposiciones |
| Sin agarre, STOP, oclusión y sin autorización | 4/4 controles |

Las nuevas conservan los rangos de workspace-v2: longitud 28,5–31,5 mm, radio 2,375–2,625 mm, masa dinámica tubular 0,95–1,05 g, rigidez 1,65–1,95 N/m, yaw ±24°, traslaciones ±0,7 mm y objetivo ±1 mm/±0,3 mm. El núcleo de agarre permanece de 4 mm. No se ajustó el controlador al lote nuevo; estos pocos fantomas no demuestran universalidad.

Los 24 informes, condiciones y 25 fuentes/activos se verifican en `results/workspace-v3/status.json`, con huellas antes/después, modelo realmente cargado, agarre, límites y consignas de los dos brazos/cámara tras STOP. Integridad y expectativas verdaderas. No sumar los controles como tareas completadas ni combinar porcentajes con modelos anteriores.

```powershell
.\.venv\Scripts\python.exe scripts\verify_workspace_v3.py
```

La ejecución por `--shard 0/1/2` conserva informes existentes y solo ejecuta los pendientes. No modificar fuentes ni regenerar el modelo mientras haya escritores. Para otra revisión de física, crear carpeta/modelo y manifiesto nuevos. Las instantáneas de `source-snapshots/` deben conservarse byte a byte.

## Contactos de cámara

El control que antes no encontraba colisión sobre el eje a z=120 mm detecta ahora `camera_instrument_contact` con geometría nativa del modelo derivado. Se repite también la inyección de tejido sintético y se obtiene `camera_tissue_contact`. Cámara y ambos brazos mantienen consignas tras enclavamiento. Los informes conservan el SHA del modelo y los resultados antiguos fallidos siguen intactos.

Son alarmas reactivas, no pruebas de contacto seguro. El control de tejido alcanza alrededor de 2,04 N. STOP mantiene consignas y deja evolucionar la física; todavía falta una respuesta de fuerza/admitancia calibrada y comprobada. La óptica, campo de visión y reconocimiento anatómico desde imagen tampoco están validados.

## Paso axial con el PSM, no una sonda

`validate_psm_axial_access.py` mueve el conjunto PSM derivado mediante sus articulaciones, incluyendo vástago, muñeca y mordazas cerradas. No se restablecen articulaciones durante el recorrido. Se registra trayectoria XYZ, inserción, contactos, holgura geométrica del eje y AABB final de la parte distal.

La retirada pasiva inicial se enganchó en las hojas y se conserva como fallo. Con una solicitud de apertura de hojas antes de retirar, el positivo completa entrada y salida; es una autorización programada del ensayo, no una verificación de operador en GUI. La holgura mínima del eje en el positivo fue aproximadamente 3,5 mm y la parte distal termina fuera de la abertura. El negativo descentrado detecta choque y mantiene consignas durante 250 pasos adicionales.

**Límites importantes del banco:**

- La entrada está a z=180 mm, 40 mm por debajo del RCM nativo. Así puede salir la parte distal sin ampliar los límites originales de inserción. Solo se ensaya movimiento axial con orientación fija: no se valida pivote, acoplamiento al trócar en RCM ni entrada quirúrgica.
- Las hojas son un mecanismo rígido simplificado; abrirlas evita el enganche del modelo, sin demostrar cómo se comportaría una válvula real ni su estanqueidad.
- El negativo llega a un pico normal aproximado de **110 N**, con los límites de actuador heredados del ensayo. La detección reactiva no impide ese exceso. No es un resultado de seguridad ni una fuerza clínica; hay que revisar actuadores, inercia, compensación y control de interacción antes de extrapolar.

`results/psm-axial-access/report-supervised-path.json` contiene el positivo y el negativo con auditoría de recorrido y parada. Se conservan `report.json` (retirada enganchada), las revisiones de diagnóstico y sus condiciones. Los contactos de cámara están en `results/access-roundtrip/*-shaft.json`.

## Continuación

Antes de añadir maniobras destructivas: calibrar dinámica y respuesta de contacto, reducir/verificar fuerzas de acceso y modelar acoplamiento e inserción en el RCM correcto. Después avanzar con superficie anatómica continua, adherencias y evaluación con especialistas. Vasos, hemostasia, luz/cierre, fuga, bolsa y percepción siguen pendientes. El lanzador soportado continúa en la referencia v3 histórica; esta revisión es DIRECT, sin GUI ni vídeo nuevo.
