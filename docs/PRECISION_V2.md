# Precisión v2: contacto y validación

## Cambio realizado

Se observó que el error aparecía al soltar un cubo que había girado durante el transporte. En un ensayo de diagnóstico, su inclinación pasó de aproximadamente 1 grado tras elevarlo a unos 35 grados tras transportarlo y 48 grados antes de soltar. El error previo a liberar era 0,27 mm y el error final 2,16 mm.

El modelo anterior tenía rozamiento lateral, pero no resistencia al giro en el contacto. Se añadieron `rollingFriction` y `spinningFriction` a las superficies del cubo y de ambas mordazas: valor nominal 0,0002 en PyBullet. Representan aproximadamente el efecto de una superficie de contacto finita. Son parámetros de simulación, sin calibración experimental.

Los parámetros permanecen fijos durante cada ensayo. No se pega el objeto al instrumento, no se cambia el rozamiento al abrir las mordazas y no se modifica la pose del cubo después de inicializarlo. Se mantiene la misma trayectoria de control y la compensación del desplazamiento del agarre de la versión anterior.

Por tanto, el resultado debe interpretarse como una corrección del modelo de contacto y una validación de su comportamiento. No demuestra una mejora medida de un dVRK físico ni de tejido humano.

## Criterios conservados

El éxito de la tarea sigue exigiendo agarre bilateral, elevación, objeto completamente dentro de la base, apoyo estable, liberación y ausencia de contactos no deseados en las geometrías comprobadas. La precisión sigue siendo un error horizontal final **estrictamente inferior a 2 mm**. No se han ampliado las tolerancias para conseguir un resultado positivo.

`--require-precision` hace que el programa devuelva fallo si cualquier ensayo positivo incumple ese criterio. El control negativo `--no-grip` debe seguir fallando al intentar recoger el cubo.

## Ensayos fijados antes de la validación final

| Lote | Ensayos | Semilla | Condiciones |
|---|---:|---:|---|
| Regresión | 20 | 42 | Las posiciones originales y material nominal |
| Validación independiente | 100 | 20261211 | Posiciones nuevas y condiciones aleatorias |
| Control negativo | 5 | 20261212 | Condiciones aleatorias y mordazas abiertas |

La validación independiente combina masa de 0,8 a 1,2 g, rozamiento lateral de 0,9 a 1,5, resistencia angular de 0,0001 a 0,0003, torque máximo de mordaza de 0,0008 a 0,0012 N·m y orientación inicial de −20 a 20 grados alrededor de la vertical. El tamaño del cubo permanece en 4 mm. Las posiciones conservan el área de trabajo documentada en `RESULTADOS.md`.

Cada informe incluye los valores reales de cada ensayo y el SHA-256 del archivo del controlador. El generador de condiciones usa una semilla separada para que no cambie la secuencia de posiciones al activar `--randomize`.

## Reproducir

Desde la carpeta del proyecto:

```powershell
.\.venv\Scripts\python.exe scripts\validate_precision.py
```

La suite guarda los informes y un resumen en `results/precision-v2/`. Exige que todos los ensayos positivos queden dentro de 2 mm y que ninguna recogida del control negativo se considere exitosa. Este requisito describe esta prueba finita; no garantiza éxito en cualquier situación.

## Resultado

La suite completa ha superado sus tres lotes. La tolerancia se mantuvo estrictamente por debajo de 2 mm.

| Lote | Resultado | Media del error | Máximo | Evidencia |
|---|---|---:|---:|---|
| Regresión original | 20/20 dentro de 2 mm | 0,172 mm | 0,192 mm | [Informe](../results/precision-v2/regression.json) |
| Casos independientes y variados | 100/100 dentro de 2 mm | 0,194 mm | 0,267 mm | [Informe](../results/precision-v2/holdout-randomized.json) |
| Control negativo | 0/5 recogidas, resultado esperado | No aplicable | No aplicable | [Informe](../results/precision-v2/negative-control.json) |

El percentil 95 del error en los cien casos nuevos fue 0,259 mm, redondeado hacia arriba. La inclinación del cubo tras el transporte se mantuvo en torno a un grado en los casos observados. El [resumen verificable](../results/precision-v2/summary.json) incluye las huellas de código y el resultado de cada lote.

También se ejecutó una [prueba GUI](../results/precision-v2/gui.json) en la Intel UHD 620, con error de 0,167 mm, y se guardó una [animación](../results/precision-v2/demo.gif) por CPU. La comprobación gráfica coincidió con parte del lote de CPU; sus tiempos no son un benchmark aislado ni permiten comparar rendimiento entre versiones.

Los máximos se redondean hacia arriba en esta tabla: los valores exactos están en los JSON. Son 120 colocaciones positivas dentro de 2 mm en total, bajo los rangos descritos; el resto de anatomías, materiales y condiciones permanece sin validar.

La siguiente capacidad relacionada con el objetivo quirúrgico se define en [la ruta de apendicectomía](RUTA_APENDICECTOMIA.md): exposición supervisada de un modelo sintético deformable.
