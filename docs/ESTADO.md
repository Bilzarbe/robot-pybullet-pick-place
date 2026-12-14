# Estado del proyecto

Actualizado: 14 de diciembre de 2026, Europe/Madrid.

## Último avance: vástago con colisión y aproximación vertical

Modelo derivado en `assets/psm_shaft/`: añade un cilindro de colisión al eslabón de rotación y conserva los activos originales, licencia y límites articulares. El control de contacto de cámara sobre el tramo antes ausente detecta ahora colisión. La aproximación desde arriba con apertura intermedia completa en desarrollo los tres antiguos fallos de alineación; las variantes de más iteraciones y mayor altura solas no bastaron y se conservan.

El banco axial usa el PSM derivado real (vástago/muñeca/mordazas) y completa inserción/retirada al abrir las hojas antes de retirar; la retirada pasiva anterior se enganchaba. La entrada del banco está 40 mm por debajo del RCM para poder salir con los límites articulares originales: no valida pivote ni acoplamiento quirúrgico. El negativo descentrado produce fuerzas grandes antes de la parada; no hay garantía de fuerza segura.

Matriz `results/workspace-v3/` terminada y auditada: **14/14 regresiones, 6/6 nuevas y 4/4 controles**, con 25 fuentes/activos congelados antes/después. Todos los tres antiguos fallos de alineación completan; los seis nuevos no se usaron para ajustar. Integridad y expectativas verdaderas. Los controles de cámara con vástago y tejido sintético también pasan. [Detalle y límites](VASTAGO_Y_ACCESO_V3.md).

Advertencias comprobadas del modelo: la inercia transversal calculada por Bullet cambia unas 146 veces al ampliar la colisión, pese a conservar masa/inercia declaradas. El negativo axial alcanza ~110 N antes/durante enclavamiento; la alarma no garantiza fuerza segura. El paso axial usa entrada 40 mm bajo RCM y apertura programada de hojas antes de retirar: no valida acoplamiento/pivote clínico. Próximo paso: dinámica, respuesta de fuerza y acceso en RCM correcto antes de ampliar anatomía/corte. Lanzador v3 histórico intacto; todos los escritores han terminado, sin GUI/vídeo nuevos. Las secciones siguientes son historia.

## Último avance: agarre observado y acceso v2

`observed_grasp_workspace.py` corrige el establecimiento de agarre del antiguo `independent-04` observando el centro antes de cerrar y evitando una aproximación demasiado baja. Sin cambiar fricción/esfuerzo, la matriz congelada completa **6/6 regresiones, 5/8 nuevas y 4/4 controles**. Nuevos `new-03/05/06` agotan el presupuesto de alineación y son fallos de tarea. `results/workspace-v2/status.json`: integridad verdadera, todas las expectativas falsas. [Detalle y reproducción](AGARRE_OBSERVADO_Y_ACCESO_V2.md).

También pasan cuatro controles físicos de paso/bloqueo con sonda actuada y dos inyecciones de contacto de cámara. Se corrigió la interferencia de hojas con el collar elevando el alojamiento. La cámara limita cambios de consignas y detecta contacto con el fantoma. El control de contacto llegó a ~2,04 N: la alarma reactiva y el enclavamiento no garantizan una cota segura de fuerza.

La inserción probada usa sonda, no PSM completo. Se confirmó que la malla nativa no cubre todo el vástago; un control lejano no produce contacto, mientras el control junto a la herramienta sí lo detecta. Es una limitación pendiente, no cobertura total validada. Próximo paso: los tres fallos nuevos, geometría completa e inserción real del modelo. Anatomía continua/calibrada, visión, gas/sellado, vasos, cierre y bolsa siguen pendientes. Lanzador v3 sin cambios; no hay GUI ni vídeo nuevos. Las secciones siguientes son historia.

## Último avance: cavidad rígida y cámara motorizada

`workspace_exposure.py` integra techo/suelo/cuatro paredes con colisiones, tres entradas con hojas articuladas de retorno y una cámara propia de tres ejes con motores y vástago físico. Es un prototipo de ingeniería: **no una pared abdominal calibrada, válvula estanca ni réplica del ECM dVRK**. La cámara observa desde la posición/orientación medidas del eslabón. Instrumentos y cámara comienzan insertados antes de autorización; no hay entrada automática validada.

