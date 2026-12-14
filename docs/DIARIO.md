# Diario del proyecto

## 2026-12-14: cierre de workspace-v3

Matriz completa después de terminar los tres escritores: 24 informes con 25 fuentes/activos, 14/14 regresiones, 6/6 independientes semilla 508219 y 4/4 controles. Integridad y expectativas verdaderas. La versión congelada no se ajustó al lote nuevo. Contacto cámara–vástago sobre el tramo ampliado y cámara–tejido sintético enclavan correctamente; se conservan todos los fallos previos.

El banco axial del PSM derivado completa el positivo con apertura programada de hojas y detecta el descentrado; se comprueban recorrido y 250 pasos de consignas constantes tras parada. No es inserción en RCM: la entrada está 40 mm por debajo. La inercia transversal calculada aumenta ~146× y el negativo tiene pico ~110 N; dinámica y control de interacción requieren calibración y nueva política antes de atribuir seguridad. Fuentes históricas intactas, sin GUI/vídeo nuevos ni procedimiento completo.

## 2026-12-14: extensión de vástago y matriz en curso

Se deriva el URDF sin alterar upstream: colisión cilíndrica de 2,5 mm de radio y 260 mm de largo en el eslabón de rotación, masas/inercia declaradas y límites originales. Se corrige carga relativa por incompatibilidad de la ruta absoluta acentuada; esas tres inicializaciones fallidas no son ensayos completos. La cámara detecta contacto en el tramo antes ausente. Más iteraciones y subir la punta no corrigen los tres fallos; una entrada desde arriba y apertura intermedia sí los completa en desarrollo. Todo permanece por contacto y fricción, sin uniones de tejido al robot.

La primera retirada axial se engancha en hojas; la variante con apertura supervisada pasa el positivo y el negativo descentrado detecta choque. La entrada se sitúa 40 mm bajo RCM para permitir salida sin extender límites: no acredita docking/pivote. Los picos del negativo son grandes y no prueban fuerza segura. Se congela una matriz nueva de 24 casos, con las 14 geometrías observadas como regresión y otras seis independientes; pendiente de cierre al escribir esta entrada.

## 2026-12-14: agarre observado y matriz ampliada de acceso

Se conservan fallos de seguimiento de orientación completa (fuerza) y seguimiento de centro demasiado bajo (alineación). La candidata observa el centro, mantiene orientación y eleva la aproximación; pasa el antiguo `independent-04`. Se congela una matriz de 18 casos con 21 fuentes: 6/6 regresiones, 5/8 nuevas y 4/4 controles. Tres nuevas geometrías agotan alineación y no se retocan. Auditoría posterior a todos los escritores, con integridad verdadera y expectativas falsas por esos tres positivos.

La sonda física revela interferencia hoja/collar; hojas reducidas pasan solo por el centro. Al elevar el alojamiento pasan centro y borde y se bloquean sonda descentrada y excesiva. Cámara–tejido y cámara–herramienta detectan contacto y enclavan consignas. Se conserva el primer ensayo lejano sin contacto: la malla PSM no cubre ese tramo de vástago. El pico del control de tejido ~2,04 N impide cualquier afirmación de contacto seguro. Fuentes históricas intactas, sin cambios durante escritores; pruebas DIRECT sin GUI/vídeo nuevos. Pendientes: alineación nueva, cobertura de colisión, inserción PSM completa y calibración antes de ampliar anatomía.

## 2026-12-14: cavidad, hojas y cámara física simulada

Se conservan los intentos de pasos pequeños y elevación previa, que no corrigen −18°. Se corrige el desplazamiento de aproximación, que no giraba con la orientación del fantoma, y se completa ese caso sin aumentar fricción ni esfuerzo. `workspace_mechanics.py` añade techo/suelo/paredes, hojas articuladas y cámara propia de tres ejes. Cinco controles físicos aislados pasan. Integración congelada: 2/2 regresiones, 3/4 nuevas semilla 740913 y 2/2 controles. Nuevo `independent-04` falla por no establecer agarre; no se ajusta con ese lote. Fuente y fallos quedan guardados.

