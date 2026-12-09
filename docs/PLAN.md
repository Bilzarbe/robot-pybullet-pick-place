# Plan de trabajo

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
- [ ] Subir la versión comprobada y verificar que GitHub contiene el mismo commit local.
- [x] Crear documentación y guía para retomar el proyecto.

## Hito 2: adaptar al da Vinci Research Kit

- [x] Encontrar un modelo abierto del PSM compatible con PyBullet.
- [x] Descargar URDF y mallas a versión fija, conservando licencia y procedencia.
- [x] Incorporar seis grados de libertad, mordazas y articulaciones paralelas.
- [x] Programar cinemática inversa y movimientos dentro de los límites del modelo.
- [x] Recoger y colocar un cubo de 4 mm usando contacto físico.
- [x] Ejecutar veinte posiciones reproducibles, control negativo y GUI nativa.
- [x] Medir por separado éxito de tarea y precisión inferior a 2 mm.
- [ ] Conseguir precisión inferior a 2 mm de forma consistente. Resultado actual: 9/20.

## Hito 3: robustez de manipulación

Pendiente: mejorar la liberación, probar semillas nuevas, variar tamaño, masa, rozamiento y orientación del objeto e introducir obstáculos y recuperación tras un fallo. Registrar tasa de éxito, errores y contactos no deseados. Criterio propuesto: al menos 95 de 100 ensayos con error inferior a 2 mm dentro de un rango de condiciones previamente documentado, con resultados completos y fallos explicados. Este umbral es de ingeniería del prototipo y no tiene significado clínico.

El primer prototipo ya funciona en este ordenador. La estimación inicial de 2 a 5 jornadas para una demostración ha quedado sustituida por el resultado obtenido. Para la siguiente fase se mantiene una orientación provisional de 1 a 2 semanas de trabajo, según el alcance de las variaciones y los problemas de contacto que aparezcan; no es una fecha comprometida.

## Hito 4: ampliar la aproximación a robótica quirúrgica

El modelo PSM abierto y su centro remoto de movimiento ya están incorporados. Queda valorar otros instrumentos, dos brazos, cámara endoscópica y tareas más cercanas a entrenamiento quirúrgico. Elegir estas tareas con asesoramiento especializado si se busca relevancia clínica. No trasladar directamente a hardware las ganancias o fuerzas del modelo actual.

## Hito 5: percepción o aprendizaje

Comparar primero con el controlador programado existente. Añadir visión o aprendizaje solo después de disponer de datos y métricas que permitan evaluar mejoras. Los entrenamientos grandes podrían requerir otro ordenador o recursos externos, pendientes de decisión del usuario.
