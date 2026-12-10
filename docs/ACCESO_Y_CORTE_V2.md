# Acceso orientado y corte con seguimiento local

Actualizado: 10 de diciembre de 2026. Ampliación de investigación sobre un fantoma, sin validación anatómica ni clínica.

## Cambios frente a la versión entregada

La referencia `ad22ab7` separaba el planificador y la división: el acceso de −18 grados se rechazaba y la división completaba dos de cuatro geometrías. La nueva escena integra ambas subtareas en `TrackingDivision`:

1. El primer PSM sujeta por contacto y expone el tubo.
2. Se buscan orientaciones de muñeca del segundo PSM en la copia cinemática.
3. El segundo instrumento entra por una ruta tridimensional, contacta el parche permitido y se retira.
4. Con autorización, cambia el objetivo de observación a la sección del tubo, sigue su movimiento y corta localmente los enlaces autorizados.
5. Se verifica la desconexión del grafo y el primer PSM eleva el segmento sujeto.

El núcleo macizo, el tubo masa-muelles, las pinzas originales y los centros remotos son los mismos. No se fijan objetos al robot ni se sobrescriben posiciones del fantoma durante la ejecución. El parche sigue separado del tubo; la división modifica el propio tubo.

## Corrección del acceso

El planificador anterior comprobaba una única orientación del instrumento y usaba aproximaciones esencialmente verticales. En −18 grados había una postura final accesible con otra orientación, pero el descenso vertical encontraba la superficie del tubo. `AdaptiveAccess` evalúa rotaciones de muñeca, conserva los límites articulares y consulta posiciones de espera y rutas de entrada lateral. En la prueba de desarrollo de −18 grados seleccionó una inclinación de 20 grados de entre las candidatas y completó los dos contactos y 2,5 s adicionales de mantenimiento.

Los ensayos de poses se hacen en una copia cinemática: las articulaciones hipotéticas no mueven la escena física. Los motores ejecutan la ruta comprobada. La búsqueda conserva 31 muestras por segmento, márgenes de 0,75 mm entre brazos y 0,15 mm frente a los demás obstáculos del planificador. Sigue sin ser una garantía de colisión continua ni un modelo predictivo de deformación.

La entrada termina al detectar contacto nativo con el parche; después se ajusta la pequeña indentación y se comprueba mantenimiento de la fuerza. Se conservan el umbral de 1 mN y los 70 pasos físicos mínimos por contacto, con dos contactos requeridos. El esfuerzo de agarre, las alarmas y los límites de deformación anteriores permanecen activos.

## Corrección del corte y de su observación

La versión anterior guardaba un objetivo antes de la aproximación y podía quedar fuera de la zona de corte cuando el tejido se desplazaba. Ahora se observa de nuevo el objetivo después de cada tramo directo de 40 ms, con solicitudes locales de hasta 0,3 mm; las rutas de evasión pueden durar más y mantienen las guardas físicas de 1 ms. También se vuelve a observar durante el cierre de la herramienta.

Tras un corte parcial, el promedio de los dos anillos de la sección puede quedar en espacio vacío. El objetivo pasa a un puente de material que siga conectado, elegido entre los enlaces de la misma sección autorizada. **Los 1,5 mm se miden al objetivo local observado, no a un centro geométrico abandonado por los extremos separados.** Esta referencia es distinta de la anterior y queda registrada junto con el centro de los anillos.

La autorización estructural sigue limitada a los 40 enlaces que cruzan la partición entre los anillos 2 y 3. No se cortan enlaces de otras zonas por estar próximos. Cada paso elimina únicamente enlaces autorizados cuyo punto medio quede a ≤ 3,5 mm de la punta, y las caras afectadas. No se aumentó ese radio. Se registran las parejas de nodos cortadas, sus distancias y la conectividad. El éxito exige cortar los 40, desconectar la base del segmento distal, conservar el agarre y aumentar en más de 2 mm la separación entre anillos.

La vigilancia de la región del suelo es apropiada para exponer y contactar el parche, pero no define la visibilidad de una sección deformable durante el corte. Al empezar la división se cambia explícitamente de objetivo: se usan tres centros de triángulos orientados hacia la cámara en cada labio retenido, seis muestras en total; el contexto usa ocho muestras de superficie vecina. Los porcentajes de esta fase **no son comparables directamente con los 25 rayos de la región fija del suelo**.

Las partículas esféricas de colisión son ópticamente invisibles. Sus volúmenes no se cuentan dos veces como superficie opaca: la intersección se calcula con la malla continua que se renderiza. La exposición excluye la oclusión intencional del segundo instrumento; la visibilidad directa y el contexto incluyen herramientas. Se mantienen los criterios del ensayo de exposición ≥ 80 % y contexto ≥ 40 %. La cámara virtual puede elegir vistas más oblicuas; no hay ECM ni comprobación de una trayectoria real de endoscopio.

## Fuerzas, paradas y controles

