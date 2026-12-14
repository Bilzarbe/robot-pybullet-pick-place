# Plan de trabajo

## Vástago derivado y aproximación vertical, validación cerrada

- [x] Añadir colisión al vástago sin modificar los activos upstream ni límites articulares; preservar atribución/licencia.
- [x] Detectar contacto cámara–vástago en el tramo antes no cubierto.
- [x] Completar tres fallos de alineación en desarrollo con entrada desde arriba y apertura intermedia.
- [x] Probar recorrido axial del PSM derivado y apertura supervisada de hojas antes de retirada; banco desplazado del RCM, sin validación de pivote/docking.
- [x] Terminar catorce regresiones (14/14), seis independientes (6/6) y cuatro controles (4/4), con auditoría de fuentes y modelo.
- [ ] Calibrar dinámica/contacto y comprobar una respuesta de fuerza: el negativo axial actual tiene picos no seguros y las alarmas son reactivas.
- [ ] Modelar acoplamiento al RCM correcto y comprobar entrada/retirada con orientación variable; el banco axial desplazado no lo valida.
- [ ] Mantener pendientes GUI, anatomía continua/calibrada, vasos, cierre, fuga, bolsa y percepción.

Detalle de esta revisión: [VASTAGO_Y_ACCESO_V3.md](VASTAGO_Y_ACCESO_V3.md).

## Agarre y acceso v2, 14 de diciembre

- [x] Corregir el agarre de `independent-04` con observación previa y ajuste de altura/posición.
- [x] Evaluar seis regresiones (6/6), ocho nuevas con variaciones geométricas/materiales (5/8) y cuatro controles (4/4).
- [x] Comprobar paso y retirada de sonda por hojas/collar: dos positivos y dos bloqueos correctos.
- [x] Incorporar guarda cámara–fantoma, suavizar consignas y comprobar contactos con tejido sintético/herramienta; no equivalen a fuerza segura.
- [ ] Investigar `new-03/05/06`, ahora observados; fijar otro conjunto independiente después de ajustar.
- [ ] Ampliar colisión del vástago PSM y comprobar inserción completa. La sonda no sustituye esa validación.
- [ ] Calibrar respuesta de contacto y política de parada física; continuar luego con superficie anatómica continua y revisión especializada.

Detalle: [AGARRE_OBSERVADO_Y_ACCESO_V2.md](AGARRE_OBSERVADO_Y_ACCESO_V2.md).

## Cavidad y cámara motorizada, 14 de diciembre

- [x] Corregir el acercamiento girado y completar −18° conectado, conservando los fallos anteriores.
- [x] Incorporar cavidad rígida cerrada salvo tres aberturas; no es pared anatómica por capas.
- [x] Modelar hojas articuladas con contacto y retorno al cierre; presión/estanqueidad pendientes.
- [x] Incorporar cámara motorizada de tres ejes y vástago con colisiones, usando su pose física; modelo propio, ECM dVRK exacto pendiente.
- [x] Ejecutar dos regresiones (2/2), cuatro nuevas (3/4), dos controles (2/2) y cinco pruebas de componentes (5/5), con auditoría y fallos conservados.
- [ ] Corregir establecimiento de agarre en `independent-04`, ahora observado; fijar otro lote independiente después.
- [ ] Validar inserción/retirada, presión/fuga y calibración; GUI pendiente antes de promover el módulo.

Detalle: [CAVIDAD_VALVULAS_CAMARA.md](CAVIDAD_VALVULAS_CAMARA.md). No sumar tasas entre revisiones ni considerar una cavidad de caja como anatomía validada.

## Acceso experimental, 14 de diciembre

- [x] Añadir collares con geometría de colisión, holgura de vástago y guardas de contacto.
- [x] Restringir la cámara virtual a una entrada; separar acceso de exposición inicial.
- [x] Ejecutar dos positivos y tres controles integrados, más tres comprobaciones físicas de abertura/bordes; conservar fallos previos.
- [ ] Ampliar geometrías independientes, inserción/retirada y pruebas de choque del instrumento; GUI y calibración pendientes.
- [ ] Integrar pared/cavidad y cámara ECM física. Los collares aislados no completan la fase de entrada.

Detalles y límites: [PUERTOS_Y_CAMARA.md](PUERTOS_Y_CAMARA.md).

## Ampliación autorizada el 14 de diciembre

