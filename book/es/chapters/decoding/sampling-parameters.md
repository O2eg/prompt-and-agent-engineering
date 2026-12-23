# 2. Parámetros principales de muestreo {#2-sampling}

## 2.1 El papel de la temperatura en la selección de tokens {#21-temperature}

| Parámetro | Tipo | Rango | Efecto |
| --- | --- | --- | --- |
| `temperature` | float | 0.0 – 2.0+ | Ajusta la escala de los [logits](#logits){.term-link} antes de elegir el token. |

!!! use-cases "Cuándo te será útil"
    - Generar varios titulares para un artículo y comparar la variedad de expresiones.
    - Medir con qué frecuencia cambia la etiqueta al volver a clasificar una misma reseña.

### Cómo modifica la temperatura los logits {#_2}

Para una temperatura positiva `T`, el decodificador divide el logit de cada token por `T` antes de calcular las probabilidades. En la fórmula, `logits[i]` representa la puntuación del token en el índice `i`, y `temperature` es el valor de `T`.

```
logits[i] = logits[i] / temperature
```

Por ejemplo, cuando T = 0.5, los tokens 3 y 2 se transformarán en 6 y 4 respectivamente. La diferencia entre las puntuaciones aumenta de 1 a 2. Cuanto menor sea la temperatura positiva, mayor será la ventaja para los tokens con las puntuaciones más altas. Aquí estamos comparando el mismo conjunto de candidatos. Cuando T = 0, llama.cpp utiliza una selección voraz. Cuando T > 1, la distribución se vuelve más uniforme en comparación con cuando T = 1.

### Cómo afecta la temperatura a las probabilidades de los tokens {#_3}

| Temperatura | Efecto si los logits y el conjunto de candidatos se mantienen fijos |
| --- | --- |
| 0 en el modo estándar de llama.cpp | Decodificación voraz. Se elige el token con mayor puntuación. |
| Entre 0 y 1, exclusivamente. | Los tokens que lideran ganan probabilidad. |
| 1 | La temperatura mantiene las relaciones originales de probabilidades. |
| Más de 1 | Las diferencias se reducen. |

El valor de la temperatura para la clasificación, la traducción o el diálogo gratuito se determina basándose en ejemplos del problema. Cambiar la temperatura cuando solo existe un token válido es algo inútil.

## 2.2 Top-K - filtro por posición en la clasificación {#22-top-k}

| Parámetro | Tipo | Valor por defecto | Cómo desactivarlo |
| --- | --- | --- | --- |
| `top_k` | int | 40 | 0 o -1 |

Si k es positivo, el filtro Top-K conserva como máximo los k tokens con mayor puntuación entre los candidatos disponibles. Los que se descartaron en etapas anteriores quedan fuera.

| top_k | Comportamiento |
| --- | --- |
| 1 | Solo queda el token con mayor puntuación en la etapa Top-K. Si en su lugar usas `temperature = 0`, la [selección voraz](#greedy-sampling){.term-link} se hace más tarde y los filtros intermedios pueden [cambiar el resultado](#91). |
| 10–40 | [Muestreo](#sampling){.term-link} con un número moderado de candidatos |
| 100+ | Se conservan como máximo K candidatos. Cuánto limita esto la selección depende del vocabulario y de la distribución de probabilidad. |
| 0 | Desactivado |

> **Nota.** Top-K no tiene en cuenta la forma de la distribución. Con el mismo valor de k puedes conservar casi toda la masa de probabilidad si se concentra en unos pocos tokens, o solo una pequeña parte si está muy repartida. Compara el resultado con [Min-P](#24-min-p){.term-link} o [Top-P](#23-top-p-nucleus-sampling){.term-link}.

---

## 2.3 Top-P - filtro por probabilidad acumulada (muestreo de núcleo) {#23-top-p-nucleus-sampling}

| Parámetro | Tipo | Valor por defecto | Cómo desactivarlo |
| --- | --- | --- | --- |
| `top_p` | float (0–1) | 0.95 | 1.0 |

Para aplicar el método top-P, ordena los tokens en orden descendente según la probabilidad. Comenzando desde el topo, añade las probabilidades hasta que el total acumulado alcance o supere el valor `p`. **Guarda el token que lleva el total al umbral o más allá**, junto con todos los tokens que vienen antes de él. Descarta los demás.

Supongamos que tres tokens tienen probabilidades de 0.6, 0.3 y 0.1, respectivamente. Con `top_p = 0.8`, el token con la mayor probabilidad no alcanza el umbral necesario. Al agregar el segundo token, la probabilidad total es `0.6 + 0.3 = 0.9`. Se mantienen ambos tokens, aunque su probabilidad combinada excede 0.8. Podemos descartar el tercer token.

| top_p | Efecto |
| --- | --- |
| 1.0 | Top-P mantiene el conjunto actual intacto. |
| 0.9–0.95 | Se conservan suficientes tokens para alcanzar el 90–95 % de la probabilidad total, según el umbral elegido. |
| 0.5–0.8 | Salida limitada |
| &lt;0.5 | Filtrado agresivo |

### Cómo limitan top-P y top-K el conjunto de candidatos {#top-p-vs-top-k}

Si top_p = 0.9 y el token más probable tiene una probabilidad de 0.95, él solo alcanza el umbral. Con una distribución uniforme harán falta más tokens. Aquí suponemos que se permite conservar un único token. Con top-K y un valor positivo de K se conservan como máximo K candidatos.

!!! analogy "Analogía cotidiana"
    Imagina que ordenas a los candidatos por número de votos. Puedes elegir a los cinco primeros o ir añadiéndolos por orden hasta que juntos sumen al menos el 90 % de los votos. En el segundo caso, no sabes de antemano cuántos saldrán elegidos.

---

## 2.4 Min-P - filtro en función del token más probable {#24-min-p}

| Parámetro | Tipo | Valor por defecto | Cómo desactivarlo |
| --- | --- | --- | --- |
| `min_p` | float (0–1) | 0.05 | 0.0 |

Min-P toma los candidatos que han pasado los filtros anteriores. Multiplica la probabilidad más alta de ese conjunto por `min_p` y conserva los tokens cuya probabilidad sea igual o superior al resultado.

!!! misconception "Error frecuente"
    «Con `min_p = 0.1` el decodificador descarta todos los tokens con menos de un 10 % de probabilidad».

    El umbral depende del líder. Si su probabilidad es 0,6, el mínimo es `0,1 × 0,6 = 0,06`. Un candidato con 0,08 pasa el filtro.

### Cómo calcular el umbral de min-P {#_4}

Aquí `candidates` contiene los tokens que sobrevivieron a los filtros anteriores. `P(t)` es la probabilidad de `t` dentro de este conjunto. Min-P multiplica la probabilidad más grande por `min_p`. El resultado, `threshold`, es la probabilidad mínima de que un token necesite permanecer en el conjunto.

```
threshold = min_p * max(P(t) for t in candidates)
candidates = [t for t in candidates if P(t) >= threshold]
```

!!! analogy "Analogía cotidiana"
    Imagina un concurso en el que pasan de ronda las obras que logran al menos la mitad de la puntuación máxima obtenida. Si la mejor obra consigue 80 puntos, hacen falta 40. Si consigue 60, bastan 30. El umbral de min-P también cambia con el valor máximo observado.

### Qué tokens superan los distintos umbrales de min-P {#_5}

El valor de `min_p` fija qué fracción de la probabilidad máxima debe alcanzar cada token para pasar el filtro. Con el mismo ajuste, el número de tokens que pasan depende de lo cerca que estén sus probabilidades de la máxima.

| min_p | Efecto |
| --- | --- |
| 0.0 | Desactivado |
| 0.01–0.05 | Filtrado del ruido ligero |
| 0.05–0.1 | El umbral equivale a entre el 5 % y el 10 % de la probabilidad máxima. |
| 0.1–0.3 | Filtrado agresivo |
| &gt;0.5 | Con `min_p = 0.7`, se conservan los tokens cuya probabilidad alcanza al menos el 70 % de la máxima. Si las probabilidades son muy similares, pueden pasar muchos tokens. |

> **Ejemplo.** Con `min_p = 0.1`, si la probabilidad más alta es 0.6, el umbral es 0.06. Si la más alta es 0.2, el mismo ajuste da un umbral de 0.02.

---

Si está configurando otro método de selección, consulta la [Guía de Referencia Adicional](#additional-samplers).