Corregido −18° conectado mediante coherencia de coordenadas del acercamiento, sin cambiar fricción ni esfuerzo de agarre, junto a tracción en pasos pequeños y asentamiento al objetivo del 80 %. **2/2 regresiones (nominal/−18°), 3/4 nuevas y 2/2 controles; 5/5 componentes aislados.** `independent-04`, aproximadamente +15,74°, no establece agarre y sigue siendo fallo de tarea. Auditoría en `results/workspace-development/status.json`: integridad verdadera y todas las expectativas falsas. [Detalle, límites y reproducción](CAVIDAD_VALVULAS_CAMARA.md).

Se preservan intentos fallidos y tres diagnósticos iniciales excluidos por edición compartida durante ejecución (`execution-notes.json`). Los ocho ensayos finales tienen huellas verificadas antes/después y fuentes sin cambios durante el lote. El lanzador soportado sigue en v3; no hay GUI ni vídeo nuevo. Próximo paso: establecimiento de agarre del caso nuevo, acceso/inserción y calibración; siguen pendientes gas/sellado, anatomía continua, vasos, cierre, bolsa y percepción. Las secciones siguientes son historia de etapas previas.

## Último avance: acceso restringido experimental

`src/port_exposure.py` añade dos collares con colisiones reales en los RCM nativos, holgura del vástago que considera inclinación/espesor y guardas de contacto. La cámara virtual se restringe a una entrada y un cono, sin banco libre de vistas. **Dos exposiciones de desarrollo completadas (nominal/+12°), tres controles correctos (sin agarre, puerto descentrado, parada) y tres comprobaciones físicas de abertura/bordes correctas.** Auditoría en `results/access-development/status.json`; detalle en [PUERTOS_Y_CAMARA.md](PUERTOS_Y_CAMARA.md).

Los collares no son una pared abdominal completa ni una geometría clínica de puertos. No hay válvula, apertura, gas, ECM físico ni percepción desde imagen. No se resuelve todavía −18° de la exposición conectada. El módulo permanece experimental, DIRECT, sin GUI nueva verificada; el lanzador v3 no cambia. Próximo paso: ampliar acceso/inserción y corregir el agarre conectado antes de pared/cavidad y superficie anatómica continua. Las fases vasculares, cierre y bolsa siguen pendientes.

## Avance comprobado el 14 de diciembre: v4 y unión conectada

**Matriz v4 cerrada: 12/12 regresiones seleccionadas, 6/6 geometrías nuevas y 12/12 controles.** `results/operative-v4/status.json` verifica los 30 informes completos, las catorce fuentes, alcance y enlaces autorizados, consignas/esfuerzo/topología tras STOP y revisión. Ambos cortes parciales anteriores completan ahora con nuevo consentimiento registrado. Las seis nuevas usan semilla 631904; no se ajustó el controlador a ellas. Los ocho restantes casos nuevos v3 no se han revalidado en v4. Detalle: [RECUPERACION_V4.md](RECUPERACION_V4.md).

El prototipo conectado se amplió a exposición sola: nominal y +12° completaron; −18° perdió agarre (2/3 desarrollo, versión previa). Tras corregir una inyección de parada ignorada, la fuente actual completa nominal y dos controles, sin agarre y parada programada, con consignas de ambos brazos y topología mantenidas. `results/connected-development/status.json` separa las versiones, conserva fallos y verifica fuentes. No hay GUI nueva verificada, percepción desde imagen ni fase anatómica completa. El lanzador continúa usando la referencia v3.

**Pendientes prioritarios:** agarre/exposición conectada en −18°, reacción y calibración mecánica, más geometrías independientes y GUI; después puertos/cámara restringida, superficie anatómica continua y adherencias, vascularización, cierre/luz/fuga y bolsa. No se ha contactado a especialistas ni implementado esos módulos como si estuvieran validados.

Los párrafos siguientes conservan el registro previo y la referencia histórica v3; no sustituyen este resumen vigente.

La primera ejecución de la matriz se interrumpió sin informes completos. Se ha retomado con tres escritores separados por `--shard 0/1/2` y el mismo manifiesto congelado; no contabilizar inicializaciones como resultados. La GUI de recuperación no llegó a comprobarse: no hay informe de teclado nuevo. El lanzador continúa en v3.