- [x] Iniciar un componente elástico conectado al tubo y ejecutar positivo y negativo sin agarre; positivo fallido, no promocionado.
- [ ] Adaptar el predictor/control a las cargas de la unión y verificar exposición sostenida en varias geometrías.
- [ ] Comprobar fuerza de reacción y balance mecánico de la cinta, antes de añadir superficie continua y adherencias.
- [ ] Implementar puertos funcionales y restricciones de cámara; después avanzar por los módulos vasculares, cierre y bolsa con evidencias independientes.
- [ ] Añadir percepción con incertidumbre y preparar revisión con especialista. No se ha contactado a terceros.

Entregables y criterios de aceptación: [DESARROLLO_ANATOMICO.md](DESARROLLO_ANATOMICO.md). La petición de completar el proyecto no convierte estos pendientes en capacidades existentes.

## Revisión en curso, 11 de diciembre: puentes y recuperación

- [x] Cerrar los cortes parciales v3 `unseen-05/06` sin ampliar el alcance autorizado.
- [x] Comprobar revisión con nueva autorización, negativa de consentimiento y parada programada, preservando consignas y topología. Teclado nativo pendiente.
- [x] Congelar v4 y ejecutar doce regresiones seleccionadas (12/12), seis geometrías independientes (6/6) y doce controles (12/12).
- [ ] Revisar GUI, evidencias, documentación y guardar en el repositorio privado.
- [x] Desglosar las cinco fases en `configs/appendectomy_requirements.json`; mantenerlas separadas del banco de división aislada.

## Hito 1: entorno y prueba de viabilidad

- [x] Revisar el hardware y seleccionar un simulador ligero.
- [x] Instalar Python 3.11 local y crear el entorno aislado.
- [x] Terminar la instalación de PyBullet y Pillow.
- [x] Programar pinza cartesiana y escena de recoger y colocar.
- [x] Verificar el agarre por contacto físico.
- [x] Medir ensayos en posiciones variables y ejecutar control negativo.
- [x] Abrir la GUI en la Intel UHD 620 y comprobar la ejecución.
- [x] Guardar animación y resultados reproducibles.
- [x] Crear repositorio privado de GitHub.
- [x] Subir la versión comprobada y verificar que GitHub contiene el mismo commit local.
- [x] Crear documentación y guía para retomar el proyecto.

## Hito 2: adaptar al da Vinci Research Kit

- [x] Encontrar un modelo abierto del PSM compatible con PyBullet.
- [x] Descargar URDF y mallas a versión fija, conservando licencia y procedencia.
- [x] Incorporar seis grados de libertad, mordazas y articulaciones paralelas.
- [x] Programar cinemática inversa y movimientos dentro de los límites del modelo.
- [x] Recoger y colocar un cubo de 4 mm usando contacto físico.
- [x] Ejecutar veinte posiciones reproducibles, control negativo y GUI nativa.
- [x] Medir por separado éxito de tarea y precisión inferior a 2 mm.
- [x] Conseguir 20/20 en la regresión con precisión inferior a 2 mm usando el contacto v2.
- [x] Terminar la validación independiente de cien casos variados: 100/100 dentro de 2 mm, máximo inferior a 0,267 mm.
- [x] Ejecutar cinco controles negativos variados: 0/5 recogidas, resultado esperado.

## Hito 3: robustez de manipulación

La suite v2 combina cien posiciones nuevas con variaciones de masa, rozamiento, orientación inicial y torque de mordaza. Exige 100/100 con error inferior a 2 mm, manteniendo el control negativo. Los rangos y semillas están fijados en [PRECISION_V2.md](PRECISION_V2.md). Es un criterio de ingeniería de este modelo y no tiene significado clínico.

Una vez superada esta suite, conservar el cubo como regresión del control y pasar a una subtarea anatómica. Las variaciones de tamaño, obstáculos y recuperación podrán ampliarse cuando aporten información a esa subtarea.

## Hito 4: anatomía sintética y exposición supervisada

Objetivo siguiente: sujetar un apéndice sintético deformable y moverlo hasta exponer una región a una cámara virtual, con supervisión. Especificación y recursos: [RUTA_APENDICECTOMIA.md](RUTA_APENDICECTOMIA.md).

