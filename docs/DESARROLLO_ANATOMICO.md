# Desarrollo anatómico y condiciones para avanzar

14 de diciembre de 2026. Alcance autorizado: ampliar la investigación en simulación. No hay un plazo defendible para completar autonomía quirúrgica general a partir del banco actual.

## Entregables y evidencia requerida

| Etapa | Implementación necesaria | Evidencia para cerrarla |
|---|---|---|
| Recuperación | Revisión previa, consentimiento nuevo, seguimiento local; STOP terminal | Matriz v4 completa, sin agarre, autorización retirada, parada y conservación de topología |
| Espacio y puertos | Pared y abertura con colisiones, dimensiones declaradas, paso del instrumento y límite del centro remoto | Rutas válidas, entradas rechazadas y contactos medidos en varias distribuciones; una marca visual no basta |
| Anatomía conectada | Ciego/base, tubo y lámina que transmitan cargas, adherencias y geometrías variadas | Respuesta mecánica, fuerzas de reacción, deformación, exposición sostenida y controles sin agarre |
| Control vascular | Red conectada con flujo y fuga observables, cierre local y daño | Un vaso sin controlar debe mantener flujo o fuga y bloquear la división del procedimiento |
| Base | Luz continua, cierre mecánico y prueba de fuga antes/después | Un cierre incompleto debe fallar; no aceptar un indicador booleano sin medición independiente |
| Bolsa | Contención y cierre, interacción con muestra y puerto | Extracción sin pérdida, controles de bolsa rota y muestra fuera; elevar el fragmento no satisface la prueba |
| Percepción | Estimaciones desde imágenes y profundidad, confianza y oclusión | Error respecto al estado reservado para evaluación; abstención al perder observabilidad |

El controlador conserva una referencia con estado exacto para comparar con percepción. Los casos usados para ajustar pasan a regresión; cada revisión congela otro conjunto independiente. Una arquitectura Xi de referencia no convierte los Classic PSM disponibles en Xi ni da Vinci 5.

## Primer experimento de unión mecánica

`src/connected_anatomy.py` y `scripts/probe_connected_anatomy.py` añaden una cinta experimental de partículas: nueve nodos dinámicos, nueve anclajes y veintiséis muelles. Los enlaces transmiten fuerzas iguales y opuestas al tubo y a los anclajes. No se une el tejido al robot. El antiguo parche sigue presente como elemento histórico; la cinta es un componente diferente y no convierte el parche en mesoapéndice.

La rigidez inicial de 0,15 N/m es una elección de desarrollo sin calibrar. Las partículas internas no colisionan con el tubo: las cargas se transmiten por los muelles; los contactos de instrumentos permanecen activos y se supervisan. No hay todavía una superficie de lámina continua, vasos, adherencias validadas ni tejido blando de agarre. El experimento es solo de exposición y no ejecuta división.

Este módulo no se promociona al lanzador principal hasta ejecutar positivos variados, negativo sin agarre, auditoría de fuerzas/energía y comprobación de parada. Sus fallos deben conservarse. La matriz v4 permanece separada y sus fuentes no se modifican durante los ensayos.

## Desarrollo observado el 14 de diciembre

La primera exposición falló porque el controlador de división seguía preparando acceso al parche histórico. La variante de exposición sola evita ese requisito y completó nominal y +12° con diez muestras de mantenimiento al 100 %. −18° perdió agarre: son 2/3 casos de desarrollo, no validación independiente. El negativo sin agarre se detuvo correctamente. Se conservan las dos fuentes exactas y todos los informes.

Una inyección `--stop-at 2` reveló que el avance coordinado heredado no consume ese parámetro: el ensayo terminó, por tanto la comprobación de parada falló aunque `exposure_success` fuera verdadero. Se añade una guarda explícita por paso al módulo conectado y se repiten nominal, sin agarre y parada. No confundir éxito de exposición con éxito del control de parada. Las cotas son de ingeniería, reactivas y sin calibración tisular.

## Revisión con especialista pendiente

Preparar una revisión con un cirujano con experiencia robótica y una persona especializada en simulación de tejidos. Aún no se ha contactado a nadie. Para esa revisión hacen falta: imágenes del modelo con escala, instrumentos realmente disponibles, distribución de puertos, estructuras que deben identificarse, variantes y complicaciones prioritarias, medidas que constituyan daño/fuga/contención y propiedades que necesitan calibración.

No convertir los tamaños, métodos o secuencias aportados como referencia en una política clínica universal. El acceso a través de pared y la insuflación requieren física propia y supervisión; pueden desarrollarse después del espacio ya accedido. El primer objetivo anatómico será exposición de estructuras conectadas y variables, antes de autorizar maniobras destructivas en un modo de procedimiento.
