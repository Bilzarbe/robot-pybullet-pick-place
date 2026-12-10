# Diario del proyecto

## 9 de diciembre de 2026

- Se concretó el primer alcance: pinza virtual que recoge y coloca un objeto rígido.
- Se revisó el ordenador y se eligió PyBullet por sus menores necesidades de hardware.
- Se instaló Python 3.11 dentro de la carpeta de proyecto y se creó `.venv`.
- Se compiló e instaló PyBullet 3.2.7, necesario por no ofrecer su distribución actual un paquete de Windows listo para instalar. Preparación aproximada: 12 minutos.
- Se programaron la pinza URDF, la secuencia de control, el registro de métricas y el control negativo.
- Se comprobó el acceso a la cuenta `Bilzarbe` de GitHub, sin guardar ni mostrar credenciales.
- Se corrigió la carga de URDF bajo rutas con «ñ» usando una ruta relativa ASCII.
- La pinza cartesiana completó 20/20 ensayos y tres controles negativos fallaron correctamente. Se verificó el motor OpenGL Intel y se guardó una animación por CPU.
- Se creó el repositorio privado `https://github.com/Bilzarbe/robot-pybullet-pick-place`.
- El usuario pidió centrarlo en da Vinci. Se localizaron los modelos abiertos de Johns Hopkins y SurRoL, y se descargaron 20 archivos de este último (1,11 MB), con licencia y versión fija.
- Se incorporó el PSM del dVRK, su cinemática inversa y el mecanismo de centro remoto de movimiento. Se conservaron los originales y se guardaron huellas de los archivos.
- Se adaptó la tarea a un cubo de 4 mm y 1 g. Se compensó el desplazamiento del agarre y se ajustó la liberación utilizando la parte inferior real del cubo, que puede estar girado.
- Lote dVRK final: 20/20 dentro de la base y estables; 9/20 con precisión inferior a 2 mm; error medio 1,56 mm y máximo 2,95 mm. Los tres controles negativos fallaron correctamente.
- Se verificó la ejecución de la escena dVRK en GUI con Intel UHD 620: ciclo de 9,8 segundos simulados en 15,15 segundos reales tras preparar la escena.
- Se actualizaron estado, plan, decisiones, resultados y guía para retomar el trabajo.
- Se subió la versión `42a3d3b` a `main` y se verificó el mismo hash en GitHub. Se volvió a comprobar que el repositorio era privado.
- Se añadieron reglas para preservar los bytes originales de los modelos externos al clonar en Windows, manteniendo válidas sus huellas de procedencia.

### Mejora de precisión v2 y orientación a apendicectomía

- El usuario pidió precisión consistente inferior a 2 mm y recordó que el objetivo es una apendicectomía.
- Se diagnosticó giro del cubo durante el transporte y al depositarlo. Se añadieron parámetros constantes de resistencia al giro en las superficies de contacto, sin fijar el objeto al robot ni cambiar la trayectoria o las tolerancias.
- Se añadieron condiciones aleatorias reproducibles, registro de inclinación y desplazamiento al soltar, huella del código y comprobación estricta mediante `--require-precision`.
- Se fijó la suite antes de evaluar: 20 regresiones, 100 casos nuevos variados y cinco controles negativos. Resultado: 120/120 positivos dentro de 2 mm y 0/5 recogidas en los negativos. Máximo de los cien casos nuevos: 0,26618 mm aproximadamente.
- Se verificó la GUI mejorada con Intel UHD 620 y se guardó una animación en `results/precision-v2/demo.gif`. El usuario preguntó por los vídeos y se le facilitaron los enlaces locales a los GIF.
- Se creó `RUTA_APENDICECTOMIA.md`, con exposición supervisada de un apéndice sintético como próximo hito y recursos de tejido deformable y percepción identificados. No se ha implementado anatomía ni descargado ningún conjunto de vídeos clínicos.
- Se subió la mejora v2 a `main`, commit `ddd9485`, y se verificó igualdad del hash local y remoto. Se actualizaron el estado y la guía de acceso a las animaciones.

### Fantoma deformable y exposición adaptable

