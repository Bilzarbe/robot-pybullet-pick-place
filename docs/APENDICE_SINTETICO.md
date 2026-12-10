# Apéndice sintético: exposición y supervisión

Este documento describe la referencia de exposición de un brazo. La ampliación del 10 de diciembre con dos instrumentos y división física de enlaces está en [COORDINACION_Y_DIVISION.md](COORDINACION_Y_DIVISION.md).

## Qué está implementado

Una escena de ingeniería contiene un ciego esquemático, un cuerpo tubular deformable, una región objetivo verde y un volumen protegido rojo. Un PSM clásico del dVRK sujeta el extremo del fantoma y lo tracciona para descubrir el objetivo. La geometría no está validada anatómicamente y el ensayo no representa una apendicectomía completa.

El cuerpo deformable utiliza 88 nodos, 444 muelles y una superficie continua de 160 triángulos. Ocho nodos proximales permanecen fijos a la base; ochenta son dinámicos. Un núcleo distal macizo de 4 mm sirve de superficie de agarre y transmite la tracción a los nodos mediante ocho muelles. Las mordazas sujetan ese núcleo por contacto y fricción, sin restricciones que lo unan al robot. Esta aproximación híbrida permite empezar a medir exposición y deformación, pero no valida el agarre de tejido blando con mordazas reales.

La superficie tubular mide 30 mm de longitud y 5 mm de diámetro geométrico. Sus partículas tienen radio de contacto de 1 mm. La masa dinámica del cuerpo es 1 g y la del núcleo distal 0,2 g. No hay presión interna, rotura, corte, sangrado ni autocolisión del tejido. La referencia de deformación se toma tras 0,3 segundos simulados de relajación inicial.

## Medidas

| Medida | Definición | Limitación |
|---|---|---|
| Resultante de contacto, N (proxy de tracción) | Norma de la suma vectorial de fuerzas normales y de rozamiento de los contactos del fantoma con el instrumento | Incluye el cierre y la inercia; no es una medición aislada de tensión del tejido ni un sensor calibrado |
| Compresión de agarre, N | Suma de magnitudes normales en esos contactos | Incluye contactos de ambas mordazas; no es presión ni daño del tejido |
| Extensión axial, % | Máxima extensión positiva de un muelle longitudinal respecto a la referencia inicial | No es una medida de lesión ni una deformación volumétrica validada |
| Desplazamiento, mm | Máximo desplazamiento de los nodos desde la referencia | Incluye flexión y traslación |
| Visibilidad, % | 25 rayos desde una cámara fija a la región objetivo, contra la superficie deformada y los obstáculos con colisión activa | Verdad geométrica del simulador; todavía no hay reconocimiento desde imagen |

Las fuerzas, la deformación y los límites se comprueban cada paso físico de 1 ms simulado. Las series guardadas y la visibilidad se muestrean cada 50 ms simulados. El éxito requiere agarre bilateral y al menos un 80 % de visibilidad durante los 0,5 segundos finales de mantenimiento, además de respetar los límites nominales del ensayo.

Los límites nominales de prueba son 0,25 N de tracción, 0,8 N de suma normal de contacto y 65 % de extensión axial. Son elecciones de ingeniería para este fantoma y **no valores seguros para tejido humano**. Las alarmas reaccionan a un umbral sobrepasado: no constituyen una barrera que garantice que la fuerza jamás lo exceda.

## Autorización, pausa y parada

Al ejecutar la escena gráfica, espera autorización. Con la ventana del simulador enfocada:

- **A:** autorizar el inicio.
- **P:** pausar la trayectoria y mantener las consignas.
- **R:** continuar una pausa.
- **S:** parada bloqueada, sin reanudación automática.

Cerrar la ventana termina el simulador; esa acción se distingue de una parada supervisada y se registra como `GUI_CLOSED` cuando el motor permite detectarlo. Se utiliza S como tecla de parada soportada.

La parada congela las consignas del instrumento y mantiene el agarre; la física del fantoma continúa. No es una congelación de la escena ni una retirada automática del instrumento. Para un nuevo ensayo hay que reiniciar el programa. Los JSON registran el motivo, los eventos y el desplazamiento residual de la punta.