Nuevo experimento: `src/connected_anatomy.py`, descrito en [DESARROLLO_ANATOMICO.md](DESARROLLO_ANATOMICO.md). Una cinta elástica transmite carga al tubo mediante 26 muelles, sin unión al robot. Primer positivo fallido por `no_feasible_exposure_action`; negativo sin agarre detenido por `grasp_not_established`, cero división. Evidencias en `results/connected-development/`. No se promociona este módulo: faltan exposición viable, superficie continua, calibración y pruebas de parada. Puertos funcionales, vasos, cierre, bolsa y percepción siguen pendientes.

Se está probando `src/supervised_bridge.py`, sin sustituir todavía el lanzador v3. La recuperación se solicita antes de seguir un corte parcial: pausa de revisión, nueva autorización U, comprobaciones medidas y presupuesto de seguimiento. S continúa siendo terminal; R no libera la revisión. No se restauran enlaces ni posiciones.

Diagnóstico: el objetivo por máxima extensión alternaba entre dos puentes en `unseen-06`; en `unseen-05` el vástago alcanzaba partículas proximales que la malla del planificador no representaba. Se conserva la topología y se ensayan selección persistente de enlace, aproximación desde el lado actual y partículas no permitidas en la copia cinemática. Los resultados de desarrollo no sustituyen la matriz final pendiente.

Las cinco fases aportadas por el usuario están desglosadas en `configs/appendectomy_requirements.json` y `FLUJO_OPERATORIO.md`. Son requisitos pendientes y una exposición parcial, no una operación implementada.

## Referencia comprobada v3

La escena predeterminada usa `src/contact_stable_division.py` y la GUI `src/robust_ui.py`. Dos PSM clásicos dVRK sujetan y exponen un tubo masa-muelles, contactan un parche separado y dividen una sección autorizada del propio tubo. La cámara es virtual y el controlador utiliza el estado exacto del simulador. No hay robot físico, paciente ni validación quirúrgica.

**Corregidos en este banco: exposición/corte de +12° y los cinco fallos de los seis casos observados de la revisión anterior.** Se conserva −18° con acceso, división y 2,5 s adicionales de mantenimiento. Las cuatro geometrías conocidas y los seis casos antes nuevos completan ahora la tarea. Los diez casos verdaderamente nuevos completan 8/10; los dos fallos son cortes parciales, no operaciones completadas.

El cambio incluye contacto de penalización elástico en núcleo y mordazas, renovación de contactos a escala milimétrica, observación más oblicua, seguimiento de puentes materiales restantes y alivio proximal de tensión. Es un cambio de modelo y control; no una calibración contra tejido o hardware. El núcleo sigue siendo rígido y las mordazas lo sostienen por contacto/fricción, sin restricciones al robot ni teletransporte.

## Resultados finales, separados por grupo

| Grupo congelado | Resultado | Interpretación |
|---|---:|---|
| Cuatro divisiones conocidas: nominal, invertida, −18°, +12° | 4/4 | Incluye el caso +12° antes fallido |
| Seis situaciones de la revisión anterior, ahora regresión | 6/6 | Se usaron para ajustar; no son independientes |
| Diez situaciones nuevas, semilla 914027 | 8/10 | Dos detenciones después de un corte parcial |
| Diez controles | 10/10 | Nueve sin corte y uno con parada tras primer paso |
| Seis negativos complementarios de variantes, sin cerrar pinza | 6/6 | No se cuentan como tareas de división |

`results/operative-v3/status.json` verifica treinta informes de casos únicos, sus doce fuentes comunes, condiciones, topología, distancias, fuerzas, penetración y consignas tras parada, además de GUI y grabación. `integrity_verified=true`; **`all_expectations_passed=false`** por los dos positivos nuevos fallidos. Los controles que se detienen correctamente se cuentan aparte de los éxitos de tarea.

Los positivos completados respetan las alarmas del ensayo. Entre ellos, máximo normal 0,467 N, máxima deformación axial 0,591 y máximo solapamiento nativo núcleo–mordazas 0,101 mm, por debajo de la cota de ingeniería de 0,4 mm. Las fuerzas son contactos nativos del motor, no fuerzas de tijeras ni daño tisular calibrados.

## Fallos pendientes exactos

