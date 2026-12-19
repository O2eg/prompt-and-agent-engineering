# Apéndice A. Guía rápida de parámetros de decodificación de llama.cpp {#appendix-a}

Estos valores por defecto se refieren a la revisión `7de1119` de llama.cpp. Las configuraciones del modelo y las sobreescrituras del servidor pueden cambiar los valores en una ejecución específica. La tabla cubre los campos de generación para el endpoint nativo `/completion`, así como las configuraciones del contexto de ejecución. [Definiciones de parámetros en el código fuente](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/common.h)

| Parámetro | Tipo | Valor predeterminado | Valores o directrices | Finalidad |
| --- | --- | --- | --- | --- |
| `temperature` | float | 0.8 | 0.0 – 2.0+ | Cuando T > 0, divide los [logits](#logits){.term-link} por T. Cuando T = 0, haz una elección voraz. |
| `top_k` | int | 40 | 0 (desactivado) hasta ∞ | Mantiene hasta k tokens con las puntuaciones más altas. |
| `top_p` | float | 0.95 | 0.0 – 1.0 | Selecciona los tokens más probables para [muestreo](#sampling){.term-link}, hasta que la probabilidad total alcanza p. |
| `min_p` | float | 0.05 | 0.0 – 1.0 | Fija el umbral de probabilidad como fracción de la probabilidad máxima entre los candidatos. |
| `typical_p` | float | 1.0 | 0.0 – 1.0 | Se ordenan los tokens según su información más cercana al promedio. |
| [`top_n_sigma`](#top-n-sigma) | float | −1 | n ≤ 0 lo desactiva | El umbral se basa en la desviación estándar de los logits. |
| `repeat_penalty` | float | 1.0 | 1 lo desactiva; los valores superiores a 1 desalientan la repetición. | Pena por repetir un token |
| `repeat_last_n` | int | 64 | Con 0 se desactiva. Con −1 se usa el tamaño de la ventana de contexto. | Cuántos tokens recientes se tienen en cuenta al calcular la penalización por repetición. |
| `presence_penalty` | float | 0.0 | 0 lo desactiva. | [Ajusta el logit una sola vez si el token aparece en la ventana del historial](#53-presence-penalty) |
| `frequency_penalty` | float | 0.0 | 0 lo desactiva. | [Ajusta el logit por cada aparición del token en la ventana del historial](#54-frequency-penalty) |
| `mirostat` | int | 0 | 0, 1, 2 | Modo [Mirostat](#72-mirostat){.term-link} |
| `mirostat_tau` | float | 5.0 | Bits por token | Información media que se busca mantener |
| `mirostat_eta` | float | 0.1 | 0.0 – 1.0 | Cuánto ajusta Mirostat el umbral cuando la información observada se desvía del objetivo |
| `seed` | int | −1 | -1 para una semilla aleatoria. | Estado inicial del generador para la generación de números pseudoaleatorios |
| `n_predict` | int | −1 | −1 elimina este límite. | Número máximo de nuevos tokens. Todavía se aplican otras condiciones para detener el proceso. |
| `stop` | string\[\] | \[\] | - | Líneas que, al aparecer en el texto, hacen que el servidor deje de generar el contenido. |
| `grammar` | string | "" | - | Reglas para las respuestas aceptables en el formato [GBNF](#4-grammar-gbnf){.term-link} |
| `logit_bias` | Arreglo de pares | `[]` | El ID del token está asociado con un valor numérico o `false`. | Ajusta la puntuación o excluye el token. |
| `dry_multiplier` | float | 0.0 | 0.0 – ∞ | Intensidad de la penalización [DRY](#73-dry-dont-repeat-yourself){.term-link} por repetir una secuencia de tokens. |
| `xtc_threshold` | float | 0.1 | 0.0 – 1.0 | La probabilidad de umbral de un token para la selección de candidatos utilizando el filtro XTC |
| `xtc_probability` | float | 0.0 | 0.0 – 1.0 | La probabilidad de aplicar el filtro XTC en la etapa actual |
| `dynatemp_range` | float | 0.0 | 0.0 – ∞ | El rango de cambios de temperatura, depende de la entropía de la distribución de los tokens. |
| `n_ctx` (CLI `--ctx-size`) | int | 0 | Con 0 se usa el tamaño indicado por el modelo. | Tamaño de la ventana de contexto en tokens |

---

## Entropía de la distribución y otros métodos de selección de tokens {#additional-samplers}

Aquí hemos recopilado los parámetros que podrían ser útiles para reproducir la configuración de alguien o para realizar un experimento independiente. Para comparaciones básicas, es suficiente utilizar [umbras de temperatura y selección](#2-sampling).

**¿Hasta qué punto es predecible el siguiente token?** El contenido de información de un token (también llamado sorpresa o surprisal) es de `−log₂ p` bits si su probabilidad es p. La **entropía** es el valor esperado de esa información. Para calcularla, multiplica la información de cada candidato por su probabilidad y suma los resultados.

| Probabilidades | Información por token | Entropía |
| --- | --- | --- |
| `P(A) = 1` | −log₂ 1 = 0 bits | 1 × 0 = 0 bits |
| `P(A) = ½`, `P(B) = ½` | −log₂ ½ = 1 bit | ½ × 1 + ½ × 1 = 1 bit |

Si `A` tiene probabilidad 1, ya sabes qué token aparecerá. Si hay dos tokens igual de probables, basta un bit para indicar cuál salió. Que la entropía sea cero no implica que la respuesta sea correcta. Puede ocurrir, por ejemplo, que la gramática solo permita un token en esa posición.

!!! analogy "Analogía cotidiana"
    Imagina que sacas una bola de una bolsa sin mirar. Si todas son blancas, ya sabes el color y necesitas 0 bits de información. Si la mitad son blancas y la otra mitad azules, basta con preguntar «¿Es blanca?». Una respuesta de sí o no resuelve la duda y aporta 1 bit.

### Cómo varía la temperatura dinámica durante el muestreo {#dynamic-temperature}

En `llama.cpp`, se admite la temperatura dinámica. Esta función permite ajustar el valor de la temperatura en función de la entropía de la distribución actual.

| Parámetro | Finalidad |
| --- | --- |
| `dynatemp_range` | Rango alrededor de la temperatura base |
| `dynatemp_exponent` | Pionero en la curva de adaptación |

Para dos candidatos, la entropía máxima es igual a 1 bit. En general, para n candidatos, el valor máximo es igual a `log₂ n` bits. Si hay múltiples candidatos, [llama.cpp divide la entropía por este valor máximo](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp#L2153-L2171). Cuanto más cerca esté la fracción resultante de 1, más cercana estará la temperatura al límite superior del rango, bajo las configuraciones de exponentes estándar. Si solo queda un candidato, cualquier cambio en la temperatura ya no afectará la elección realizada.

---

## 2.2a. Top-N-Sigma y dispersión de los logits {#top-n-sigma}

[Top-K](#22-top-k) especifica el número máximo de candidatos. En `top_n_sigma`, el parámetro n representa el número de desviaciones estándar. En llama.cpp, en la versión `7de1119`, el sampler encuentra el logit máximo y la desviación estándar σ para los logits disponibles. Los valores ya ocultados, como `−∞`, se ignoran. Cuando n > 0, los candidatos cuyas puntuaciones son **no inferiores a `max_logit − n × σ`** se conservan. Cuando n ≤ 0, esta etapa no realiza ningún proceso. Por defecto, n = -1. [Implementación de Top-N-Sigma en llama.cpp](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp#L3210-L3246)

Toma los logits `[4, 3, 2, 1, 0]`. Su media es 2 y su desviación estándar es `√((4 + 1 + 0 + 1 + 4) / 5) = √2 ≈ 1.41`. Los tres ajustes que se presentan a continuación son alternativas independientes para el mismo paso de decodificación. Aplica cada uno de ellos al arreglo original.

| Configuración | Regla de selección | Los logits restantes |
| --- | --- | --- |
| `top_n_sigma = 1` | Umbral: `4 − 1.41 ≈ 2.59` | 4 y 3 |
| `top_n_sigma = 2` | Umbral: `4 − 2 × 1.41 ≈ 1.17` | 4, 3 y 2 |
| `top_k = 2` | Las dos posiciones con el mejor ranking | 4 y 3 |

Un valor positivo más grande de n reduce el umbral. Por ejemplo, cinco logit idénticos tienen σ = 0, por lo que todos los cinco sobreviven en `top_n_sigma = 1`. Con `top_k = 2`, solo quedan dos posiciones. [Top-P](#23-top-p-nucleus-sampling) utiliza un criterio diferente: la probabilidad acumulada.

!!! analogy "Analogía cotidiana"
    **Selección para el relevo.** El entrenador puede elegir exactamente a dos de los corredores más rápidos. Otra opción es seleccionar a todos aquellos que estén por detrás del líder, pero con una diferencia máxima en los resultados calculada basándose en los resultados de la carrera de hoy. Si todos llegan al mismo tiempo, la segunda regla excluirá a toda el grupo de la selección. En un conjunto de muestreo, un resultado alto corresponde a un valor logit alto, y n determina el margen de error permitido con respecto al líder.

---

## 2.5 Muestreo localmente típico {#25-typical-sampling-locally-typical-sampling}

| Parámetro | Tipo | Valor por defecto | Cómo desactivarlo |
| --- | --- | --- | --- |
| `typical_p` | float (0–1) | 1.0 | 1.0 |

El muestreo típico compara la **información** de cada candidato con la [entropía de la distribución](#additional-samplers). Cuanto menor sea la diferencia absoluta, antes aparecerá el token en la lista. El muestreador sigue ese orden y acumula las probabilidades hasta alcanzar el umbral `typical_p`. En el ejemplo de dos tokens equiprobables, la información de cada uno coincide con la entropía de la distribución. Por eso los dos son igual de típicos. [Implementación en llama.cpp](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp#L1917-L1965)

**¿Puede el segundo token más probable ser el más típico?** Supongamos que `A`, `B`, `C` y `D` tienen probabilidades de ½, ¼, ⅛ y ⅛. Por ejemplo, la información de `B` es `−log₂(¼) = 2` bits. La información de cada token, en ese orden, es de 1, 2, 3 y 3 bits. Calcula la media ponderada por las probabilidades.

`H = ½ × 1 + ¼ × 2 + ⅛ × 3 + ⅛ × 3 = 1.75` bits.

| Token | Probabilidad | Información en bits | Distancia a H en bits |
| --- | ---: | ---: | ---: |
| `A` | ½ | 1 | 0.75 |
| `B` | ¼ | 2 | 0.25 |
| `C` | ⅛ | 3 | 1.25 |
| `D` | ⅛ | 3 | 1.25 |

El token `B` encabeza la lista porque su información, 2 bits, es la más cercana a la media de 1,75 bits. Con `typical_p = 0.2`, la probabilidad de `B`, 0,25, ya supera el umbral. Si se permite conservar un solo candidato, el filtrado termina ahí. `A`, el token más probable, queda fuera.

!!! analogy "Analogía cotidiana"
    Imagina que anotas cuánto tardas en llegar al trabajo durante diez días. Cinco días tardas 20 minutos, tres días tardas 30 y dos días tardas 55. El tiempo más frecuente es de 20 minutos, pero la media es de 30. El muestreo típico también se guía por la media. Da prioridad a los tokens cuya cantidad de información se acerca más a la media ponderada por las probabilidades.

| typical_p | Efecto |
| --- | --- |
| 1.0 | Desactivado |
| 0.9–0.99 | Filtrado de tokens atípicos |
| 0.5–0.8 | Restricciones sustanciales |
| &lt;0.5 | Filtrado agresivo |

> Si necesitas que el modelo pueda generar una etiqueta concreta, comprueba si el primer token de esa etiqueta pasa el filtro de muestreo típico. Incluso el token más probable puede quedar fuera.

---

## 2.6 Recorte de la cola de la distribución (tail free sampling, parámetro antiguo) {#26-tail-free-sampling-tfs}

El muestreo Tail Free detecta dónde comienza la cola de la distribución al ordenar los tokens por probabilidad decreciente y descarta esa cola. En configuraciones antiguas puedes encontrar el parámetro `tfs_z`. La revisión de la interfaz de línea de comandos de llama.cpp utilizada en este libro no incluye ese método. Al migrar una configuración antigua, consulta la salida de `--help` en tu instalación para saber qué métodos admite.

---

## 2.7 Cómo excluye XTC los tokens más probables (Exclude Top Choices) {#27-xtc-exclude-top-choices}

| Parámetro | Tipo | Valor por defecto |
| --- | --- | --- |
| `xtc_threshold` | float | 0.10 |
| `xtc_probability` | float | 0.0 (desactivado) |

Si se activa XTC y varios tokens alcanzan el umbral, el algoritmo descarta los más probables de ese grupo y deja al menos uno. Si solo un token alcanza el umbral, XTC lo conserva.

**XTC es un método de muestreo experimental.** Compara las respuestas a las mismas consultas con XTC activado y desactivado. Si buscas más variedad en la redacción, comprueba también que las distintas formulaciones conserven los hechos originales.

---
