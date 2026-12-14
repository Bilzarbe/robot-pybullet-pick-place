# Puertos de acceso y cámara restringida: prototipo

14 de diciembre de 2026. Ampliación experimental en DIRECT sobre `ConnectedAnatomy`. El lanzador soportado sigue en v3 y la recuperación v4 conserva sus fuentes y evidencias.

## Qué cambia físicamente

`access_ports.py` construye un collar rígido mediante dieciséis segmentos con colisión activa. Abertura interior nominal de 12 mm, radio exterior de 15 mm y espesor de 4 mm. Las caras interiores delimitan una abertura poligonal; la comprobación geométrica usa conservadoramente el círculo inscrito. No es una válvula, una pared por capas ni una reproducción calibrada de un trócar.

`port_exposure.py` coloca dos collares en los centros remotos nativos de los PSM. Son posiciones del modelo, no una distribución clínica de puertos: en esta escena los centros están aproximadamente a z=220 mm y separados 35 mm. No se escala ni teletransporta el robot o el tejido para aparentar anatomía. No hay pared abdominal completa, apertura ni insuflación física.

Se mide la intersección del eje local Z del eslabón de rotación del instrumento con el plano de entrada. La holgura resta un radio de vástago declarado de 2,5 mm, su proyección por inclinación y la excursión a través del espesor. Este radio es una aproximación de ingeniería adicional a las colisiones nativas de la malla, no una medición validada del instrumento. Holgura negativa produce STOP; contacto normal agregado sobre un collar >0,01 N también. Los límites son reactivos y no son umbrales de lesión.

El segundo PSM permanece cargado y vigilado, pero no trabaja en el experimento de exposición sola. Las consignas de ambos brazos y el esfuerzo de agarre se conservan tras parada. No se modifica la topología ni se fija tejido al robot.

## Cámara

La cámara virtual solo selecciona entre tres distancias sobre una misma recta entrada–objetivo, con entrada fijada en `[0,-0.020,0.220]` m y cono máximo de 20° respecto a la normal. No puede recurrir al banco libre de 96 vistas del controlador anterior. Los informes guardan entrada, ojo y objetivo; el verificador comprueba colinealidad, orden y ángulo.

La entrada de cámara es una restricción geométrica, sin collar físico, endoscopio ni manipulador ECM. Tampoco hay trayectoria de cambio de vista validada, óptica calibrada ni percepción desde imagen. La selección usa estado exacto. Se separa acceso geométrico de visibilidad: el objetivo está oculto deliberadamente antes de traccionar. La primera guarda que exigía exposición inicial se detenía incluso en nominal; esos fallos y fuentes están conservados.

## Evidencias completas

| Ensayo actual | Resultado |
|---|---|
| Exposición nominal y +12° | 2/2; diez muestras finales de exposición ≥80 %, agarre y límites del ensayo |
| Sin agarre | STOP `grasp_not_established`, cero división |
| Puerto descentrado 8 mm | STOP `shaft_outside_access_port`, holgura negativa medida |
| Parada programada a 2 s | STOP, consignas de ambos brazos, esfuerzo y topología constantes |
| Geometría física: esfera por centro y sobre dos bordes | 3/3; atraviesa el centro sin contacto y queda retenida por los bordes con contacto nativo |

Los cinco ensayos integrados tienen la misma fuente; son desarrollo, no situaciones clínicas ni muestra independiente. En los dos positivos la mínima holgura registrada es aproximadamente 3,201 mm y no se detecta contacto con los collares. No convertir ausencia de contacto en validación de fuerza de pared. Las pruebas de borde usan una esfera, no prueban choque del PSM contra todos los segmentos ni continuidad de todas las trayectorias.

`results/access-development/status.json` verifica los cinco informes, las fuentes nuevas y la base histórica intacta; `results/access-geometry/report.json` conserva posiciones, contactos y evolución física. Instantáneas exactas en `results/access-development/source-snapshots/`. No hay prueba GUI ni vídeo nuevo. El fallo de agarre conectado de −18° sigue pendiente y no se reinterpreta como resuelto.

```powershell
.\.venv\Scripts\python.exe scripts\verify_access_development.py
# Nuevos ensayos: se rechaza sobrescribir evidencia existente.
.\.venv\Scripts\python.exe scripts\probe_port_exposure.py --yaw 12
```

## Próximo paso

Ampliar geometrías de acceso y fuerzas de borde del instrumento, limitar inserción/retirada y revisar los centros/diámetros con un especialista. Corregir el agarre conectado −18° antes de promocionar el módulo. Después sustituir los collares aislados por pared/cavidad conectada y añadir una superficie anatómica continua y adherencias. Vasos, cierre de luz, prueba de fuga, bolsa y percepción siguen pendientes. Esta ampliación no completa la fase de entrada de la operación.
