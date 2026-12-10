# Decisiones del proyecto

## 2026-12-09: PyBullet en lugar de Isaac Sim

El ordenador tiene 8 GB de RAM y una Intel UHD 620 integrada. PyBullet permite empezar con física en CPU y visualización sencilla sin comprar hardware. La viabilidad de la GUI se verificará ejecutándola, no solo leyendo requisitos.

## 2026-12-09: pinza cartesiana propia para el primer ensayo

Tres ejes lineales y dos dedos opuestos permiten probar contacto, agarre, transporte y liberación sin añadir todavía cinemática de un instrumento quirúrgico. El modelo está descrito en URDF. No es un da Vinci virtual.

## 2026-12-09: control programado y posiciones conocidas

Se usa una secuencia de movimientos suaves con control de posición. Las coordenadas vienen del estado del simulador. Se pospone la visión y el aprendizaje hasta contar con una referencia sencilla y medible.

## 2026-12-09: agarre físico y evaluación independiente

No se une el objeto a la pinza con una restricción artificial. El éxito requiere elevación con contacto bilateral, apoyo estable en el destino, liberación y tolerancia de posición. Un ensayo sin cerrar la pinza debe fallar para detectar verificaciones engañosas.

## 2026-12-09: repositorio privado y documentación local

Se conserva el código, los informes y la documentación en GitHub privado. Entornos y cachés quedan fuera. `ESTADO.md` es la referencia para retomar el trabajo; `PLAN.md` contiene pendientes; `DIARIO.md` registra cambios; `AGENTS.md` establece el procedimiento de continuidad.

## 2026-12-09: modelo principal dVRK PSM tras la indicación del usuario

El usuario pidió que el trabajo fuera específico del da Vinci. Se incorporó el modelo PSM de SurRoL, que ya incluye URDF y mallas compatibles con PyBullet, en lugar de dibujar un brazo desde cero. Se fija un commit y se conservan licencia y procedencia. Es un modelo del dVRK clásico, no un Xi ni da Vinci 5. Los modelos Classic/Si de Johns Hopkins quedan registrados como otra fuente para futuras ampliaciones.

## 2026-12-09: control a escala real y estado conocido

La tarea principal usa un cubo de 4 mm y 1 g, adecuado al tamaño del instrumento. Se usa cinemática inversa de PyBullet para la punta y control de motores; se sincronizan las articulaciones paralelas. El controlador mide el desplazamiento del objeto respecto a la punta y su parte inferior desde el simulador para planificar la colocación. Esto no es visión artificial. La fuerza máxima de las mordazas se ha fijado para el ensayo, sin pretender reproducir fuerzas del equipo real.

## 2026-12-09: distinguir colocación y precisión

La primera evaluación dVRK exigía 2 mm de error como condición única. Todas las colocaciones de aquel lote quedaron sobre la base, pero 7 no cumplieron ese límite. Se separó el éxito de la tarea básica (objeto entero dentro de la base, estable y liberado, con error inferior a 6 mm) de la meta adicional de precisión de 2 mm. En esa primera versión, la precisión quedó pendiente; se informa explícitamente en todos los JSON. No se usa el 20/20 de la tarea para afirmar 20/20 de precisión. La mejora v2 posterior superó su suite estricta.

## 2026-12-09: corregir el contacto y validar condiciones nuevas

Se diagnosticó un giro importante del cubo durante el transporte. Se añadió resistencia al giro en el contacto mediante parámetros de PyBullet constantes durante cada ensayo, sin fijar el objeto al instrumento. La trayectoria y las tolerancias se conservaron. Se incorporaron telemetría de inclinación, huella del código, variaciones reproducibles y `--require-precision`.

La validación se fijó en veinte regresiones, cien casos independientes con condiciones variadas y cinco controles negativos. Esta corrección de la aproximación de contacto no equivale a una calibración contra hardware; la precisión observada solo se atribuye al modelo y condiciones probadas.

## 2026-12-09: siguiente capacidad centrada en apendicectomía

El usuario recordó que el objetivo es una operación de apendicitis. Tras cerrar el umbral del cubo, se conservó como regresión y se priorizó la exposición supervisada de un apéndice sintético deformable. La ruta está en `RUTA_APENDICECTOMIA.md`; entonces era una propuesta. Ahora hay un fantoma esquemático y supervisor, con los límites descritos en `APENDICE_SINTETICO.md`.

## 2026-12-09: fantoma híbrido y fuerzas observables

Se eligió una superficie de masas y muelles sobre partículas con contacto rígido para poder leer fuerzas normales y de rozamiento del motor. El primer agarre directo de partículas perdió el tejido. Se incorporó un núcleo distal macizo conectado por muelles: las mordazas lo sujetan por fricción, sin unirlo al robot. Se declara como aproximación pendiente de sustituir por contacto blando validado. La referencia se guardó con once comprobaciones superadas en `10c9bcd`.

## 2026-12-09: realimentación y separación de casos

El usuario pidió que la tarea respondiera a situaciones diversas. Se sustituyó el destino fijo de tracción por acciones cortas elegidas según la geometría observada, la visibilidad y las restricciones. Los primeros casos girados fallaron: uno perdió el agarre y otro solo ofrecía visibilidad transitoria. Se alineó la pinza con el núcleo y se añadió estabilización antes del mantenimiento. No se rebajaron los criterios ni se unió el fantoma al instrumento.

Las cuatro geometrías utilizadas para esa corrección se consideran regresión. Después se fijaron otras dos, que pasaron sin ajustar el controlador a sus resultados. Se agregaron tres controles negativos o de parada. Se conservan los fallos iniciales y se evita atribuir generalización universal a los nueve casos.