- [ ] Definir anatomía, instrumento, zonas protegidas y agarres con un especialista.
- [x] Probar un fantoma masa-muelles en PyBullet; ejecutar y registrar sus tiempos en el portátil.
- [x] Crear escena esquemática de ciego y apéndice, con propiedades declaradas y núcleo distal macizo.
- [x] Medir visibilidad, fuerzas, deformación, contactos y pérdidas de agarre.
- [x] Añadir autorización, pausa y parada bloqueada; comprobar S en la ventana nativa.
- [x] Validar once comprobaciones de referencia y nueve del controlador adaptable.
- [x] Comprobar cambio de dirección ante el obstáculo invertido y dos geometrías nuevas tras las correcciones.
- [ ] Sustituir el núcleo macizo por agarre blando validado y calibrar el material.
- [ ] Evaluar otro motor de deformación si aporta contacto y rendimiento adecuados; SOFA/LapGym no se ha instalado.
- [ ] Desarrollar recuperación y liberación supervisadas tras una parada.

Hay un fantoma híbrido deformable y una referencia de un brazo conservada. La escena bimanual amplía el banco con dos PSM activos y un parche elástico separado. La anatomía, las propiedades materiales y el contacto no están validados clínicamente. Faltan cámara ECM, tercer instrumento, puertos funcionales y herramientas específicas de la referencia Xi.

## Hito 4b: coordinación de dos instrumentos

- [x] Cargar un segundo PSM real del modelo abierto, con motores y centro remoto separado.
- [x] Mantener agarre y exposición mientras el segundo instrumento contacta un parche de ensayo y se retira.
- [x] Medir fuerzas del segundo instrumento, desplazamiento del parche y deriva de los centros remotos.
- [x] Incorporar guardas de contacto y separación entre brazos y parada conjunta.
- [x] Separar exposición del tejido, visibilidad con herramientas y contexto; seleccionar vistas virtuales ante oclusión.
- [x] Añadir renderizado de una pareja estéreo y controles de operador bimanuales.
- [x] Cerrar tres regresiones, dos casos nuevos y siete controles con huellas verificadas: 4/5 tareas y 7/7 controles; un caso nuevo falló por pérdida de agarre.
- [x] Guardar animación, pareja estéreo, gráficas e informes finales; comprobar la parada por teclado de ambos brazos.
- [x] Guardar la referencia inicial bimanual en GitHub: `fc09f8a`.
- [x] Investigar −18 grados y comprobar el agarre corregido con 2,5 s adicionales; ampliar situaciones y conservar las regresiones restantes.
- [ ] Sustituir el parche separado por anatomía deformable mecánicamente conectada y validada.
- [ ] Modelar herramientas apropiadas y trócares funcionales con pared abdominal y restricciones de acceso.

Especificación: [BIMANUAL.md](BIMANUAL.md). No se implementan corte ni energía como efectos visuales que aparenten una intervención real.

## Hito 4c: mantenimiento, rutas y división mecánica sintética

- [x] Añadir resistencia al giro de contacto finito, esfuerzo de agarre acotado y telemetría núcleo-punta; preservar intentos fallidos y compromisos del modelo.
- [x] Evaluar cinco regresiones, ocho casos nuevos amplios y siete controles de mantenimiento: 3/5 tareas, 3/8 nuevas y 7/7 controles. −18 pasa, pero otros casos fallan.
- [x] Preparar acceso y consultar rutas en copias cinemáticas aisladas; recuperar dos casos de proximidad.
- [x] Evaluar planificador: 2/3 regresiones y 3/6 nuevos, con 3/3 controles. Mantener las abstenciones, incluida la de acceso de −18.
- [x] Dividir físicamente la conectividad del propio tubo mediante corte local de muelles y caras; comprobar grafo, agarre y separación posterior.
- [x] Evaluar cuatro geometrías de división: 2/4 tareas; 5/5 controles conservan conectividad y cero muelles cortados.
- [x] Añadir cámara principal, autorización K y GUI soportada; verificar P/R/K/S, corregir pausa y cámara singular.
- [x] Guardar animación, gráfica, fuentes, manifiestos y 41 informes verificables, sin ocultar fallos.
- [x] Cerrar y verificar la subida de esta ampliación a GitHub: código y evidencias en `ad22ab7`, mismo hash local y remoto.
- [ ] Mejorar las regresiones de agarre, acceso y seguimiento de sección; fijar otros casos independientes después de cada corrección.
- [ ] Conectar anatomía calibrada, contacto blando, instrumento y fuerzas de corte validados, cierre y recuperación tras división parcial.

Detalle: [COORDINACION_Y_DIVISION.md](COORDINACION_Y_DIVISION.md). La división no incluye hemostasia ni constituye una apendicectomía.

## Hito 4d: acceso orientado y seguimiento de sección