| Caso nuevo | Motivo de parada | Estado conservado |
|---|---|---|
| `unseen-05` | `working_arm_unintended_tissue_contact` | 38/40 enlaces de sección cortados, grafo aún conectado y agarre bilateral |
| `unseen-06` | `section_tracking_budget` | 38/40 enlaces de sección cortados, grafo aún conectado y agarre bilateral |

En ambos permanecen dos enlaces de la sección. Las consignas de ambos brazos y la topología quedan mantenidas tras STOP, mientras la física continúa. No hay recuperación supervisada de un corte parcial implementada ni reconstrucción ficticia del tejido. La primera alarma detecta contacto ya ocurrido: no presentarla como prevención de ese contacto.

Estos diez casos ya se han observado. Si se usan para corregir, pasan a regresión en una nueva revisión y hace falta otro lote independiente. Conservar intactos los informes v3. No se han vuelto a validar todas las geometrías amplias de versiones anteriores (+30°, +18° y otros rangos); no afirmar robustez universal.

## Método y parámetros

- Contacto de penalización declarado: 5.000 N/m y 2 N·s/m en núcleo y mordazas; núcleo rígido. Renovación de contactos 0,5 mm, 80 iteraciones, pasos de 1 ms y sin subpasos añadidos.
- Se mantienen fricción, radio angular de 0,8 mm y alarmas de resultante 0,25 N, suma normal 0,8 N y deformación axial 0,65. Las alarmas son reactivas y no garantizan cotas estrictas.
- Banco de 96 vistas virtuales, separación entre exposición sin oclusión intencional de la segunda herramienta, visibilidad directa y contexto. No hay ECM ni interpretación de imagen.
- Dos contactos sobre parche: ≥ 1 mN durante ≥ 70 pasos cada uno. El parche sigue separado mecánicamente del tubo: no es mesoapéndice.
- Solo se cortan los 40 enlaces de la sección autorizada, dentro de 3,5 mm; la punta debe estar a ≤ 1,5 mm del objetivo material local vigente. Se verifica grafo desconectado y aumento de separación entre anillos > 2 mm, con agarre mantenido. Tras un paso parcial se apunta a un puente restante, no a un centro abandonado por los extremos.
- El planificador conserva muestras y márgenes; no garantiza ausencia continua de colisiones. Las rutas no disponibles se reobservan manteniendo consignas, con guardas activas.

Detalles y procedencia: [ROBUSTEZ_V3.md](ROBUSTEZ_V3.md). No sumar porcentajes entre versiones, rangos ni modelos de contacto distintos.

## Interfaz, medios y reproducción

La GUI OpenGL registró A/P/R/K/P/S, incluyendo parada desde PAUSED durante aproximación: cero enlaces cortados, grafo conectado y consignas/esfuerzo mantenidos. No fue una división completa en GUI. La grabación de +12° sí completó división y elevación en DIRECT con renderizado CPU; se inspeccionaron imagen y gráficas. El cálculo es más lento que tiempo real; los GIF usan tiempo simulado.

- [Animación de +12°](../results/operative-v3/demo.gif), [sección separada](../results/operative-v3/demo-division.png), [mediciones](../results/operative-v3/measurements.png).
- [Verificación final](../results/operative-v3/status.json), resúmenes y manifiestos separados en `results/operative-v3/`.
- `iniciar.ps1`: GUI con A movimientos, K división, P/R pausa/reanudar, S parada bloqueada, C/O vistas. `-Demo` autoriza la demostración y `-Rapido` ejecuta DIRECT. `-Escena division-v2` conserva la versión anterior.
- `.venv/Scripts/python.exe scripts/verify_operative_v3.py` comprueba evidencias sin repetir física. Un código 0 indica integridad; no equivale a todas las tareas superadas.
- `scripts/validate_operative_v3.py --group regression`, `--group new`, `--group controls` repiten física. Un lote con positivos fallidos devuelve 1. Los manifiestos rechazan mezclar otras fuentes/condiciones en esta carpeta.
- `scripts/summarize_operative_v3.py` solo agrega informes completos y debe usarse después de terminar los escritores. La ejecución por casos en paralelo y una repetición de `unseen-09` están documentadas en `execution-notes.json`; la repetición no se cuenta como otro caso.