Se detectó edición de un módulo compartido antes de terminar tres diagnósticos iniciales; sus huellas al retornar no identificaban la versión cargada. Se documentan y excluyen de la validación. Ocho informes finales con huellas antes/después, sin cambios durante ejecución, se auditan tras acabar escritores. El estado verifica integridad, pero no todas las expectativas. Las referencias anteriores y el lanzador permanecen intactos. No hay paciente, pared calibrada, sellado de gas validado, ECM comercial, GUI ni grabación nuevos.

## 2026-12-14: collares físicos y cámara restringida

Se implementan `AccessPort` y `PortExposure`, con dos collares rígidos en centros remotos y holgura del vástago. Puerto desplazado 8 mm produce STOP. Tres ensayos físicos de esfera prueban paso central y bloqueo/contacto sobre ambos bordes. La primera cámara con guarda de exposición inicial se detuvo en tres casos: fallos preservados. La candidata separa acceso de exposición y restringe las vistas a una recta por entrada fija y cono. Nominal y +12° completan, controles sin agarre, descentrado y parada pasan; auditoría de cinco informes con fuentes idénticas, base histórica intacta y consignas/esfuerzo/topología mantenidos. No hay GUI nueva, pared completa, válvulas, gas ni ECM; −18° conectado sigue pendiente. No se modifica v3/v4 ni el lanzador soportado.

## 2026-12-14: cierre de matriz v4 y controles del prototipo conectado

V4 completa 12/12 regresiones seleccionadas, 6/6 nuevas y 12/12 controles. Auditoría posterior a todos los escritores: 30 informes, catorce fuentes, integridad y expectativas verdaderas. Ambos cortes parciales pasan, con revisión y autorización nuevas; negativas y parada mantienen 38/40 y grafo conectado. No se modificaron fuentes durante el lote. La GUI sigue pendiente y no se cambia el lanzador v3.

Exposición conectada: al separar el requisito de acceso al parche histórico pasan nominal y +12°, pero −18° pierde agarre (2/3 desarrollo). Una parada programada fue ignorada por el avance heredado: se conserva como fallo. Una guarda explícita por paso corrige la inyección; la fuente actual pasa nominal, negativo sin agarre y parada, con ambas consignas/esfuerzo/topología constantes. Auditoría e instantáneas separan las versiones. Pendientes: −18°, balance mecánico y calibración, GUI, más geometrías, puertos y las fases vasculares/cierre/bolsa/percepción.

## 2026-12-14: reanudación y primer componente conectado

Se retoma la matriz v4 tras una interrupción sin informes completos, manteniendo fuentes y manifiesto. Tres escritores usan particiones disjuntas. Se añade `ConnectedAnatomy`: nueve nodos dinámicos, nueve anclajes y 26 muelles que transmiten carga al tubo. El primer positivo se detiene por falta de acción de exposición factible; el negativo sin agarre se detiene antes de tracción. Ambos informes completos se conservan; no hay división, vasculatura ni validación anatómica. Se documenta el desarrollo completo por módulos y las evidencias necesarias, incluyendo revisión especializada pendiente. La GUI nueva sigue sin verificar y el lanzador permanece en v3.

## 2026-12-11: diagnóstico de puentes y revisión previa a recuperación

Se preserva v3. Los diagnósticos identifican alternancia entre puentes en `unseen-06` y colisión del vástago con partículas proximales en `unseen-05`. Las primeras aproximaciones desde arriba y al enlace más próximo fallan; se conservan informes e instantáneas exactas. La candidata mantiene un enlace material por pasada, prioriza el puente distal, incorpora las partículas no permitidas en la copia cinemática y se detiene dentro del alcance original de 1,5 mm, con reserva de 0,05 mm.

Ambos casos completan en desarrollo. Un ensayo sin nueva autorización mantiene 38/40 y grafo conectado; el control sin agarre mantiene cero cortes. Se añade revisión PAUSED antes de seguir, U para nuevo consentimiento sujeto a medidas, R bloqueada en revisión y S terminal. No se reanuda un STOP previo ni se restaura tejido. La matriz final aún está pendiente. Las cinco fases se desglosan en una especificación estructurada, sin afirmar nuevas capacidades anatómicas.

## 9 de diciembre de 2026