| Magnitud | Límite nominal del ensayo |
|---|---:|
| Resultante de contacto del instrumento de agarre | 0,25 N |
| Compresión de agarre | 0,8 N |
| Extensión axial del modelo | 65 % |
| Fuerza normal sobre el parche de contacto | 0,08 N |
| Suma normal de contacto herramienta–fantoma en división | 0,8 N |
| Resultante de contacto herramienta–fantoma en división | 0,25 N |
| Distancia de punta al objetivo local para cortar | 1,5 mm |
| Radio de la envolvente virtual de corte | 3,5 mm |

Son ajustes de ingeniería de este modelo, no límites seguros para personas. Las nuevas fuerzas son contactos nativos con partículas, no fuerzas de corte de tijeras ni trabajo de fractura. Las alarmas son reactivas; mantenerlas no prueba que impidan todo exceso entre muestras.

La matriz incluye falta de autorización, pinza abierta, corte deshabilitado, parada antes del corte, herramienta fuera de zona, oclusión de la sección, un umbral de contacto muy bajo, falta de autorización de movimiento y geometría fuera de dominio. Esos controles deben dejar cero enlaces cortados y el grafo conectado. El control de oclusión usa una placa ópticamente opaca con geometría real de rayos y contactos mecánicos desactivados solo para esa prueba.

Hay además una parada después del primer paso de corte. Puede haber separación parcial o completa en ese paso: no se restaura ficticiamente el tejido. Debe conservarse la topología alcanzada, con una sola operación de corte y sin cambiar consignas ni esfuerzo tras la parada. No se ha implementado recuperación de una división parcial.

## Validación y procedencia

La versión se congela antes de ejecutar la matriz final. `scripts/validate_operative_v2.py` guarda fuentes, manifiestos, casos y resúmenes separados para regresión, situaciones nuevas y controles. Los casos ya observados y usados para corregir son regresiones. Se fijaron seis situaciones nuevas con semilla `247813`: orientación ±24 grados, traslación ±1,4 mm, desplazamiento longitudinal del objetivo ±2 mm, transversal ±0,6 mm, cámara inicial ±5 mm, rigidez 1,65–1,95 N/m y masa 0,95–1,05 g. Son rangos declarados, no anatomías clínicas.

Las pruebas de desarrollo y sus fallos se conservan en `results/access-v2/` y `results/tracking-v2/`. Se corrigió el verificador para que una detención antes de llegar al corte, con medidas de corte ausentes, se guarde como tarea fallida en vez de abortar el lote; no cambió el controlador ni los criterios del ensayo por ese ajuste.

La matriz final está completa: acceso −18° con 2,5 s adicionales 1/1; divisiones conocidas 3/4 (nominal, invertida y −18°); casos nuevos 1/6; controles 10/10. +12° pierde exposición antes del corte (0 enlaces); es una regresión respecto a la división anterior. Las cinco nuevas tareas fallidas se detienen por compresión, deformación, falta de acción de exposición (dos) o pérdida de agarre. No convertir esas paradas en éxitos. Las fuentes y los informes entregados anteriormente siguen intactos.

`scripts/verify_operative_v2.py` comprobó los 21 informes, huellas comunes y manifiestos, enlaces autorizados, distancias locales, conectividad, separación y consignas/topología tras STOP. `status.json` registra integridad verdadera y todas las expectativas falsas: no se completaron todos los positivos. Los nueve controles de no corte dejan el tubo conectado; el décimo conserva el estado alcanzado en el primer paso sin cambios posteriores. La GUI registró A/P/R/K/S, con parada antes del corte; la grabación DIRECT de −18° completó división y elevación. Ambos tipos de ejecución se documentan por separado.

## Archivos y ejecución

- `src/adaptive_access.py`: orientación, rutas laterales y contacto medido.
- `src/tracking_division.py`: integración, seguimiento, observación y corte local.
- `src/operative_ui.py`: interfaz nativa con cámara que sigue la zona activa.
- `results/operative-v2/`: matriz final, manifiestos, controles e interfaz.

```powershell
.\.venv\Scripts\python.exe src\operative_ui.py
.\.venv\Scripts\python.exe scripts\validate_operative_v2.py --group regression
.\.venv\Scripts\python.exe scripts\validate_operative_v2.py --group new
.\.venv\Scripts\python.exe scripts\validate_operative_v2.py --group controls
```

En ventana: A autoriza movimientos; K división; P/R pausa y reanudación; S parada; C/O cámara y vista general. La guía de sección utiliza el estado exacto del simulador y no es detección desde imagen. La coloración del lecho es visual y no añade anatomía ni cambia colisiones. Las animaciones usan tiempo simulado, sin implicar ejecución en tiempo real.

Siguen faltando anatomía calibrada, contacto blando validado, tijeras y fuerzas de corte reales, muñón cerrado, vasos, hemostasia, percepción desde imagen, ECM y puertos funcionales. El objetivo es una subtarea de investigación reproducible, no una operación validada.