- El usuario autorizó iniciar exposición con un apéndice sintético, medidas de fuerza, deformación y visibilidad y parada supervisada. Después pidió realismo de plataforma y adaptación a situaciones diferentes.
- Se programó una superficie de 88 nodos y 444 muelles, ciego esquemático, región objetivo y volumen protegido. El agarre directo de partículas falló; se incorporó un núcleo distal macizo unido por muelles. No hay uniones del fantoma al robot.
- Se verificaron once casos de referencia, incluyendo límites de fuerza, compresión, extensión, zona protegida, pérdida de agarre inicial y autorización. Se subió esa referencia en `10c9bcd`.
- Se implementó control por realimentación geométrica, sin un destino fijo de retracción. La primera suite falló en dos geometrías giradas. Se preservaron esos informes y se corrigieron orientación del agarre y estabilización de la exposición.
- Se validaron nueve casos: cuatro geometrías de regresión, dos nuevas y tres controles de parada o abstención. Todos pasaron. Las seis exposiciones mantuvieron 96–100 % de visibilidad geométrica y utilizaron de tres a nueve acciones; el obstáculo invertido produjo una primera acción lateral de signo opuesto.
- Escape interrumpió el uso de ventanas y el usuario autorizó reanudarlo. Se detectó que los atajos internos de Bullet interceptaban S y se creó la interfaz soportada que los desactiva. La prueba GUI posterior registró `operator_stop`, consignas constantes y 0,187 mm de desplazamiento residual aproximadamente.
- Se generaron un GIF con cámara de medida, imagen final y gráfica de fuerza, extensión y visibilidad. Se comprobó también que la regresión rígida conserva un caso positivo y el negativo sin agarre.
- Se documentaron las cuatro funciones de referencia Xi, el único PSM activo, los instrumentos por desarrollar y las limitaciones de generalización. La física sigue sin calibración clínica ni percepción desde imagen.
- Se subió el controlador adaptable, la interfaz, los informes y los medios en `a37dd5e`. Se verificó el mismo hash local y remoto en `main`; este cierre solo actualiza documentación.

### Coordinación de dos PSM y cámara virtual

- El usuario pidió un segundo brazo, diversas situaciones y mayor similitud con una operación. Se añadió otro PSM completo con entrada opuesta y centro remoto separado; el primero conserva el agarre y el segundo hace contacto romo y retirada sobre un parche elástico separado.
- Se detectaron y conservaron fallos de desarrollo: interferencia del parche con el agarre, soporte no aplicado en algunos intervalos de asentamiento y oclusión del contexto con vista fija. Se corrigieron sin unir el fantoma al robot ni sobrescribir poses durante la tarea.
- Se incorporaron fuerza y desplazamiento del parche, guardas entre brazos, contactos no permitidos, deriva de centros remotos y pérdida de agarre/exposición. La cámara virtual selecciona otro encuadre si falta contexto; no se implementó brazo ECM.
- Pasaron tres geometrías de regresión y siete controles de supervisión. Se iniciaron dos geometrías nuevas tras fijar el controlador. Los informes distinguen tarea completada de parada o espera correctas.
- En GUI nativa Intel UHD 620 se pulsaron P, R y S; se registraron pausa, reanudación y parada durante el trabajo del segundo brazo. Las consignas de ambos se mantuvieron constantes tras parar; la segunda punta tuvo unos 0,018 mm de deriva residual. Se cerró la ventana al terminar el informe.
- La primera grabación estéreo detectó un formato plano de píxeles que la conversión a imagen no aceptaba; los ensayos físicos sin grabación no usan esa conversión. Se conserva el código exacto de las pruebas en `results/bimanual/provenance/validated-source.py.txt` para verificar por separado cualquier corrección exclusivamente de renderizado.
- Terminó la pareja nueva: +18 grados pasó; −18 grados perdió el agarre antes del primer contacto y paró ambos brazos. Balance: 4/5 tareas y 7/7 controles. Se preserva el fallo independiente sin ajustar el controlador a su resultado; el resumen mantiene `all_passed: false`.
- Se corrigió exclusivamente la conversión del búfer en `stereo_image`. La demostración completa con grabación pasó con la fuente actual y generó GIF, imagen final y parejas estéreo. Se revisaron las imágenes y la gráfica de cinco paneles. `summarize_bimanual.py` comprobó informes, huellas, la diferencia exacta de renderizado y la prueba GUI; el código de control y la física son idénticos a los de las doce pruebas.
