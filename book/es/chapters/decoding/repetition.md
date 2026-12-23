# 5. Cómo controlar las repeticiones en las respuestas del modelo {#5}

Las penalizaciones por repetición (`repeat_penalty`, `presence_penalty` y `frequency_penalty`) dependen de los tokens que han aparecido recientemente. Si la penalización cambia el orden de los candidatos antes de que el decodificador elija el de mayor puntuación, el resultado puede cambiar incluso con decodificación voraz.

!!! use-cases "Cuándo te será útil"
    - Comprobar si puedes reducir las repeticiones de un párrafo en una respuesta larga.
    - Averiguar por qué al subir la penalización el modelo cambia los nombres de variables al volver a usarlas.

## 5.1 Penalización por repetición de tokens (repeat penalty) {#51-repeat-penalty}

**Para este ejercicio.** A continuación se muestra un fragmento del cálculo. Para ejecutarlo en Python 3, añade antes del fragmento la línea `token, recent_tokens, logit, penalty = 7, [7, 9], -3, 1.2` y, al final, `print(logit)`. Luego cambia el 7 de la lista por un 8 y comprueba si se sigue aplicando la penalización.

| Parámetro | Tipo | Valor predeterminado (sin efecto) |
| --- | --- | --- |
| `repeat_penalty` | float | 1.0 |

Si un token ya ha aparecido en la ventana de historia, el algoritmo divide su logit positivo por el coeficiente `repeat_penalty`. Luego, el logit negativo se multiplica por este coeficiente. Cuando el coeficiente es mayor que uno, ambas operaciones reducen la puntuación.

```python
if token in recent_tokens:
    logit = logit / penalty if logit > 0 else logit * penalty
```

Por ejemplo, cuando el coeficiente es 1.2, el logit de 3 se convierte en 2.5, y el logit de -3 se convierte en -3.6. Si otro candidato tiene un logit de 2.8, la penalización puede cambiar al ganador, incluso cuando top_k sea 1. [Implementación de las penalizaciones](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp)

Los rangos que se indican a continuación son solo guías para los primeros intentos. La eficacia de este efecto depende de los logits del modelo específico, así como del texto que debe continuarse a partir de ese modelo.

| repeat_penalty (p) | Efecto esperado |
| --- | --- |
| 1.0 | Desactivado |
| 1.0 &lt; p ≤ 1.1 | Penalización leve de las repeticiones |
| 1.1 &lt; p ≤ 1.3 | Penalización más fuerte de las repeticiones |
| p &gt; 1.3 | Una penalización excesiva puede deteriorar la respuesta. |

> Para generar una salida estructurada, empieza con `repeat_penalty = 1.0`. La penalización se aplica por identificador de token. En JSON, los dos puntos aislados pueden tener un identificador distinto del que reciben cuando forman un solo token con las comillas. Una penalización demasiado alta puede dificultar que se repita una clave obligatoria en varios objetos.

---

## 5.2 Cuántos tokens previos examinar en busca de repeticiones (repeat last N) {#52-repeat-last-n}

| Parámetro | Tipo | Valor por defecto |
| --- | --- | --- |
| `repeat_last_n` | int | 64 |

El parámetro `repeat_last_n` determina cuántos de los últimos tokens del texto deben tenerse en cuenta al calcular la penalización por las repeticiones.

Cuando `repeat_last_n = 64`, la historia contiene hasta 64 tokens últimos. Una sola palabra puede ocupar varias posiciones dentro de este rango.

| repeat_last_n | Efecto |
| --- | --- |
| 0 | Desactivado |
| 64 | Ventana predeterminada |
| 256+ | Una ventana amplia evita las repeticiones en escalas grandes. |
| −1 | Utiliza el tamaño de contexto activo. |

---

## 5.3 Penalización por la presencia de un token (presence penalty) {#53-presence-penalty}

| Parámetro | Tipo | Ejemplos de valores: |
| --- | --- | --- |
| `presence_penalty` | float | −0.5, 0, 0.5 |

Si un token aparece en cualquier posición de la ventana del historial, el decodificador resta `presence_penalty` de su logit **una sola vez**. Un valor positivo reduce la puntuación, uno negativo la aumenta y cero desactiva la penalización. La [interfaz de línea de comandos (CLI) de llama.cpp en la revisión `7de1119`](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/arg.cpp#L2096-L2115) comprueba que `presence_penalty` y `frequency_penalty` sean números finitos. Una API puede imponer límites adicionales.

```
logit[token] -= presence_penalty   (si el token ha aparecido al menos una vez)
```

---

## 5.4 Penalización por la frecuencia de un token (frequency penalty) {#54-frequency-penalty}

| Parámetro | Tipo | Ejemplos de valores: |
| --- | --- | --- |
| `frequency_penalty` | float | −0.5, 0, 0.5 |

Con `frequency_penalty`, el decodificador resta una cantidad **proporcional al número de ocurrencias** en la ventana. Supongamos que un token aparece tres veces y tiene un logit de 4. Un coeficiente de 0.5 da como resultado `4 − 3 × 0.5 = 2.5`. Un coeficiente de -0.5 da como resultado `4 − 3 × (−0.5) = 5.5`, lo cual fomenta la repetición.

```
logit[token] -= frequency_penalty * count(token)
```

!!! analogy "Analogía cotidiana"
    Imagina que una copistería cobra 2 rublos por cada copia de una página. Una copia cuesta 2 rublos y tres cuestan 6. La penalización por frecuencia funciona así cuando es positiva. Cada aparición del token suma la misma cantidad a la penalización. La penalización por presencia sería como cobrar solo por la primera copia de cada página.

### Comparación de las penalizaciones por repetición, presencia y frecuencia {#repeat-presence-frequency-penalty}

| Propiedad | [repeat_penalty](#51-repeat-penalty){.term-link} | [presence_penalty](#53-presence-penalty){.term-link} | frequency_penalty |
| --- | --- | --- | --- |
| Cómo cambia el logit | Se ajusta según su signo. | Se resta una cantidad fija si el token ya apareció. | Se resta la penalización multiplicada por el número de apariciones. |
| ¿Depende del número de apariciones? | No | No | Sí |
| Analogía con los platos de una carta | El plato que ya pediste resulta menos atractivo. | El plato lleva una marca de «ya pedido». | Pagas un recargo por cada vez que pediste ese plato. |

Al seleccionar las sanciones para las acciones repetidas, comiencen con valores neutros: `repeat_penalty = 1`, `presence_penalty = 0`, `frequency_penalty = 0`. Ajusten cada coeficiente por separado. Si se aplican sanciones simultáneamente, sus efectos se suman entre sí, teniendo en cuenta el orden en que se aplican.

---
