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
- [ ] Probar un tejido pequeño y medir estabilidad y carga del portátil; evaluar PyBullet y SOFA/LapGym.
- [ ] Crear escena sintética de ciego y apéndice, con propiedades declaradas.
- [ ] Medir visibilidad, fuerzas, deformación, contactos y pérdidas de agarre.
- [ ] Añadir autorización, parada y devolución del control.

No se han implementado todavía anatomía ni tejido deformable. Sus propiedades requieren una validación independiente del ensayo del cubo.

## Hito 5: percepción o aprendizaje

Añadir cámara, reconocimiento de estructuras e incertidumbre después de disponer del ensayo anatómico. Revisar Appendix300 y sus anotaciones; no contiene por sí mismo una política de control del dVRK. Después, valorar dos instrumentos y un supervisor de subtareas. Comparar cualquier método de aprendizaje con el controlador programado y métricas fijadas. Las tareas de separación de tejido, cierre y control de sangrado necesitan modelos y validaciones propios.
