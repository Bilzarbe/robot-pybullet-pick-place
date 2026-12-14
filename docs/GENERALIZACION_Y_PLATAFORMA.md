# Configuración da Vinci y generalización

Ampliación experimental del 14 de diciembre: [VASTAGO_Y_ACCESO_V3.md](VASTAGO_Y_ACCESO_V3.md) utiliza un derivado PSM con colisión de vástago, cavidad rígida, hojas y cámara motorizada propia. La revisión de exposición no se ha promocionado al lanzador ni valida el carro, docking, ECM del fabricante o procedimiento completo. El archivo de referencia Xi y las descripciones siguientes conservan la arquitectura base/histórica; no convierten los prototipos en una réplica Xi.

Actualización vigente: consultar [ROBUSTEZ_V3.md](ROBUSTEZ_V3.md), [FLUJO_OPERATORIO.md](FLUJO_OPERATORIO.md) y [ESTADO.md](ESTADO.md). Los resultados previos de esta guía son históricos y se conservan por versión.

## Referencia física y estado real de la escena

Se toma **da Vinci Xi** como referencia de arquitectura, porque el usuario no ha indicado un modelo concreto. Tiene cuatro manipuladores para hasta tres instrumentos y un endoscopio, según la [descripción de la FDA](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfRes/res.cfm?id=219087). La [página del fabricante](https://www.intuitive.com/en-us/products-and-services/da-vinci/xi) y su [catálogo de instrumentos](https://www.intuitive.com/en-us/-/Media/ISI/Intuitive/pdf/xi-x-ina-catalog-no-pricing-us-1052082.pdf) son referencias del diseño. Esto no convierte el PSM clásico de SurRoL en un modelo Xi.

| Función de referencia | Representación actual | Desarrollo pendiente |
|---|---|---|
| Endoscopio | Cámara virtual con selección de encuadre y pareja de renders estéreo | Brazo ECM, trayecto de cámara válido y percepción/profundidad |
| Instrumento de agarre y exposición | Un PSM clásico activo, con contacto simplificado | Geometría y contacto de un instrumento adecuado al tejido |
| Instrumento de trabajo | Segundo PSM clásico; contacto romo sobre parche separado y división local de muelles del tubo con envolvente virtual | Tijeras y fuerzas de corte validadas, anatomía y herramientas intercambiables |
| Tercer instrumento, cuando se utilice | Sin brazo adicional cargado | Retracción auxiliar y evitación de colisiones entre brazos |

La configuración está registrada en [configs/platform_xi_reference.json](../configs/platform_xi_reference.json), con cada función marcada como implementada o pendiente. El catálogo incluye pinzas como Cadiere o ProGrasp, instrumentos bipolares, tijeras y aplicadores de clips. La elección para un procedimiento y el papel de cada brazo se definirán con un especialista; el catálogo no prescribe un protocolo de apendicectomía.

El ensayo bimanual vigila separación/contacto entre los modelos y deriva de sus centros remotos. Las marcas de esos centros son visuales, sin trócares funcionales. Para parecerse a una intervención también hacen falta puertos y pared abdominal, restricciones de acceso, disposición del carro, intercambio de instrumentos, asistencia junto al paciente y un flujo supervisado. Energía, fuerzas de corte, cierre y control de sangrado necesitan modelos independientes. Detalle y límites del parche: [BIMANUAL.md](BIMANUAL.md).

La ampliación del 10 de diciembre implementa división topológica del propio tubo, sin fuerzas de tijeras, cierre ni hemostasia. Añade cámara principal y un planificador experimental separado. La corrección del agarre de −18 grados no impide que el planificador se abstenga por acceso. Los lotes nuevos muestran fallos y no permiten afirmar universalidad. Véanse [COORDINACION_Y_DIVISION.md](COORDINACION_Y_DIVISION.md) y [ESTADO.md](ESTADO.md) para las cifras actuales; las seis exposiciones siguientes describen la referencia previa de un brazo.

## De una trayectoria a una decisión basada en el estado

La primera exposición seguía un destino programado. Cambiar solo el rozamiento o desplazar la escena no demostraba que el robot decidiera otra maniobra.

El nuevo controlador observa la región objetivo, el cuerpo deformado, las fuerzas y la zona protegida. En cada iteración obtiene la dirección local del cuerpo, evalúa acciones laterales cortas con elevación, predice su efecto geométrico y rechaza acciones que invaden el volumen protegido o exceden la deformación prevista. Ejecuta una acción mediante la física de contacto, vuelve a observar y termina cuando la visibilidad medida alcanza el objetivo. Los JSON guardan todas las decisiones, sus predicciones y su resultado observado.

El predictor aproxima cómo se desplazaría la superficie a corto plazo; no teletransporta el tejido ni sustituye la simulación física. Los límites de fuerza, deformación y parada siguen activos durante cada acción.

Este controlador utiliza el **estado exacto del simulador**, no reconoce anatomía en vídeo ni ha aprendido una operación de demostraciones clínicas. La próxima capa debe aportar percepción e incertidumbre antes de atribuirle adaptación a escenas reales.

## Comprobaciones de diversidad

Se conservan cuatro casos de regresión del controlador adaptable. Dos de ellos fallaron en la primera versión y se utilizaron para corregir orientación y estabilización, por lo que no se cuentan como casos independientes:

1. Geometría nominal.
2. Misma geometría y objetivo, con el obstáculo en el lado opuesto. Debe cambiar el signo de su primera acción lateral.
3. Orientación de +30 grados, desplazamiento de posición, otra zona objetivo, cámara desplazada y material más flexible.
4. Orientación de −25 grados, otros desplazamientos y objetivo, cámara desplazada y material más rígido.

Tras esas correcciones se fijaron dos casos nuevos, con orientaciones de +12 y −33 grados, nuevos desplazamientos de cámara y objetivo y rigideces de 1,65 y 1,95 N/m. Se identifican como `heldout-positive` y `heldout-negative` y se mantienen separados de los cuatro casos usados para ajustar el controlador.

Se añaden parada del operador, ausencia de agarre y una geometría fuera del dominio sintético declarado, que debe detenerse antes de mandar una trayectoria. La suite ampliada de nueve casos pasó 9/9. Las seis exposiciones mantuvieron 96–100 % de visibilidad geométrica y necesitaron entre tres y nueve acciones. El caso con obstáculo invertido cambió el signo de su primera acción lateral respecto al nominal. Los dos casos nuevos pasaron sin modificar el controlador tras observar sus resultados.

La suite está en `scripts/validate_adaptive_exposure.py` y el [resumen](../results/appendix-adaptive/summary.json) registra condiciones, acciones y resultados. El fallo inicial y los dos informes de los casos girados se conservan con el prefijo `initial-` en `results/appendix-adaptive/`.

## Qué significa el objetivo de “cualquier caso”

Se conserva como dirección de investigación, no como una promesa verificable con estos pocos fantomas. El desarrollo deberá ampliar y separar casos de ajuste, validación e independientes: anatomías y posiciones distintas, deformabilidad, visibilidad, agarres, movimiento de cámara, obstáculos y fallos. Más adelante se necesitan variaciones clínicas relevantes y evaluación externa con especialistas.

Un caso fuera de las condiciones conocidas debe provocar una parada o petición de intervención. La escena actual limita algunos parámetros geométricos y detiene una planificación sin acción factible; esos controles no detectan por sí mismos todas las situaciones desconocidas. Tampoco simulan las complicaciones de una intervención real.

La evaluación debe contar exposiciones correctas, cambios de acción ante situaciones distintas, fuerza y deformación, contacto no permitido, recuperación y abstenciones correctas. Un porcentaje de éxito en un conjunto finito no demuestra capacidad universal. Se publicarán tanto éxitos como detenciones y fallos, con las condiciones de cada caso.
