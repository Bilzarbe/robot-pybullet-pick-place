# Estado del proyecto

Actualizado: 10 de diciembre de 2026, Europe/Madrid.

## Trabajo en curso: robustez y flujo operatorio

La candidata `src/contact_stable_division.py` está congelada: contacto de penalización elástico en el núcleo/mordazas, observación ampliada, alivio proximal y reobservación de rutas. [ROBUSTEZ_V3.md](ROBUSTEZ_V3.md) detalla parámetros, cambios de modelo y límites. Las fuentes anteriores se conservan; los ensayos de `results/robust-development/` son desarrollo, no validación independiente. Están ejecutándose diez regresiones y diez controles en `results/operative-v3/`; los diez casos nuevos se ejecutarán con las mismas fuentes. La GUI A/P/R/K/P/S ya terminó por parada del operador antes del corte. El usuario ha fijado cinco fases para el objetivo de procedimiento; [FLUJO_OPERATORIO.md](FLUJO_OPERATORIO.md) registra requisitos, referencias y carencias físicas. No atribuir al ensayo aislado de corte control vascular, cierre del muñón ni extracción en bolsa. Las cifras siguientes siguen describiendo la última versión entregada.

## Situación actual

La versión integrada usa `src/adaptive_access.py`, `src/tracking_division.py` y la GUI `src/operative_ui.py`. Hay dos PSM clásicos dVRK, un fantoma híbrido masa-muelles, cámara virtual y división local de conexiones físicas. El acceso del planificador en −18° está corregido: orientación de muñeca, rutas laterales y contacto medido permiten completar ambos contactos y 2,5 s adicionales de mantenimiento. Ese caso también completa división y elevación conservando el agarre.

La división sigue una sección que se mueve. Tras un corte parcial apunta a un puente material autorizado que siga unido, en vez de al promedio de extremos ya separados. Solo puede eliminar los 40 enlaces de la sección autorizada, dentro de 3,5 mm; la punta debe estar a menos de 1,5 mm del objetivo local vigente. No hay fijaciones al robot ni teletransporte del tejido.

## Resultados de la versión integrada

| Grupo congelado | Resultado | Límite |
|---|---:|---|
| Acceso −18°, con 2,5 s extra | 1/1 | Ensayo conocido |
| División: nominal, invertido, −18°, +12° | 3/4 | +12° pierde exposición antes del corte; cero enlaces cortados |
| Seis situaciones nuevas, semilla 247813 | 1/6 | No se ajustó el controlador tras observarlas |
| Diez controles | 10/10 | Nueve sin corte y uno con parada tras primer paso, sin cambios posteriores |

Los seis casos nuevos fallan, respectivamente: compresión del agarre, deformación, falta de acción de exposición, éxito, pérdida de agarre y falta de acción de exposición. Las detenciones de positivos son tareas fallidas. El caso +12° es una regresión respecto al controlador de división anterior, que se conserva. No sumar porcentajes entre versiones. La nueva observabilidad mide caras de los labios y superficie vecina, no el antiguo objetivo del suelo; sus porcentajes no son comparables.

La cámara sigue la sección y hay telemetría de contactos nativos de la herramienta con el fantoma. Son aproximaciones de simulación, no fuerzas de tijeras calibradas. Los controles comprueban falta de autorizaciones, pinza abierta, ausencia de corte, zona incorrecta, oclusión, fuerza, dominio y paradas antes/después del primer paso. Una parada tras cortar conserva la topología alcanzada: no reconstruye ficticiamente el tejido.

La GUI OpenGL se probó con A/P/R/K/S: autorizar, pausar, reanudar, autorizar corte y parar. La prueba terminó antes de cortar y dejó ambas consignas y esfuerzo constantes, cero enlaces cortados y tubo conectado. No atribuirle una división completa. El vídeo de −18° sí ejecutó física completa en DIRECT con renderizado CPU y es más rápido que el cálculo real.

## Archivos y reproducción

