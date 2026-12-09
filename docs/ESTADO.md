# Estado del proyecto

Actualizado: 9 de diciembre de 2026, Europe/Madrid.

## Objetivo y alcance autorizado

El usuario quiere empezar un proyecto de automatización del da Vinci con una tarea sencilla en simulación: recoger y colocar un objeto. Ha autorizado instalar el entorno local, probarlo en su ordenador, crear un repositorio en GitHub y organizar documentación que permita continuar sin releer el chat. Después de la primera pinza simplificada, pidió expresamente orientarlo al da Vinci; el modelo principal se cambió al PSM del dVRK clásico procedente de SurRoL.

La motivación a largo plazo es investigar automatización quirúrgica. La fase actual no representa una apendicectomía ni permite actuar sobre un robot físico o pacientes.

## Situación actual

**Primer prototipo dVRK operativo.** Python 3.11.15 está instalado en `.tools/python`, con entorno `.venv`, PyBullet 3.2.7 y Pillow 11.3.0. La compilación terminó correctamente. Se verificaron la física en CPU, la ventana nativa OpenGL con la gráfica Intel y el agarre por contacto sin uniones artificiales al objeto.

GitHub: [Bilzarbe/robot-pybullet-pick-place](https://github.com/Bilzarbe/robot-pybullet-pick-place), privado y vinculado como `origin`. Código, modelo, resultados y documentación subidos a `main`. Primera versión comprobada: `42a3d3b`; se verificó que el commit remoto coincidía con el local y que el repositorio seguía privado. Los commits posteriores de documentación no cambian la física de esa versión.

Carpeta local: `C:\Users\Beñat\OneDrive\Documentos\ChatGPT\Beñat Proyecto Robot`. La escena principal es `src/dvrk_pick_place.py`. El comando de arranque está en `README.md`; `iniciar.ps1` ya apunta al dVRK. La pinza cartesiana anterior se conserva como referencia en `src/pick_place.py`.

## Equipo revisado

Windows 11 Pro, Intel Core i5-8265U de cuatro núcleos y ocho hilos, aproximadamente 8 GB de RAM y gráfica integrada Intel UHD 620. En la revisión inicial había 17,2 GB libres en C:. No hay GPU NVIDIA dedicada. Se descarta Isaac Sim para esta fase y se prueba PyBullet con una escena pequeña.

## Resultado comprobado y evidencias

- dVRK PSM a escala 1:1, cubo de 4 mm y 1 g y base de destino de 18 mm.
- **20/20 tareas completadas:** objeto elevado por las mordazas, transportado, apoyado, totalmente dentro de la base y liberado de forma estable.
- **9/20 con error inferior a 2 mm.** Error medio de 1,56 mm y máximo de 2,95 mm. La precisión consistente de 2 mm sigue pendiente.
- **0/3 recogidas con las mordazas abiertas:** control negativo correcto.
- GUI con Intel UHD 620: tarea completada; 9,8 segundos simulados en 15,15 segundos reales después de preparar la escena. El modo gráfico es más lento que tiempo real en esta prueba.
- Lote sin ventana: 196 segundos simulados en 34,93 segundos reales.

Evidencias y condiciones completas: [RESULTADOS.md](RESULTADOS.md), `results/dvrk-benchmark.json`, `results/dvrk-negative-control.json` y `results/dvrk-gui.json`. La animación por CPU está en `results/dvrk-demo.gif`, con vista general del brazo en `results/dvrk-model.png`.

Modelo externo: `assets/dvrk_psm/`, SurRoL commit `a903fa6de40b41e1cad12ddd2d4a6758ec78e817`. Incluye licencia y SHA-256. No corresponde a un Xi ni a un da Vinci 5. No incluye todo el carro y la consola. Sus propiedades físicas no están calibradas frente a hardware.

## Próximo paso exacto

1. Para la siguiente mejora funcional, investigar el desplazamiento del cubo al abrir las mordazas. Registrar posición, orientación y contactos inmediatamente antes y después de soltar. El JSON ya registra el error justo antes de liberar y el final.
2. Mantener el criterio de 2 mm como meta de precisión separada del éxito básico dentro de la base. No presentar el 20/20 como precisión resuelta.
3. Después de cambiar el controlador, probar una semilla nueva y más variaciones de objeto para comprobar que la mejora se mantiene fuera de los casos usados para ajustar.

No se necesita información adicional del usuario para retomar la mejora. Si más adelante quiere un Xi, Si o da Vinci 5 concreto, habrá que fijar ese modelo y comprobar sus datos; el dVRK clásico es la elección de esta fase.

## Cómo continuar en otra sesión

Leer este documento y `PLAN.md`, comprobar `git status` y consultar los JSON de resultados. Usar los comandos de `README.md`. Al terminar cada avance, actualizar este estado, el plan y el diario. No depender de recuerdos de la conversación.