- Se concretó el primer alcance: pinza virtual que recoge y coloca un objeto rígido.
- Se revisó el ordenador y se eligió PyBullet por sus menores necesidades de hardware.
- Se instaló Python 3.11 dentro de la carpeta de proyecto y se creó `.venv`.
- Se compiló e instaló PyBullet 3.2.7, necesario por no ofrecer su distribución actual un paquete de Windows listo para instalar. Preparación aproximada: 12 minutos.
- Se programaron la pinza URDF, la secuencia de control, el registro de métricas y el control negativo.
- Se comprobó el acceso a la cuenta `Bilzarbe` de GitHub, sin guardar ni mostrar credenciales.
- Se corrigió la carga de URDF bajo rutas con «ñ» usando una ruta relativa ASCII.
- La pinza cartesiana completó 20/20 ensayos y tres controles negativos fallaron correctamente. Se verificó el motor OpenGL Intel y se guardó una animación por CPU.
- Se creó el repositorio privado `https://github.com/Bilzarbe/robot-pybullet-pick-place`.
- El usuario pidió centrarlo en da Vinci. Se localizaron los modelos abiertos de Johns Hopkins y SurRoL, y se descargaron 20 archivos de este último (1,11 MB), con licencia y versión fija.
- Se incorporó el PSM del dVRK, su cinemática inversa y el mecanismo de centro remoto de movimiento. Se conservaron los originales y se guardaron huellas de los archivos.
- Se adaptó la tarea a un cubo de 4 mm y 1 g. Se compensó el desplazamiento del agarre y se ajustó la liberación utilizando la parte inferior real del cubo, que puede estar girado.
- Lote dVRK final: 20/20 dentro de la base y estables; 9/20 con precisión inferior a 2 mm; error medio 1,56 mm y máximo 2,95 mm. Los tres controles negativos fallaron correctamente.
- Se verificó la ejecución de la escena dVRK en GUI con Intel UHD 620: ciclo de 9,8 segundos simulados en 15,15 segundos reales tras preparar la escena.
- Se actualizaron estado, plan, decisiones, resultados y guía para retomar el trabajo.
- Se subió la versión `42a3d3b` a `main` y se verificó el mismo hash en GitHub. Se volvió a comprobar que el repositorio era privado.
- Se añadieron reglas para preservar los bytes originales de los modelos externos al clonar en Windows, manteniendo válidas sus huellas de procedencia.

### Mejora de precisión v2 y orientación a apendicectomía

- El usuario pidió precisión consistente inferior a 2 mm y recordó que el objetivo es una apendicectomía.
- Se diagnosticó giro del cubo durante el transporte y al depositarlo. Se añadieron parámetros constantes de resistencia al giro en las superficies de contacto, sin fijar el objeto al robot ni cambiar la trayectoria o las tolerancias.
- Se añadieron condiciones aleatorias reproducibles, registro de inclinación y desplazamiento al soltar, huella del código y comprobación estricta mediante `--require-precision`.
- Se fijó la suite antes de evaluar: 20 regresiones, 100 casos nuevos variados y cinco controles negativos. Resultado: 120/120 positivos dentro de 2 mm y 0/5 recogidas en los negativos. Máximo de los cien casos nuevos: 0,26618 mm aproximadamente.
- Se verificó la GUI mejorada con Intel UHD 620 y se guardó una animación en `results/precision-v2/demo.gif`. El usuario preguntó por los vídeos y se le facilitaron los enlaces locales a los GIF.
- Se creó `RUTA_APENDICECTOMIA.md`, con exposición supervisada de un apéndice sintético como próximo hito y recursos de tejido deformable y percepción identificados. No se ha implementado anatomía ni descargado ningún conjunto de vídeos clínicos.
- Se subió la mejora v2 a `main`, commit `ddd9485`, y se verificó igualdad del hash local y remoto. Se actualizaron el estado y la guía de acceso a las animaciones.

### Fantoma deformable y exposición adaptable