## 2026-12-09: interfaz de operador y plataforma de referencia

Los atajos internos de Bullet interceptaban la tecla S. La interfaz soportada los desactiva y se comprobó la parada mediante entrada de teclado en la ventana nativa. El cierre de ventana se distingue de la parada bloqueada. El arranque predeterminado abre esta interfaz y espera autorización con A.

Se documentó Xi como referencia de cuatro funciones, pero el modelo mecánico activo sigue siendo un PSM clásico. No se dibujan brazos inactivos para dar una falsa impresión de coordinación; cámara ECM, otros instrumentos, puertos y anatomía validada quedan como trabajo explícito.

## 2026-12-09: dos instrumentos y contacto romo medido

Se cargó un segundo PSM completo, con base opuesta y centro remoto separado 35 mm lateralmente. El primero mantiene el agarre por fricción mientras el segundo contacta dos puntos de una superficie con soporte elástico y se retira. No se fijan objetos a herramientas. Se utiliza la pinza existente cerrada como sustituto romo, sin presentarla como disector bipolar ni simular corte o energía mediante un efecto visual.

El parche de ensayo se mantiene mecánicamente separado del tubo, con exclusiones de contacto constantes respecto a sus partículas, núcleo y primer instrumento. Es una limitación explícita: permite validar coordinación, aproximación, contacto y supervisión, sin afirmar carga compartida entre estructuras anatómicas. Sustituirlo por anatomía deformable conectada requiere otra validación.

## 2026-12-09: actualizaciones físicas y vigilancia de oclusión

El primer parche interfería con el agarre y una segunda versión perdía su soporte durante intervalos de asentamiento que llamaban directamente al paso del controlador padre. Se trasladó la actualización del segundo motor y las fuerzas de soporte al gancho de muelles invocado en todos los pasos físicos. Se conservan los informes de desarrollo; no se alteraron las tolerancias para contarlos como éxitos.

La visibilidad del objetivo puede llegar a cero cuando el instrumento lo toca. Se registran por separado exposición sin la oclusión del segundo instrumento, visibilidad directa con ambas herramientas y contexto alrededor del contacto. La primera vigilancia de contexto detuvo el nominal; se añadió selección explícita de vistas virtuales, manteniendo el umbral de continuidad del 40 %. Esto no modela un ECM ni valida el trayecto de un endoscopio.

Las guardas de proximidad/contacto no son un planificador global que garantice ausencia de colisiones. La inyección deliberada de trayectoria hacia el otro brazo prueba una parada reactiva; una detección tras contacto no debe describirse como prevención de ese contacto.

## 2026-12-10: corrección local del agarre y límites de diversidad

El aumento de esfuerzo por sí solo no corrigió −18 grados. Se añadió una longitud fija de resistencia al giro de 0,8 mm como aproximación de contacto finito y esfuerzo acotado, manteniendo las alarmas. −18 completó el trabajo con 2,5 s adicionales, pero aparecieron otras regresiones. No se afirma una mejora universal ni calibración de contacto. Se preservaron ensayos de otras longitudes y esfuerzo fijo que fallaron.

La ampliación de ocho geometrías amplias solo completó 3/8. Se usaron dos fallos de proximidad para desarrollar preparación del corredor y planificación; ambos pasaron después. Esos casos se reclasifican como desarrollo/regresión. El planificador final completó 2/3 regresiones y 3/6 nuevas de un rango más acotado, con 3/3 controles. No se suman porcentajes ni se cambia el significado de una parada de un positivo.

## 2026-12-10: corte como cambio físico de topología

Se implementó división de enlaces y superficie del propio tubo mediante una envolvente local de 3,5 mm sobre la pinza original. La primera comprobación que exigía cubrir todos los enlaces a la vez detuvo el nominal; se sustituyó por pasos locales que solo cortan los enlaces alcanzados, sin aumentar la envolvente. Hay alcance máximo de punta, autorización, estado de ejecución y agarre bilateral. Se comprueba ausencia de camino de muelles hasta la base y separación física bajo movimiento del primer brazo.

La demostración cortó 38 enlaces y después otros dos; así desapareció la conexión residual de flexión. Se conserva la masa, sin fijar tejido a herramientas ni sobrescribir poses. La suite completó 2/4 geometrías y 5/5 controles de no corte. La pinza original con envolvente virtual no equivale a tijeras, fuerzas de corte, hemostasia ni apendicectomía; tampoco se añadieron brazos inactivos por apariencia. La división predeterminada usa el controlador de mantenimiento y guardas nativas; el planificador conservador es un ensayo separado.

## 2026-12-10: interfaz nativa de cámara y supervisión

La vista nativa tenía singularidad al apuntar exactamente en vertical y se detectaron pulsaciones no recibidas en el backend. La interfaz soportada `interactive_division.py` evita esa inclinación exacta, desactiva atajos tras preparar la escena y registra teclas, aceptando pulsación o liberación para acciones idempotentes. Se corrigió además la salida prematura de una llamada finita de avance al quedar en PAUSED: la GUI espera reanudación o parada manteniendo física y alarmas.

La prueba final registró P→PAUSED, R→RUNNING, K→autorización y S→STOPPED durante la aproximación de división. Ambas consignas permanecieron constantes y no se cortó ningún muelle. Los intentos fallidos de interfaz quedan guardados, separados de los ensayos físicos DIRECT. El vídeo usa una cámara renderizada de 35 grados; la vista nativa es una previsualización, no óptica endoscópica calibrada.
