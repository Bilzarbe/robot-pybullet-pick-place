# Ruta hacia investigación de apendicectomía robótica

Actualización vigente: las cinco fases solicitadas por el usuario, sus criterios y carencias están en [FLUJO_OPERATORIO.md](FLUJO_OPERATORIO.md). El banco de contacto/exposición/corte está en [ROBUSTEZ_V3.md](ROBUSTEZ_V3.md) y [ESTADO.md](ESTADO.md). Los hitos previos de esta guía se conservan como historia, sin convertir el ensayo aislado de corte en procedimiento completo.

Actualizado: 10 de diciembre de 2026. Estado: fantoma, dos instrumentos, mantenimiento del agarre, planificación experimental y división topológica local, con cámara e interbloqueos de operador. Resultados y límites: [COORDINACION_Y_DIVISION.md](COORDINACION_Y_DIVISION.md).

## Qué aporta el prototipo actual

La tarea del cubo comprueba que podemos cargar el instrumento dVRK, controlar sus articulaciones, sostener un objeto, soltarlo y medir el resultado. Una vez superada la prueba de precisión definida, se conservará como regresión del control. El siguiente hito debe medir una capacidad relacionada con la operación.

La apendicectomía añade anatomía variable, tejido deformable, percepción endoscópica, manipulación con fuerzas limitadas, coordinación de instrumentos y respuesta a situaciones imprevistas. La revisión de [autonomía en cirugía aguda de 2026](https://link.springer.com/article/10.1007/s11701-026-04224-5) distingue las demostraciones de laboratorio de la práctica clínica y destaca la necesidad de compartir el control con el equipo quirúrgico. Nuestro objetivo próximo es una subtarea supervisada y medible en un modelo sintético.

## Próximo hito recomendado: exponer una zona de un apéndice sintético

Construir una escena pequeña con un ciego y un apéndice sintéticos, una unión deformable y regiones vecinas protegidas. Un instrumento sujetará una zona de agarre previamente definida y moverá el tejido hasta hacer visible una región objetivo a una cámara virtual. El usuario podrá autorizar la acción, detenerla y recuperar el control.

Primero se usarán las posiciones conocidas del simulador para separar los fallos de control de los de percepción. Después se sustituirá ese acceso por estimaciones desde imagen. El modelo anatómico inicial será una representación de ingeniería y necesitará revisión de un especialista antes de atribuirle relevancia quirúrgica.

La arquitectura conecta observación, decisión y control. Ya existen el instrumento, un fantoma híbrido masa-muelles, medidas geométricas y un supervisor básico. La percepción anatómica desde imagen y su incertidumbre quedan por desarrollar. Detalle del prototipo y sus límites: [APENDICE_SINTETICO.md](APENDICE_SINTETICO.md).

```mermaid
flowchart LR
    A[Cámara virtual] --> B[Anatomía e incertidumbre]
    B --> C[Supervisor de la subtarea]
    H[Autorización y parada humana] --> C
    C --> D[Control del PSM]
    D --> E[Tejido sintético]
    E --> A
    E --> F[Fuerzas y deformación]
    F --> C
```

| Capacidad | Entregable | Cómo se evaluará |
|---|---|---|
| Tejido deformable | Escena sintética y propiedades declaradas | Estabilidad numérica, deformación y recuperación al soltar |
| Agarre y tracción | Control que mantenga el tejido sujeto | Pérdidas de agarre, fuerza y deformación máximas |
| Exposición | Cámara y región objetivo | Porcentaje visible y mantenimiento de la visibilidad |
| Protección de zonas vecinas | Regiones con límites explícitos | Contactos y entradas no autorizadas |
| Supervisión | Estados de espera, autorización, ejecución y parada | Tiempo de parada y comportamiento tras perder el agarre |

Los límites de fuerza y deformación se declararán como parámetros del ensayo, no como valores seguros para tejido humano. Los valores con significado clínico requieren medidas y criterio especializado. El error de 2 mm del cubo tampoco es un umbral de seguridad quirúrgica.

## Orden de desarrollo después del cubo

1. **Definir el ensayo anatómico con asesoramiento quirúrgico.** Fijar estructuras, zona que se desea exponer, instrumento y geometría de agarre adecuados, agarres permitidos y fallos que deben detener la tarea. El tejido necesita propiedades de contacto y calibración independientes de las usadas para el cubo. La [guía de SAGES sobre apendicitis](https://www.sages.org/publications/guidelines/guideline-for-the-diagnosis-and-treatment-of-appendicitis/) aporta contexto clínico; no es una especificación de control robótico.
2. **Probar un tejido deformable pequeño.** Comparar lo que permite PyBullet con un escenario existente de SOFA/LapGym. Medir carga de CPU, memoria y estabilidad en este portátil antes de elegir motor e integrar anatomía.
3. **Añadir percepción desde cámara.** Identificar el objetivo, los instrumentos y las zonas protegidas; medir error espacial, oclusiones e incertidumbre. Una detección poco fiable debe dejar la acción esperando supervisión.
4. **Coordinar dos instrumentos y cámara.** Mantener exposición y evitar interferencias entre herramientas en la escena sintética.
5. **Representar el flujo de la intervención.** Un supervisor debe saber qué subtarea está autorizada, qué observación la termina y cuándo devolver el control. Las etapas que impliquen separación de tejido, cierre o control de sangrado necesitan modelos y criterios propios; no se obtienen extendiendo una trayectoria del cubo.
6. **Validación fuera del simulador.** Solo después de validar el modelo y las subtareas con un equipo especializado tendría sentido estudiar fantomas físicos y hardware de investigación. No hay un plazo defendible para uso clínico a partir de este prototipo.

## Recursos concretos ya identificados

**SOFA y LapGym.** [sofa_env](https://github.com/ScheiklP/sofa_env) proporciona entornos de manipulación, retracción y otras tareas laparoscópicas sobre SOFA. Es un candidato para estudiar tejido deformable. No está instalado ni se ha probado su rendimiento en este ordenador; tampoco implica disponer de una apendicectomía completa.

**Appendix300.** El artículo de [Scientific Data de 2026](https://www.nature.com/articles/s41597-026-07593-6) describe vídeos de 330 casos y fragmentos de 100 segundos alrededor de la visibilidad del apéndice. Puede orientar la fase de percepción. Se deben revisar las anotaciones disponibles: no se presupone que contenga máscaras anatómicas, fuerzas o comandos de robot, ni que sirva por sí solo para aprender una operación completa. Datos: [registro del conjunto](https://doi.org/10.25532/OPARA-1173). No se ha descargado ningún vídeo ni metadato clínico en este proyecto.

**Trabajo específico sobre apendicectomía autónoma.** Zhang y colaboradores publicaron *A Step Towards Conditional Autonomy — Robotic Appendectomy*, IEEE RA-L, 2023; está recogido por el [grupo de investigación de Imperial College](https://sensingintel.org/index.php?id=58). Conviene revisar su método y evaluación antes de diseñar el supervisor. En esta sesión se verificó la referencia; no se ha reproducido su método ni identificado un paquete de código listo para integrar.

## Límites del estado actual

La referencia bimanual inicial incorpora dos PSM clásicos, cámara virtual y fantoma con núcleo distal macizo. El segundo instrumento contacta un parche separado mecánicamente del tubo. Hay medidas, autorización, pausa y parada. No incorpora mesoapéndice anatómico, hemostasia ni fuerzas calibradas. Véanse [BIMANUAL.md](BIMANUAL.md) y [GENERALIZACION_Y_PLATAFORMA.md](GENERALIZACION_Y_PLATAFORMA.md).

La referencia de contacto anterior se amplió con división local de muelles y superficie del propio tubo, seguida de elevación del segmento sujeto. Eso añade separación mecánica al banco; siguen faltando anatomía conectada, instrumento y fuerzas de corte validados, cierre y control vascular. La suite de división completó dos de cuatro geometrías y cinco controles negativos; no constituye una operación completa. El siguiente trabajo debe abordar los fallos de acceso, agarre y seguimiento de sección antes de ampliar subtareas destructivas.