- El usuario autorizó iniciar exposición con un apéndice sintético, medidas de fuerza, deformación y visibilidad y parada supervisada. Después pidió realismo de plataforma y adaptación a situaciones diferentes.
- Se programó una superficie de 88 nodos y 444 muelles, ciego esquemático, región objetivo y volumen protegido. El agarre directo de partículas falló; se incorporó un núcleo distal macizo unido por muelles. No hay uniones del fantoma al robot.
- Se verificaron once casos de referencia, incluyendo límites de fuerza, compresión, extensión, zona protegida, pérdida de agarre inicial y autorización. Se subió esa referencia en `10c9bcd`.
- Se implementó control por realimentación geométrica, sin un destino fijo de retracción. La primera suite falló en dos geometrías giradas. Se preservaron esos informes y se corrigieron orientación del agarre y estabilización de la exposición.
- Se validaron nueve casos: cuatro geometrías de regresión, dos nuevas y tres controles de parada o abstención. Todos pasaron. Las seis exposiciones mantuvieron 96–100 % de visibilidad geométrica y utilizaron de tres a nueve acciones; el obstáculo invertido produjo una primera acción lateral de signo opuesto.
- Escape interrumpió el uso de ventanas y el usuario autorizó reanudarlo. Se detectó que los atajos internos de Bullet interceptaban S y se creó la interfaz soportada que los desactiva. La prueba GUI posterior registró `operator_stop`, consignas constantes y 0,187 mm de desplazamiento residual aproximadamente.
- Se generaron un GIF con cámara de medida, imagen final y gráfica de fuerza, extensión y visibilidad. Se comprobó también que la regresión rígida conserva un caso positivo y el negativo sin agarre.
- Se documentaron las cuatro funciones de referencia Xi, el único PSM activo, los instrumentos por desarrollar y las limitaciones de generalización. La física sigue sin calibración clínica ni percepción desde imagen.
- Se subió el controlador adaptable, la interfaz, los informes y los medios en `a37dd5e`. Se verificó el mismo hash local y remoto en `main`; este cierre solo actualiza documentación.

### Coordinación de dos PSM y cámara virtual

- El usuario pidió un segundo brazo, diversas situaciones y mayor similitud con una operación. Se añadió otro PSM completo con entrada opuesta y centro remoto separado; el primero conserva el agarre y el segundo hace contacto romo y retirada sobre un parche elástico separado.
- Se detectaron y conservaron fallos de desarrollo: interferencia del parche con el agarre, soporte no aplicado en algunos intervalos de asentamiento y oclusión del contexto con vista fija. Se corrigieron sin unir el fantoma al robot ni sobrescribir poses durante la tarea.
- Se incorporaron fuerza y desplazamiento del parche, guardas entre brazos, contactos no permitidos, deriva de centros remotos y pérdida de agarre/exposición. La cámara virtual selecciona otro encuadre si falta contexto; no se implementó brazo ECM.
- Pasaron tres geometrías de regresión y siete controles de supervisión. Se iniciaron dos geometrías nuevas tras fijar el controlador. Los informes distinguen tarea completada de parada o espera correctas.
- En GUI nativa Intel UHD 620 se pulsaron P, R y S; se registraron pausa, reanudación y parada durante el trabajo del segundo brazo. Las consignas de ambos se mantuvieron constantes tras parar; la segunda punta tuvo unos 0,018 mm de deriva residual. Se cerró la ventana al terminar el informe.
- La primera grabación estéreo detectó un formato plano de píxeles que la conversión a imagen no aceptaba; los ensayos físicos sin grabación no usan esa conversión. Se conserva el código exacto de las pruebas en `results/bimanual/provenance/validated-source.py.txt` para verificar por separado cualquier corrección exclusivamente de renderizado.
- Terminó la pareja nueva: +18 grados pasó; −18 grados perdió el agarre antes del primer contacto y paró ambos brazos. Balance: 4/5 tareas y 7/7 controles. Se preserva el fallo independiente sin ajustar el controlador a su resultado; el resumen mantiene `all_passed: false`.
- Se corrigió exclusivamente la conversión del búfer en `stereo_image`. La demostración completa con grabación pasó con la fuente actual y generó GIF, imagen final y parejas estéreo. Se revisaron las imágenes y la gráfica de cinco paneles. `summarize_bimanual.py` comprobó informes, huellas, la diferencia exacta de renderizado y la prueba GUI; el código de control y la física son idénticos a los de las doce pruebas.

### 10 de diciembre: agarre mantenido, rutas y división

