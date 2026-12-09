# Cómo retomar este proyecto

1. Leer `docs/ESTADO.md`, `docs/PLAN.md` y `docs/DECISIONES.md` antes de trabajar.
2. Consultar `git status` y los informes de `results/` para distinguir trabajo pendiente de resultados comprobados.
3. Usar `.venv/Scripts/python.exe`. La escena principal es `src/dvrk_pick_place.py`; `pick_place.py` es solo la referencia cartesiana previa. Mantener dependencias fijadas en `requirements.txt`.
4. Después de cada avance, actualizar ESTADO (situación, resultados, bloqueos y próximo paso), PLAN y el registro en `docs/DIARIO.md`.
5. No afirmar que una escena se ha probado por verla en una imagen: ejecutar la física y comprobar el informe JSON. Distinguir DIRECT, renderizado CPU y GUI OpenGL.
6. El objeto debe sostenerse por contactos y fricción. No fijarlo al robot ni teletransportarlo durante el ensayo.
7. El alcance es un prototipo de manipulación en simulación. No hay robot físico, paciente, tejido ni validación quirúrgica.
8. No subir entornos, cachés, credenciales ni datos personales de la máquina. Publicar solo código y documentación del proyecto. El repositorio remoto se mantiene privado salvo instrucción del usuario.
9. Antes de guardar una versión que modifique el controlador o la física, ejecutar un lote positivo y el control negativo con `--no-grip`; actualizar las evidencias. No repetir pruebas por cambios solo de documentación.
10. Mantener separados éxito de tarea (objeto entero dentro de la base, estable y liberado) y precisión inferior a 2 mm. No presentar el 20/20 de la tarea como 20/20 de precisión.
11. Los modelos externos están fijados por commit en `assets/dvrk_psm/PROVENANCE.json`. Preservar licencia y atribución. No presentar este dVRK PSM como un Xi o da Vinci 5.
12. La validación de precisión v2 se reproduce con `scripts/validate_precision.py`; comprobar que hay tres lotes completos y que sus huellas coinciden con el controlador. `--summarize-only` verifica informes guardados sin repetir la física. Los cambios de parámetros del contacto no equivalen a precisión medida en hardware.
13. El objetivo a largo plazo es la apendicectomía. Leer `docs/RUTA_APENDICECTOMIA.md` antes de proponer nuevas tareas. Tras cerrar la prueba rígida, priorizar exposición supervisada de un modelo anatómico deformable y sus métricas de fuerza, deformación y visibilidad.
