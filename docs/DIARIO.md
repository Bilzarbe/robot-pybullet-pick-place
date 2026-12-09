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