`--auto-authorize` permite las pruebas automáticas y se registra como autorización de test. Las paradas inyectadas por un guion se distinguen de una pulsación real del operador. El período de 1 ms se refiere al tiempo simulado: en este portátil el cálculo es más lento que tiempo real y no se garantiza una latencia equivalente de teclado en tiempo real.

La interfaz `interactive_exposure.py` desactiva los atajos internos de Bullet para que las teclas lleguen al supervisor. Se verificó S mediante entrada de teclado en la ventana nativa: `operator_stop`, sin nuevas consignas y desplazamiento residual de aproximadamente 0,187 mm. Informe: [operator-keyboard-gui.json](../results/appendix-adaptive/operator-keyboard-gui.json).

También detiene la tarea el exceso de tracción, compresión o extensión, la entrada en contacto con el volumen protegido, el contacto del instrumento con la mesa y la pérdida persistente de agarre. La parada queda bloqueada y no acepta una orden de reanudar.

## Referencia programada y control adaptable

`src/synthetic_appendix.py` conserva una trayectoria de referencia para validar el modelo y los controles. Su suite ha pasado once comprobaciones: tres exposiciones, pausa y reanudación, parada del operador, exceso de tracción, compresión, extensión, contacto protegido, mordazas abiertas y ausencia de autorización. Informes: [results/appendix/summary.json](../results/appendix/summary.json).

`src/adaptive_exposure.py` añade un controlador que observa geometría, visibilidad, contactos y deformación del simulador. Predice acciones cortas, descarta las que intersectan la zona protegida o exceden el límite previsto, ejecuta una acción y vuelve a medir. Orienta las mordazas con el núcleo y comprueba visibilidad estable antes del mantenimiento. No usa el destino fijo de la referencia. Su suite ampliada pasó 9/9: seis exposiciones y tres controles. Véase [GENERALIZACION_Y_PLATAFORMA.md](GENERALIZACION_Y_PLATAFORMA.md).

| Caso de exposición | Acciones | Visibilidad mínima durante mantenimiento | Tracción máxima | Extensión axial máxima |
|---|---:|---:|---:|---:|
| Nominal | 3 | 100 % | 0,0504 N | 23,7 % |
| Obstáculo invertido | 8 | 96 % | 0,0504 N | 23,7 % |
| Giro +30 grados | 9 | 100 % | 0,0413 N | 32,0 % |
| Giro −25 grados | 8 | 100 % | 0,0499 N | 25,1 % |
| Caso nuevo +12 grados | 4 | 100 % | 0,0418 N | 35,5 % |
| Caso nuevo −33 grados | 6 | 100 % | 0,0311 N | 26,0 % |

Los tres controles adaptables pasaron: parada por orden, ausencia de agarre y geometría fuera del dominio. En estos casos detenerse es el resultado esperado, no una exposición exitosa. Los valores exactos y sus condiciones están en [summary.json](../results/appendix-adaptive/summary.json). [Animación](../results/appendix-adaptive/demo.gif) y [gráfica de medidas](../results/appendix-adaptive/measurements.png).

## Reproducir

Escena adaptable gráfica con autorización manual:

```powershell
.\.venv\Scripts\python.exe src\interactive_exposure.py --output results\appendix-adaptive\manual.json
```

Demostración automática y grabación GIF:

```powershell
.\.venv\Scripts\python.exe src\adaptive_exposure.py --auto-authorize --record results\appendix-adaptive\manual.gif --output results\appendix-adaptive\manual.json
```

Suites de referencia y adaptación:

```powershell
.\.venv\Scripts\python.exe scripts\validate_appendix.py
.\.venv\Scripts\python.exe scripts\validate_adaptive_exposure.py
```

## Rendimiento y límites pendientes

El tejido se calcula en CPU. El ensayo piloto de referencia necesitó alrededor de 89 segundos reales para 3,95 segundos simulados; los tiempos varían con la carga del portátil. Las animaciones se reproducen con el tiempo simulado, por lo que su fluidez no demuestra ejecución en tiempo real.

Queda sustituir el núcleo macizo por un contacto blando validado, calibrar el material, aumentar la resolución y comprobar la sensibilidad numérica. La cámara aporta geometría exacta; faltan percepción desde imagen e incertidumbre. La referencia descrita aquí conserva un PSM; la nueva [escena bimanual](BIMANUAL.md) añade otro PSM y un parche elástico separado para contacto romo. Las cuatro funciones Xi siguen sin estar implementadas íntegramente.
