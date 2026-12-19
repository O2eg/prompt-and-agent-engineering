# 9. Interacciones entre los parámetros de decodificación {#9}

## 9.1 Cómo combinar filtros, penalizaciones y temperatura en llama.cpp {#91}

**Para esta práctica**, repasa cómo seleccionan los tokens [top-P](#23-top-p-nucleus-sampling) y [min-P](#24-min-p). Para el apartado 9.1 basta con una calculadora. Tras aplicar cada filtro, vuelve a normalizar las probabilidades. Divide la probabilidad de cada token que quede por la suma de las probabilidades de todos los que pasaron el filtro.

| Combinación | Qué ocurre en la cadena estándar de llama.cpp |
| --- | --- |
| `temperature=0` y `top_k=1` | Top-K deja un solo candidato en su etapa. Con temperatura cero, la elección del candidato con mayor puntuación se hace más tarde, después de los filtros intermedios. |
| Decodificación voraz con [GBNF](#4-grammar-gbnf) | Se elige el token con mayor puntuación entre los que permite la gramática. |
| `top_k` y `top_p` | El primero limita el número de candidatos. El segundo conserva los primeros de la lista ordenada por probabilidad hasta alcanzar la probabilidad acumulada deseada. |
| `top_k=1` y `repeat_penalty` | Aplicar la penalización antes de top-K puede cambiar qué token queda primero. |
| [Mirostat](#72-mirostat) con top-K o top-P | La rama de Mirostat omite la cadena estándar de muestreo. |
| Mirostat y gramáticas | La gramática sigue determinando qué tokens se permiten. |
| `top_p` y `min_p` | En el orden estándar top-P → min-P, se conserva todo token que pasaría cada uno de los filtros por separado. |
| Penalizaciones y JSON | Las penalizaciones pueden cambiar la preferencia entre los tokens permitidos, incluidos los que delimitan la estructura del JSON. |

**Cuando dos métodos eligen ganadores distintos.** Supongamos que `A`, `B`, `C` y `D` tienen probabilidades de ½, ¼, ⅛ y ⅛. Activa el muestreo localmente típico con `typical_p = 0.2` y deja como único filtro adicional top-K. Permite que los filtros conserven un solo candidato. El muestreo típico empieza por el token cuya información está más cerca de la media. Para `A`, `B`, `C` y `D`, la información (−log₂ p) es de 1, 2, 3 y 3 bits, respectivamente. La media ponderada por las probabilidades es de 1.75 bits. El candidato más cercano es `B`, con 2 bits (véase el cálculo en el apéndice A, apartado 2.5).

- Con `top_k = 1`, solo `A` llega al paso de muestreo típico, así que se elige `A`.
- Con `top_k = 4`, los cuatro tokens llegan al paso de muestreo típico. La probabilidad de `B` es 0.25 y ya supera el umbral de 0.2. Solo queda `B`. Con `temperature = 0`, el decodificador elige `B`.

Ambas ejecuciones utilizan el mismo orden de operaciones. Si se desactiva el muestreo típico, ambos ajustes en este ejemplo darán el resultado `A`.

**Cuatro tokens y dos órdenes de aplicación de los filtros.** Supongamos que `A`, `B`, `C` y `D` tienen probabilidades de 0.50, 0.30, 0.15 y 0.05, respectivamente. Fija [top-P](#23-top-p-nucleus-sampling) en 0.60 y [min-P](#24-min-p) en 0.40. Desactiva las demás transformaciones y fija en uno el número mínimo de tokens que se deben conservar.

| Filtro aplicado por separado | Cómo se aplica el umbral | Tokens que se conservan |
| --- | --- | --- |
| Solo top-P | La probabilidad de `A` es 0.50. Al sumar la de `B` llegamos a 0.80, que supera el umbral de 0.60. | `A`, `B` |
| Solo min-P | El umbral es 0.40 × 0.50 = 0.20. Las probabilidades de `C` y `D` están por debajo de ese valor. | `A`, `B` |

En este ejemplo, cada filtro por separado conserva solo `A` y `B`. Sus probabilidades originales suman `0.50 + 0.30 = 0.80`. Para que vuelvan a sumar 1, dividimos cada una entre 0.80. Obtenemos `P(A) = 0.625` y `P(B) = 0.375`. ¿Qué filtro aplicamos a continuación?

!!! analogy "Analogía cotidiana"
    Supongamos que cuatro platos reciben 50, 30, 15 y 5 votos respectivamente. Eliminemos los dos últimos platos y sus votos. El plato líder ahora cuenta con 50 de los 80 votos restantes, lo cual es suficiente para superar el umbral del 60 %.

En la [cadena de muestreo estándar llama.cpp](#12-sampler-chain), min-P sigue a top-P. Su umbral es `0.40 × 0.625 = 0.25`. Si se invierte el orden, top-P funciona en segundo lugar, con un umbral de 0.60.

```{.text .ascii-diagram role="img" aria-label="Al partir de A, B, C y D, cualquiera de los dos filtros deja A y B. Si se aplica top-P primero, B supera el umbral de min-P porque 0.375 es mayor que 0.25. Si se aplica min-P primero, A alcanza por sí solo el umbral de top-P porque 0.625 supera 0.60."}
                  A, B, C, D
                 /          \
          top-P = 0.60      min-P = 0.40
               |                  |
              A, B               A, B
               |                  |
          min-P = 0.40      top-P = 0.60
          B supera el umbral  Basta con A
          0.375 >= 0.25     0.625 >= 0.60
               |                  |
               v                  v
              A, B                A
```

¿Por qué al invertir el orden de los filtros cambia el resultado para `B`? Al normalizar, la razón entre la probabilidad de `B` y la de `A` se mantiene en `0.30 / 0.50 = 0.375 / 0.625 = 0.60`. Por eso min-P conserva `B` en ambos casos. En cambio, top-P usa la probabilidad acumulada. Al quitar `C` y `D` y volver a normalizar, la probabilidad de `A` ya alcanza el umbral por sí sola.

## 9.2 Cómo medir el efecto de los parámetros de decodificación en las respuestas {#92}

| Cambio | Efecto inmediato | Qué medir en la tarea real |
| --- | --- | --- |
| Reducir la temperatura sin llegar a cero | Si los candidatos y sus puntuaciones se mantienen fijos, aumenta la probabilidad del token que encabeza la lista, salvo que todos estén empatados. | Exactitud y variedad de las respuestas |
| Bajar top-K o top-P | Si el nuevo límite excluye candidatos, quedan menos opciones. | Si desaparecen opciones necesarias para la tarea |
| Subir min-P | Aumenta el umbral en relación con la probabilidad del token más probable. | Proporción de pasos con un único candidato |
| Añadir una penalización por repetición | Cambian las puntuaciones de los tokens que ya han aparecido. | Si se reducen las repeticiones indeseadas y se conservan los campos obligatorios |

Evalúa la coherencia, la veracidad y la proporción de etiquetas correctas en las respuestas generadas. Conocer el valor de un solo parámetro no basta para predecir esos resultados.

---