- Se guardó la referencia bimanual inicial en GitHub (`fc09f8a`) antes de modificar la física. Los informes antiguos no se sobrescribieron.
- Se investigó −18 grados: aumentar solo esfuerzo falló; el contacto con resistencia al giro de 0,8 mm y esfuerzo acotado completó la tarea con 2,5 s adicionales. Otras longitudes y configuraciones también fallaron y se conservaron. La nueva aproximación tiene otras regresiones.
- Se completaron cinco regresiones y ocho geometrías nuevas amplias: 3/5 y 3/8 tareas; 7/7 controles. Los fallos incluyeron agarre, proximidad, exposición y deformación.
- Se añadieron copia cinemática de planificación, comprobación del volumen de la herramienta y preparación de corredor. Dos casos antes detenidos por proximidad pasaron tras esa corrección. La validación posterior dio 2/3 regresiones, 3/6 nuevas y 3/3 controles, manteniendo abstenciones.
- Se programó división topológica local: se cortan únicamente enlaces alcanzados y caras afectadas, se verifica el grafo y se eleva el segmento sujeto. Nominal y +12 grados pasaron; obstáculo invertido y −18 se detuvieron. Los cinco controles negativos de división conservaron conectividad y cero enlaces cortados.
- Se generaron y revisaron GIF desde cámara, imagen del segmento separado y gráfica de fuerza, desplazamiento relativo, extensión, enlaces activos y separación. El nominal eliminó 40 de 444 muelles en dos pasos y aumentó la separación entre anillos de unos 3,04 a 9,70 mm.
- En GUI se detectaron vista vertical singular, teclas no recibidas y salida prematura en pausa. Se añadió la interfaz soportada con registro de teclas y espera de reanudación. La prueba final confirmó P/R/K/S y parada sin corte ni cambios de consignas. Todas las ventanas de prueba se cerraron.
- `verify_research_state.py` comprobó 41 informes, huellas y criterios de conectividad y parada; la integridad es correcta y `all_tasks_passed` permanece falso. Se actualizaron estado, plan, decisiones, guía y arranque predeterminado.
- Se subió la ampliación con informes y medios a `main`, commit `ad22ab7`, y se verificó el mismo hash local y remoto. El cierre posterior solo cambia documentación; el árbol estaba limpio tras la subida.

## 2026-12-10: acceso orientado y corte con seguimiento local

Se integran `AdaptiveAccess` y `TrackingDivision`, conservando los controladores anteriores. Muñeca y rutas laterales corrigen acceso −18° sin reducir márgenes. La división observa caras de la sección y, tras un paso parcial, usa un puente material aún unido; la cota de 1,5 mm se refiere a ese objetivo local, no al antiguo centro entre extremos. Se mantienen los 40 enlaces autorizados y radio de 3,5 mm. La observabilidad de caras no es comparable al antiguo objetivo del suelo. La fuerza nativa no modela fractura ni tijeras. La cámara virtual sigue la zona sin afirmar movimiento ECM.

Se corrigió el tiempo de pequeños segmentos y se impidió abrir mordazas después de STOP tras un primer corte. Se congelaron fuentes antes de la matriz: acceso −18° pasa, 3/4 divisiones conocidas pasan y solo 1/6 nuevas pasa. +12° falla por exposición (cero cortes); nuevos: compresión, deformación, sin acción de exposición, éxito, agarre perdido, sin acción de exposición. No se retocó el controlador con ese lote. Los fallos y pruebas de desarrollo se conservan. Se corrigió únicamente el resumen de métricas ausentes para registrar fallos previos al corte. La GUI registró A/P/R/K/S y parada sin cortes; una demostración DIRECT de −18° sí completó división y elevación.

Cierre de matriz: 21 informes completos, controles 10/10, GUI y grabación verificadas; `integrity_verified=true` y `all_expectations_passed=false`. No quedan ensayos ni ventanas del proyecto activos.

Subida comprobada: `4856ff9307cdc0c418731469c632462e22567ab0` coincide en local y `origin/main`. Revisión de sintaxis Python, analizador PowerShell, enlaces relativos y diff sin errores. El cierre posterior solo documenta esta verificación; no se repite física por cambios de documentación.

## 2026-12-10: robustez de contacto y observación, matriz en curso