Se mantienen dependencias fijadas en `requirements.txt`; usar `.venv/Scripts/python.exe`. Análisis gráfico opcional con `.tools/analysis/Scripts/python.exe scripts/plot_operative_v3.py`. No subir entornos, cachés ni datos personales de la máquina.

## Ruta anatómica solicitada

Las cinco fases están en [FLUJO_OPERATORIO.md](FLUJO_OPERATORIO.md): acceso por puertos, exposición/liberación, control del mesoapéndice, cierre antes de sección de base y extracción en bolsa. Se especifican evidencias físicas y condiciones de paso. **Aún faltan** pared y puertos funcionales, anatomía conectada y calibrada, adherencias, vasos/hemostasia, cierre y estanqueidad del muñón, bolsa y extracción. El corte actual usa la pinza original con envolvente virtual, no tijeras validadas.

Hay dos Classic PSM y cámara virtual; no es una réplica Xi/da Vinci 5. La configuración Xi de cuatro funciones es una referencia, no cuatro brazos activos. El modo actual es un banco de investigación, no un procedimiento de apendicectomía completo.

## Historial preservado

- Código congelado actual en `0b58e14`; resultados completos y documentos subidos en `5772fe3`, con igualdad del hash local/remoto verificada. El cierre posterior solo documenta esa comprobación.
- Revisión integrada anterior `624c1cb`/`4856ff9`: 3/4 divisiones conocidas, 1/6 nuevas y 10/10 controles. Sus fuentes originales e informes permanecen intactos en `results/operative-v2/`.
- Versión `ad22ab7`: mantenimiento, planificación y división separados, 41 informes y fallos preservados. [COORDINACION_Y_DIVISION.md](COORDINACION_Y_DIVISION.md).
- Bimanual inicial `fc09f8a`: 4/5 y 7/7 controles. [BIMANUAL.md](BIMANUAL.md).
- Precisión rígida: se verificaron los tres lotes guardados y su huella sin repetir física: 100/100 nuevos y 20/20 regresiones por debajo de 2 mm; cinco negativos correctos. [Auditoría histórica](../results/operative-v3/historical-precision-audit.json), [PRECISION_V2.md](PRECISION_V2.md). Es otro objetivo y otro modelo.
- Fantoma de un brazo: 11/11 controles de referencia y 9/9 de exposición adaptable. [APENDICE_SINTETICO.md](APENDICE_SINTETICO.md).
- SurRoL Classic PSM fijado a `a903fa6de40b41e1cad12ddd2d4a6758ec78e817`; licencia y huellas conservadas en `assets/dvrk_psm/PROVENANCE.json`.
- Intentos de desarrollo, fallos e instantáneas de fuentes en `results/robust-development/`; su resumen no es validación independiente. No promover los prototipos alternativos al controlador vigente sin nuevas pruebas.

## Próximo paso exacto

1. Reproducir `unseen-05` y `unseen-06` como regresiones: acceso al puente que queda tras 38 cortes, concordancia entre colisiones físicas y geometría del planificador, y seguimiento de la sección. Registrar contactos detallados antes de decidir una corrección. No aumentar envolvente, relajar alarmas ni contar un corte parcial como éxito.
2. Diseñar recuperación supervisada tras corte parcial, preservando topología y sin reanudar automáticamente una parada bloqueada. Congelar otra muestra independiente después de corregir.
3. Implementar espacio abdominal/puertos y anatomía conectada con meso y continuidad vascular sintética observable. Definir materiales y criterios con especialistas y fantomas; evaluar otro motor si este híbrido no aporta contacto adecuado.
4. Añadir cierre verificable de base/luz y prueba de fuga antes de sección; después contención y extracción en bolsa. No sustituir pruebas físicas por indicadores escritos por el propio planificador.
5. Sustituir estado perfecto y cámara virtual por percepción con incertidumbre y un ECM con trayectos válidos antes de atribuir generalización fuera del simulador.

GitHub privado: [Bilzarbe/robot-pybullet-pick-place](https://github.com/Bilzarbe/robot-pybullet-pick-place), rama `main`. Todos los lotes y la ventana han terminado. Para retomar: leer este estado, [PLAN.md](PLAN.md), [DECISIONES.md](DECISIONES.md), [ROBUSTEZ_V3.md](ROBUSTEZ_V3.md) y [FLUJO_OPERATORIO.md](FLUJO_OPERATORIO.md); comprobar git, resúmenes y fuentes.