- [x] Integrar planificación y división, con búsqueda de muñeca, ingreso lateral y contacto nativo.
- [x] Completar acceso −18° y mantener 2,5 s adicionales; completar división de ese caso.
- [x] Seguir el puente material que quede unido y comprobar topología, sin reconstrucción tras parada.
- [x] Medir contacto de herramienta, visibilidad de labios y superficie vecina; cámara centrada en sección.
- [x] Congelar fuentes y evaluar 3/4 divisiones conocidas y 1/6 nuevas, preservando todos los fallos.
- [x] Probar GUI A/P/R/K/S sin confundir su parada antes del corte con una división completa.
- [x] Cerrar verificación de diez controles (10/10) y evidencias: 21 informes, GUI y grabación, con integridad verificada.
- [x] Subir código y evidencias al repositorio privado: `4856ff9`, hash local y remoto comprobados.
- [x] Resolver +12° y los cinco fallos de los seis casos observados, dentro de la revisión 3 de contacto; evaluar otro lote independiente: 8/10 nuevas, con dos cortes parciales pendientes.

Detalle y semántica de las métricas: [ACCESO_Y_CORTE_V2.md](ACCESO_Y_CORTE_V2.md). Los hitos previos son históricos; no describen las limitaciones exactas de esta versión integrada.

## Hito 4e: robustez con contacto elástico del núcleo

- [x] Conservar intentos fallidos y fuentes por SHA; separar diagnósticos de agarre de tareas completas.
- [x] Introducir contacto de penalización declarado, con alarma de penetración y sin unir tejido a herramientas.
- [x] Ampliar vistas de contexto y sección, y reobservar rutas sin reducir márgenes de colisión.
- [x] Añadir alivio proximal de tensión antes del trabajo, conservando exposición lateral.
- [x] Verificar GUI A/P/R/K/P/S y parada desde PAUSED, sin corte y con consignas de ambos brazos mantenidas.
- [x] Grabar +12° completo con física DIRECT y renderizado CPU; inspeccionar imagen y gráficas.
- [x] Cerrar diez regresiones (10/10), diez situaciones nuevas (8/10) y diez controles (10/10), con fuentes y fallos verificados.
- [x] Subir resultados y documentos a GitHub: `5772fe3`, con igualdad del hash local/remoto comprobada; el cierre posterior solo modifica documentación.
- [ ] Calibrar material/contacto con fantomas y revisar el modelo con especialistas antes de atribuir relevancia quirúrgica.

Detalle de esta revisión: [ROBUSTEZ_V3.md](ROBUSTEZ_V3.md). No comparar un cambio de modelo de contacto con precisión medida en hardware.

## Hito 5: anatomía conectada y flujo supervisado

- [ ] Acceso: pared con capas, espacio de trabajo y puertos funcionales; el módulo de apertura/insuflación requiere física propia y supervisión.
- [ ] Exposición/liberación: ciego, base, referencias anatómicas, geometrías ocultas y adherencias con propiedades declaradas.
- [ ] Mesoapéndice: lámina conectada y continuidad vascular sintética; control verificable antes de división, sin llamar meso al parche aislado.
- [ ] Base: lumen y cierre verificables, prueba de fuga y sección condicionada al cierre; familias de lazos/clips/grapadora pendientes de modelar y revisar.
- [ ] Extracción: bolsa con contención, cierre y paso por puerto, midiendo contactos, rotura y fuga como proxies físicos.

Primero cerrar acceso/seguimiento tras corte parcial de `unseen-05/06` y diseñar recuperación supervisada. No restaurar ficticiamente topología ni reanudar automáticamente STOP. [FLUJO_OPERATORIO.md](FLUJO_OPERATORIO.md) especifica estas cinco fases; aún no existe un procedimiento completo validado.

## Hito 6: percepción o aprendizaje

Antes de ampliar el procedimiento, seguir [FLUJO_OPERATORIO.md](FLUJO_OPERATORIO.md): acceso/puertos, exposición y adhesiones, meso conectado y control vascular, cierre verificable antes de sección de base, y contención/extracción en bolsa. Todos son requisitos distintos; el tubo cortado no demuestra su cumplimiento. La configuración de puertos debe adaptarse a los instrumentos robóticos, sin convertir la referencia laparoscópica de tres orificios en una regla universal.

Añadir reconocimiento de estructuras e incertidumbre desde la cámara, conservando el ensayo bimanual como referencia de control. Revisar Appendix300 y sus anotaciones; no contiene por sí mismo una política del dVRK. Sustituir selección de vista virtual por un ECM con trayecto válido. Comparar cualquier aprendizaje con el controlador programado y métricas fijadas. Separación de tejido, cierre y control de sangrado necesitan modelos y validaciones propios.