- [Método, umbrales y límites](ACCESO_Y_CORTE_V2.md).
- [Animación de −18°](../results/operative-v2/demo.gif), [sección separada](../results/operative-v2/demo-division.png), [mediciones](../results/operative-v2/measurements.png).
- `results/operative-v2/`: manifiestos y resúmenes separados, informes y huellas; `scripts/verify_operative_v2.py` verifica evidencias guardadas.
- `iniciar.ps1` abre `operative_ui.py`: A movimientos, K división, P/R pausa/reanudar, S parada bloqueada, C/O vistas. `-Demo` autoriza automáticamente; `-Rapido` ejecuta DIRECT.
- `scripts/validate_operative_v2.py --group regression`, `--group new` y `--group controls` repiten física. Un lote con positivos fallidos devuelve 1; no ocultar esos fallos.
- `results/access-v2/` y `tracking-v2/` conservan pruebas de desarrollo y errores previos; no son validación independiente.

Usar `.venv/Scripts/python.exe`; dependencias fijadas en `requirements.txt`. Python 3.11.15, PyBullet 3.2.7, NumPy 2.2.6, Pillow 11.3.0. Análisis opcional en `.tools/analysis`, sin subir entornos ni cachés. El cálculo es más lento que tiempo real.

## Alcance

Investigación en simulación: tubo masa-muelles con núcleo macizo de agarre, parche elástico separado, dos Classic PSM y cámara virtual con estado perfecto. No es un Xi/da Vinci 5 ni una apendicectomía validada. Se mantiene la pinza original con envolvente virtual de corte; faltan tijeras y contacto blando calibrados, anatomía conectada, vasos, cierre del muñón, hemostasia, percepción desde imagen, ECM y puertos funcionales. El lecho coloreado es visual. Las alarmas son reactivas y las rutas muestreadas no garantizan ausencia continua de colisiones.

## Historial preservado

- División anterior `ad22ab7`: 2/4 geometrías y 5/5 controles; planificador separado 2/3 y 3/6 nuevos; mantenimiento 3/5 y 3/8 nuevos. Sus 41 informes y fuentes permanecen intactos, con `results/research-status.json` y `scripts/verify_research_state.py`.
- Bimanual inicial `fc09f8a`: 4/5 y 7/7 controles. [BIMANUAL.md](BIMANUAL.md).
- Precisión rígida v2: 100/100 nuevos y 20/20 regresiones por debajo de 2 mm, máximo de los cien inferior a 0,267 mm; cinco negativos correctos. Fuente y parámetros sin cambios, no se repitió física. [PRECISION_V2.md](PRECISION_V2.md).
- Fantoma de un brazo: 11/11 controles de referencia y 9/9 de exposición adaptable. [APENDICE_SINTETICO.md](APENDICE_SINTETICO.md).
- Modelo externo SurRoL Classic PSM fijado a `a903fa6de40b41e1cad12ddd2d4a6758ec78e817`; licencia y huellas conservadas en `assets/dvrk_psm/PROVENANCE.json`.

## Próximo paso exacto

1. Resolver agarre y exposición de los cinco fallos nuevos y la pérdida de exposición +12° sin relajar alarmas para elevar el porcentaje. Al usarlos para ajustar pasan a ser regresiones; congelar otro conjunto independiente.
2. Planificar reobservación de la sección durante el acceso y recuperación supervisada tras corte parcial. No reanudar automáticamente una parada bloqueada.
3. Definir anatomía y criterios con especialistas; validar contacto blando, instrumento y física de corte, estructuras conectadas y cierre antes de atribuir relevancia quirúrgica.
4. Incorporar incertidumbre y percepción desde cámara, ECM y puertos con trayectos válidos.

GitHub privado: [Bilzarbe/robot-pybullet-pick-place](https://github.com/Bilzarbe/robot-pybullet-pick-place), rama `main`. Controlador congelado en `624c1cb`; evidencias y documentación subidas en `4856ff9`, con igualdad del hash local y remoto verificada. El cierre posterior solo modifica documentación. Verificación final de 21 informes, GUI y grabación en `results/operative-v2/status.json`: integridad verdadera y todas las expectativas falsas por los seis positivos fallidos. Los lotes y la ventana han terminado. Para retomar: leer este estado, [PLAN.md](PLAN.md), [DECISIONES.md](DECISIONES.md), [ACCESO_Y_CORTE_V2.md](ACCESO_Y_CORTE_V2.md), comprobar git, resúmenes y huellas.