Se preservan intentos de agarre, esfuerzo, centrado, geometría y contacto en `results/robust-development/`, con instantáneas verificables de las fuentes. Los diagnósticos cortos y las colas interrumpidas no se cuentan como tareas completas. El registro incluye el pico nativo de 1,212 N de `fresh-01` y los prototipos que no mejoraron la tarea completa.

La candidata congelada `contact_stable_division.py` introduce penalización elástica 5.000 N/m y 2 N·s/m, renovación de contactos 0,5 mm, alarma de penetración de núcleo 0,4 mm, y mantiene fuerzas, deformación, paso de 1 ms y radio angular previos. Se amplían vistas, reobservación de rutas y alivio proximal sin relajar márgenes. Antes de guardar esta versión, las cuatro geometrías conocidas ya pasan en la matriz final y el control sin cerrar la pinza es correcto; también pasaron los seis controles negativos complementarios de las variantes. No se repite la física del cubo, que no cambió.

Se probó GUI OpenGL con A/P/R/K/P/S, incluyendo parada desde PAUSED durante aproximación: cero enlaces cortados, grafo conectado y consignas/esfuerzo mantenidos. La ventana terminó normalmente. El primer arranque no expuso una ventana accesible y se interrumpió; no tiene informe físico completo ni cuenta como éxito. Se verificó el siguiente arranque nativo y se distingue de DIRECT. La demostración DIRECT de +12° completó 40 enlaces y elevación; se inspeccionaron imagen y gráficas.

El usuario fijó cinco fases del objetivo anatómico. `FLUJO_OPERATORIO.md` registra requisitos y evidencias faltantes: acceso/puertos, exposición/liberación, meso vascular, cierre antes de sección y extracción en bolsa. Se revisó el texto de la AEC y se separó la referencia laparoscópica de la arquitectura robótica. No hay ninguna de esas fases completas validada como procedimiento clínico.

Están ejecutándose diez regresiones, diez situaciones nuevas y diez controles con las mismas fuentes. No ajustar al lote nuevo ni ocultar sus detenciones. La revisión de contacto cambia el modelo y no equivale a calibración frente a hardware.

## 2026-12-10: cierre de robustez v3

Matriz cerrada con doce fuentes congeladas: 10/10 regresiones (4 conocidas y 6 observadas), 8/10 nuevas independientes y 10/10 controles. `unseen-05` y `unseen-06` paran tras 38/40 enlaces cortados, con grafo conectado y agarre bilateral: contacto no previsto y límite de seguimiento. No se retocó el controlador con el lote nuevo. Auditoría de treinta casos, GUI y grabación con integridad verdadera y todas las expectativas falsas por esos dos fallos.

Se ejecutaron casos finales en paralelo con el mismo manifiesto y fuentes. Al coordinar escritores, `unseen-09` llegó a repetirse; ambas ejecuciones completaron con las mismas métricas mecánicas comparadas. Se conserva primer resumen y segundo informe completo, y solo cuenta una vez. Se interrumpieron inicializaciones redundantes de `fresh-06` y `unseen-10`; sus informes válidos son los completados por los trabajadores por caso. `execution-notes.json` documenta la agregación sin inventar ensayos completos.

Se verificaron los tres lotes históricos de precisión en una copia de caché usando `--summarize-only`, sin repetir física ni modificar los informes originales. Huella del controlador intacta, 100/100 y 20/20 por debajo de 2 mm, cinco negativos correctos. Auditoría nueva en `results/operative-v3/historical-precision-audit.json`.

Código congelado y primer conjunto de evidencias subidos en `0b58e1410c20950bd035268bda7cd53bc3ccca4e`, con hash remoto y doce blobs de fuente verificados. El cierre completo de informes y documentación se guarda después. Todos los lotes y la ventana han terminado. Próximo paso: acceso/seguimiento y recuperación tras corte parcial; después puertos, anatomía conectada, meso vascular, cierre verificable y bolsa según las cinco fases solicitadas.

Subida completa verificada: `5772fe3ff504e448a1cd37f2b66305a3b1c0516b` coincide en local y `origin/main`. Revisión de sintaxis Python, analizador PowerShell, enlaces relativos, diferencias sin errores y bytes de instantáneas históricas correcta. Las doce fuentes físicas coinciden con la versión congelada; no se repite física por este cierre documental. El repositorio permanece privado y no se subieron entornos ni cachés.
