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

El usuario recordó que el objetivo es una operación de apendicitis. Tras cerrar el umbral del cubo, se conservará como regresión y se priorizará la exposición supervisada de un apéndice sintético deformable. Se medirán fuerzas, deformación y visibilidad, y se evaluarán recursos de percepción y simulación ya identificados. La ruta está en `RUTA_APENDICECTOMIA.md`; es una propuesta de desarrollo, aún sin anatomía implementada.
