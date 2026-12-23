# Parte 1. Cómo funciona un modelo de lenguaje {#i}

## 1. Por dentro de un modelo de lenguaje basado en Transformer {#1-transformer}

Un modelo de lenguaje autorregresivo construye sus respuestas fragmento a fragmento. Llamamos [tokens](#2-token-subword) a esos fragmentos. Cada uno ocupa una posición en la secuencia. Supongamos que en «Snow falls tonight» cada palabra corresponde a un token. En la primera posición, el modelo ve «Snow» y asigna una puntuación a cada posible continuación. En la segunda, ve «Snow falls» y predice el tercer token.

Durante el entrenamiento disponemos de la frase completa desde el principio. ¿Cómo evitamos que el modelo vea «tonight» al procesar la segunda posición?

En un Transformer autorregresivo, una **máscara causal** impide que cada posición preste atención a los tokens posteriores. Cada posición puede atender a su propio token y a todos los que tiene a la izquierda. Aunque el servidor procese varias posiciones en paralelo, la segunda no recibe información de la tercera. Otras arquitecturas, como Mamba, utilizan modelos de espacio de estados. [Transformer](https://arxiv.org/abs/1706.03762) y [Mamba](https://arxiv.org/abs/2312.00752)

!!! analogy "Analogía cotidiana"
    Imagina que lees una novela de misterio. En el quinto capítulo, un testigo dice a qué hora salió su tren. Puedes volver al horario del segundo capítulo para comprobar lo que dice, pero no puedes adelantarte al sexto. En un Transformer, la atención permite consultar información de posiciones anteriores y la máscara causal impide acceder a los tokens futuros.

¿Qué ocurre dentro de un bloque del decodificador que genera texto? A la entrada, cada token se representa mediante un vector, es decir, una lista de números. Esa representación inicial se denomina [embedding](#6-embedding).

1. Mediante la [autoatención causal](#8-attention-self-attention), el modelo reúne información del propio token y de los anteriores en cada posición.
2. Una misma red de propagación hacia delante (FFN) transforma el resultado de cada posición por separado.

Las dos subcapas del bloque, la de atención y la red de propagación hacia delante, cuentan cada una con una **conexión residual**. El vector de entrada sigue dos caminos. En uno, la subcapa lo transforma. En el otro, pasa sin cambios. En el signo `+` sumamos los dos vectores coordenada a coordenada. Si la entrada es `(2, 1)` y la salida de la subcapa es `(0, 3)`, la suma es `(2, 4)`. El número de coordenadas se mantiene.

Sigue ambos caminos en el diagrama, primero para la atención y después para la FFN. En esta versión del bloque se normaliza la entrada de cada subcapa para controlar la escala de los valores.

```{.text .ascii-diagram role="img" aria-label="El bloque de entrada llega a la primera adición, tanto de forma directa como a través de la normalización y la atención. El resultado llega a la siguiente adición, también de forma directa y a través de la normalización, así como a través de la red de feed-forward."}
Entrada
  +----------------------+
  v                      |
Normalización            |
  v                      |
Autoatención causal      |
  v                      |
 (+) <-------------------+
  +----------------------+
  v                      |
Normalización            |
  v                      |
 FFN                     |
  v                      |
 (+) <-------------------+
  v
Salida del bloque
```

---

## 2. Tokens y subpalabras {#2-token-subword}

Las unidades básicas que procesa un modelo de lenguaje se llaman **tokens**. Un token puede representar una palabra, parte de ella, un signo de puntuación o un solo carácter.

Un tokenizador podría dividir «unpredictability» en `un` + `pre` + `dict` + `abil` + `ity` y «unhappiness» en `un` + `h` + `appiness`. La división exacta depende del tokenizador. Los límites de los tokens pueden caer en mitad de una raíz o de un afijo. Una palabra frecuente como «the» o «and» puede caber en un único token, a veces junto con el espacio que la precede.

Cada token del vocabulario tiene un identificador numérico. Cada vez que aparece, ocupa una posición en la [ventana de contexto](#11-context-window). El [coste de una solicitud](#56-token-economics) suele depender del número de tokens.

---

## 3. Tokenizadores y tokenización {#3-tokenizer-tokenization}

Un **tokenizador** convierte el texto en una secuencia de identificadores de tokens. Varios modelos pueden compartir tokenizador. Si cambia el vocabulario o el conjunto de reglas, un mismo texto puede dividirse de otra manera.

!!! use-cases "Cuándo te será útil"
    - Estimar el coste de procesar 1000 reseñas en varios idiomas.
    - Averiguar por qué una solicitud ya no cabe en la ventana de contexto al cambiar de modelo.
    - Comprobar si cada etiqueta de clase ocupa un solo token antes de comparar sus probabilidades.

Para comparar dos tokenizadores, pásales exactamente la misma cadena, incluidos los espacios y la puntuación. Comprueba dónde empieza y acaba cada token en la cadena original. Aunque coincidan los límites, los dos vocabularios pueden asignar identificadores distintos al mismo fragmento. Para medir la longitud de un prompt, usa el tokenizador del modelo que vaya a recibirlo.

Para estimar el coste de 1000 reseñas, toma 100 representativas por idioma. Calcula por separado la media de tokens de cada solicitud con instrucciones y de cada respuesta. Multiplica ambas medias por el número previsto de reseñas en ese idioma y aplica las tarifas de entrada y salida correspondientes (§56). Al comparar etiquetas, comprueba cómo se tokeniza cada una en su posición en la respuesta, incluido el posible espacio anterior.

!!! analogy "Analogía cotidiana"
    Imagina que dos impresores componen la palabra «steamboat» con sellos. Uno tiene sellos para «steam» y «boat» y el otro, para «ste» y «amboat». Sobre el papel se lee la misma palabra, pero las listas de sellos son distintas. Un tokenizador divide el texto según su vocabulario y sus reglas. Puede incluso dividir una palabra en mitad de la raíz.

---

## 4. Cómo combina fragmentos de palabras la codificación por pares de bytes (BPE) {#4-bpe-byte-pair-encoding}

La codificación por pares de bytes (BPE) es un algoritmo de tokenización muy extendido. Al construir el vocabulario, el algoritmo combina una y otra vez pares frecuentes de unidades contiguas. Las unidades iniciales pueden ser caracteres o bytes. Al recibir una cadena nueva, el tokenizador aplica las reglas de combinación aprendidas en orden de prioridad.

!!! analogy "Analogía cotidiana"
    Imagina que un taquígrafo sustituye la combinación frecuente de «t» y «h» por un solo signo. Más adelante, combina ese signo con la «e». Cuando recibe un texto nuevo, aplica las abreviaturas aprendidas en el orden establecido.

**En la práctica.** Una secuencia que aparecía a menudo al construir el vocabulario puede caber en un solo token. Para comparar cuántos tokens ocupan un texto en ruso y un fragmento de código Python, pasa ambos por el mismo tokenizador. [Cómo trata BPE las palabras poco frecuentes](https://aclanthology.org/P16-1162/)

---

## 5. Tokens especiales (BOS, EOS y PAD) {#5-bos-eos-pad-tokens}

Tokens especiales

- **BOS** (Begin of Sequence) marca el comienzo de la secuencia. Le indica al modelo dónde empieza la entrada.
- **EOS** (End of Sequence) marca el final de la secuencia. El sistema que genera la respuesta también puede detenerse al encontrar un marcador específico de fin de turno.
- **PAD** (Padding) sirve de relleno para que las secuencias de un mismo lote tengan la misma longitud.

El conjunto de tokens especiales depende del tokenizador y de la plantilla de chat. Incluso sin EOS, la generación puede terminar al alcanzar el límite de tokens nuevos o al cumplirse otra condición de parada.

!!! use-cases "Cuándo te será útil"
    - Comprobar si la plantilla de chat y el tokenizador añadieron dos veces el marcador de inicio.
    - Averiguar por qué el modelo sigue hablando en nombre del usuario tras responder.
    - Agrupar ejemplos de distinta longitud en un lote para el ajuste fino.

---

## 6. Representaciones vectoriales de los tokens (embeddings) {#6-embedding}

Un embedding representa un objeto mediante un vector de números. En textos conviene precisar qué objeto representa.

!!! distinction "Conceptos que suelen confundirse"
    - El **embedding de entrada de un token** es un vector aprendido. El modelo lo busca en una tabla por el ID del token. Las capas lo transforman teniendo en cuenta las posiciones vecinas.
    - El **embedding de recuperación** representa una consulta completa o un fragmento de documento. Lo genera un [modelo de recuperación](#41a-embedding-models). El entrenamiento y la métrica determinan en qué medida la cercanía de los vectores refleja el significado buscado.

Por ejemplo, [la similitud de coseno](#41a-embedding-models) se utiliza para comparar las direcciones de dos vectores que no son cero. Un valor cercano a 1 indica que las direcciones de los vectores son casi las mismas. Dos fragmentos que contengan tales vectores pueden aún tener diferencias importantes, como el orden de los elementos en el ordenamiento.

!!! analogy "Analogía cotidiana"
    Imagina una tienda de comestibles donde cada producto tiene una tarjeta que detalla sus características. Para comparar dos cestas de compras, es necesario tener una descripción de cada cesta en su conjunto. Las tarjetas de los productos por sí solas no te indicarán qué cestas cumplen un mismo propósito.

---

## 7. Codificación posicional {#7-positional-encoding}

El orden de los tokens afecta al significado. El Transformer original suma vectores de posición a los embeddings de entrada. Otras arquitecturas pueden incorporar la posición directamente al calcular la atención.

**Para profundizar.** En la [siguiente sección](#8-attention-self-attention) veremos dos vectores. La consulta Q describe qué información busca la posición actual. La clave K permite evaluar en qué medida otra posición responde a esa consulta. La codificación posicional rotatoria (RoPE) gira esos vectores en función de su posición. Los parámetros de escalado para textos largos dependen del modelo. [RoFormer](https://arxiv.org/abs/2104.09864)

---

## 8. Atención y autoatención {#8-attention-self-attention}

La **atención** asigna un peso a cada posición que un token puede consultar. Cuanto mayor sea el peso de una posición, mayor será la contribución de su vector a la suma ponderada.

Por ejemplo, en «Ana fue a la tienda. Ella compró leche», la representación de «Ella» puede incorporar información del nombre «Ana», que aparece antes.

**Cómo combinar dos vectores en uno.** Una capa de atención puede realizar varios cálculos en paralelo. Cada unidad que lleva a cabo uno de ellos se llama **cabeza de atención**. Sigamos una sola cabeza. En cada posición aplica al vector de entrada tres transformaciones aprendidas durante el entrenamiento y obtiene tres vectores.

- La **consulta Q** describe qué información necesita la posición actual.
- La **clave K** se compara con la consulta. El resultado ayuda a determinar cuánto peso recibe esa posición.
- El **valor V** contiene la información que aporta esa posición. El modelo lo multiplica por su peso de atención antes de sumar las contribuciones de todas las posiciones.

Calculemos la salida de una cabeza de atención en la segunda posición de una secuencia de dos tokens. Solo necesitamos la segunda consulta Q₂. Como la máscara causal permite que esta posición atienda a ambas, usaremos las dos claves K₁ y K₂ y los dos valores V₁ y V₂. Para calcular la salida de la primera posición sí necesitaríamos Q₁.

!!! analogy "Analogía cotidiana"
    Imagina que mezclas una canción a partir de dos pistas. Tu **Q** es «Quiero que la voz se oiga más clara». Las etiquetas **K** de las pistas te ayudan a decidir cuánto peso dar a cada una, por ejemplo, ¾ a la voz y ¼ a la guitarra. Con esos pesos mezclas las señales de audio **V**.

Compara Q₂ con cada clave. Primero divide la consulta por la raíz cuadrada del número de coordenadas de una clave. Cada clave tiene dos coordenadas, por lo que el divisor es √2. Supongamos que `Q₂ / √2 = (ln 3, 0)`. Elegimos ln 3 para simplificar el cálculo, ya que `exp(ln 3) = 3`.

La puntuación de cada posición es un producto escalar. Multiplica las coordenadas correspondientes de la consulta escalada y de la clave y suma los productos.

| № | Clave K | Valor V | Puntuación | Peso |
| --- | --- | --- | --- | --- |
| 1 | (1, 0) | (4, 0) | ln 3 × 1 + 0 × 0 = ln 3 | 3/4 |
| 2 | (0, 1) | (0, 8) | ln 3 × 0 + 0 × 1 = 0 | 1/4 |

¿Cómo obtenemos los pesos de atención ¾ y ¼ a partir de las puntuaciones de similitud? [Softmax](#softmax) calcula la exponencial de cada puntuación y obtiene 3 y 1. Luego divide cada resultado por la suma de ambos, 4. En el diagrama, `sqrt(2)` representa √2 y `x` indica que multiplicamos un vector V por su peso. Suma los resultados coordenada a coordenada.

```{.text .ascii-diagram role="img" aria-label="Los productos escalares de la consulta escalada Q₂ con K₁ y K₂ dan ln 3 y 0. Softmax produce los pesos ¾ y ¼. Al multiplicar V₁ y V₂ por sus pesos y sumar los resultados obtenemos (3, 2)."}
                 Q2 / sqrt(2)
                  /        \
             · K1         · K2
                  |          |
                ln 3         0
                  |          |
                  v          v
               [    softmax     ]
                  |          |
                 3/4        1/4
                  |          |
V1 = (4, 0) ----> x          x <---- V2 = (0, 8)
                  |          |
                (3, 0)    (0, 2)
                  |          |
                  +--> (+) <-+
                        |
                        v
                      (3, 2)
```

`¾ × (4, 0) + ¼ × (0, 8) = (3, 0) + (0, 2) = (3, 2)`

El vector resultante `(3, 2)` es la salida de una cabeza en la segunda posición. El modelo sigue procesándolo en las operaciones siguientes.

!!! misconception "Error frecuente"
    «Un peso de atención de ¾ significa que el modelo repetirá el primer token con un 75 % de probabilidad».

    Una cabeza de atención que combina dos vectores de valor con pesos ¾ y ¼ calcula `¾ × V₁ + ¼ × V₂`. En el [paso siguiente](#10-kv-cache) pueden cambiar los pesos de esos vectores. Las probabilidades de continuación se calculan aparte aplicando softmax a las puntuaciones del vocabulario.

---

## 9. Atención multicabeza {#9-multi-head-attention}

En la atención multicabeza convencional, cada cabeza tiene sus propias transformaciones para obtener Q, K y V del vector de entrada. Las cabezas calculan sus puntuaciones de atención en paralelo y la capa combina las salidas. En algunas cabezas se observan patrones, como prestar atención a la palabra anterior. Eso no significa que se les haya asignado de antemano una tarea como «comprobar la gramática».

!!! analogy "Analogía cotidiana"
    Imagina varias fotografías de una misma mesa tomadas desde ángulos distintos. Un detalle oculto en una foto puede verse en otra. Lo que se aprecia en cada una depende del ángulo.

**Relación con la [caché KV](#10-kv-cache).** En la atención multicabeza estándar, cada cabeza de consultas tiene sus propias cabezas de claves y de valores. En la atención con consultas agrupadas (GQA), varias cabezas de consultas comparten un par de cabezas K/V. En la atención multiconsulta (MQA), hay un solo par por capa. [Ainslie et al., GQA](https://arxiv.org/abs/2305.13245)

---

## 10. La caché KV {#10-kv-cache}

Cada capa de atención guarda las claves K y los valores V de las posiciones ya procesadas en una **caché KV**. Cuando el modelo añade un tercer token, puede reutilizar las claves y los valores de las dos primeras posiciones.

!!! use-cases "Cuándo te será útil"
    - Calcular cuánta memoria de GPU reservar para el contexto tras cargar los pesos.
    - Explicar por qué aumenta el uso de memoria al alargarse una conversación.
    - Estimar cuántas solicitudes largas puede procesar el servidor a la vez.
    - Identificar qué cálculos se pueden omitir al generar el siguiente token.

Para procesar el token nuevo, la cabeza de atención compara su consulta Q con las claves K de la caché y con la clave del propio token. Si modificas el primer token de la entrada, la representación del segundo también puede cambiar. Por tanto, ya no puedes dar por válidos todos los pares K y V de la frase guardados en la caché. La cantidad de datos que se conservan y su precisión dependen de la implementación.

El procesamiento de la entrada inicial se llama *prefill*. Una vez que el decodificador elige el primer token de la respuesta, cada paso de *decode* procesa el token recién añadido para obtener las puntuaciones del siguiente. [Cronología de las dos fases](#14-prefill-decode-phases)

**Añade un tercer token** al [ejemplo de dos tokens](#8-attention-self-attention). Recupera de la caché los dos primeros pares de claves y valores. Supongamos que para la nueva posición obtenemos `Q₃ / √2 = (0, ln 2)`, `K₃ = (0, 0)` y `V₃ = (4, 4)`. Guarda el tercer par K y V en la caché.

Compara la tercera consulta Q₃ con las tres claves K₁, K₂ y K₃. Las puntuaciones son `0, ln 2, 0` y sus exponenciales, `1, 2, 1`. Al dividir estos valores por su suma, 4, obtenemos los pesos `¼, ½, ¼`.

```{.text .ascii-diagram role="img" aria-label="El paso tres reutiliza dos pares clave-valor almacenados en caché y añade un tercer par. La consulta Q₃ genera nuevos pesos de atención para todas las tres posiciones."}
Posición         1           2           3

Pesos de Q2     3/4         1/4
Caché paso 2  [K1, V1]    [K2, V2]
                 |           |       par nuevo
                 v           v           v
Caché paso 3  [K1, V1]    [K2, V2]    [K3, V3]
Pesos de Q3     1/4         1/2         1/4
```

`¼ × (4, 0) + ½ × (0, 8) + ¼ × (4, 4) = (2, 5)`

El peso de la primera posición ha pasado de ¾ a ¼, aunque su clave y su valor siguen siendo los mismos. La caché nos ha ahorrado calcular de nuevo dos pares K/V. Aun así, hemos tenido que comparar la nueva consulta con sus claves. [Cómo funciona la caché KV](https://huggingface.co/docs/transformers/cache_explanation)

!!! analogy "Analogía cotidiana"
    Volvamos al estudio de grabación. Imagina que añades una batería a las pistas de voz y guitarra. Esta vez quieres que destaque la guitarra. Ya tienes las dos primeras grabaciones y sus etiquetas. Asignas a la voz, la guitarra y la batería los pesos ¼, ½ y ¼, respectivamente. El peso de la voz ha pasado de ¾ a ¼ sin que haya cambiado la grabación.

**¿Cuánta memoria ocupa la caché KV de una conversación?** Supón que las 32 capas usan atención completa con 8 cabezas K/V cada una. Por posición, cada cabeza guarda una clave K y un valor V, dos vectores de 128 números cada uno. Cada número FP16 ocupa 2 bytes. Con atención de consultas agrupadas (GQA), cuenta las cabezas K/V aunque haya más cabezas de consulta Q.

1. En todas las capas, un token requiere `32 × 8 × 2 × 128 × 2 = 131 072` bytes, es decir, 128 KiB.
2. Para 8192 posiciones, contando la entrada y los tokens de respuesta ya procesados, son `8192 × 128 KiB = 1 GiB`. Cada GiB contiene 1024 MiB, cada MiB 1024 KiB y cada KiB 1024 bytes.
3. Cuatro conversaciones independientes de esa longitud sin bloques compartidos requieren 4 GiB. Si los pesos y búferes dejan 3 GiB para la caché, la cuarta conversación completa no cabe.

El cálculo solo incluye K y V. El servidor puede reservar toda la ventana al arrancar o asignarla por bloques. Comprueba el tamaño de la caché en el registro de inicio y el pico de memoria con la concurrencia prevista. Si algunas capas se ejecutan en CPU, averigua dónde se guardan sus K y V.

### Cómo utilizan la memoria FlashAttention y PagedAttention {#10a-flash-paged-attention}

Al procesar una solicitud larga, el servidor tiene que leer datos de la memoria de la tarjeta gráfica varias veces. También necesita almacenar las claves y los valores de los tokens que ya han sido procesados en la caché. Para estas dos tareas, se utilizan diferentes optimizaciones.

!!! distinction "Conceptos que suelen confundirse"
    - **FlashAttention** cambia cómo se calcula la atención. Procesar matrices por bloques reduce las lecturas y escrituras en la memoria de la GPU. [Dao et al., FlashAttention](https://arxiv.org/abs/2205.14135)
    - **PagedAttention** cambia cómo se organiza la caché KV. El servidor asigna bloques a medida que crecen las secuencias y puede compartirlos entre solicitudes. [Kwon et al., PagedAttention](https://arxiv.org/abs/2309.06180)

Ambas técnicas son compatibles. Si cuatro solicitudes comparten los primeros 1024 tokens, un servidor que comparte prefijos puede guardar sus K y V una sola vez. En el ejemplo de 32 capas, ahorrar tres copias libera `3 × 1024 × 128 KiB = 384 MiB`. Activar FlashAttention por sí solo no garantiza ese ahorro.

!!! analogy "Analogía cotidiana"
    El cocinero trae los productos del almacén para varias porciones al mismo tiempo, y los procesa en lotes sobre la mesa. Esto facilita el manejo de FlashAttention: trabajar en bloques reduce el número de transferencias de datos. PagedAttention resuelve un problema diferente. A medida que el pedido crece, se asignan cajas idénticas al almacén según sea necesario. La última caja puede quedar medio vacía, y después de que el pedido se entrega, otros productos se colocarán en esas cajas.

**Para esta práctica.** La longitud admisible está determinada por el modelo y las configuraciones utilizadas para la ejecución. Para evaluar los beneficios de la optimización, mida el uso de la memoria, la latencia del primer token y la capacidad de procesamiento a la longitud solicitada y al número de usuarios concurrentes.

---

## 11. La ventana de contexto {#11-context-window}

La ventana de contexto representa el número máximo de tokens que el modelo puede procesar al mismo tiempo. Tanto el prompt como la respuesta generadas hasta ahora ocupan espacio en esa ventana.

!!! use-cases "Cuándo te será útil"
    - Decidir cuántos fragmentos caben junto con la pregunta y las instrucciones.
    - Reservar espacio para la respuesta completa, por ejemplo, todas las filas de un informe.
    - Verificar si la última solicitud incluye lo acordado al inicio del chat.

En una ventana de 4096 tokens, reserva 600 para las instrucciones y la pregunta y 1024 para la respuesta. Quedan `4096 − 600 − 1024 = 2472` para documentos. Si cada fragmento ocupa 500 tokens con separadores, caben cuatro. El quinto excedería el límite en 28 tokens. La entrada ya incluye los tokens especiales.

!!! analogy "Analogía cotidiana"
    Supongamos que hay 40 líneas en la hoja. Las condiciones y sus descripciones ocupan 32 líneas. Si queremos escribir la solución en la misma hoja, entonces solo quedan 8 líneas disponibles. Cada línea adicional de condiciones reduce una línea de la solución. Así, podemos asignar espacio en la ventana de entrada y salida.

La tabla recoge algunos ejemplos del catálogo de Ollama ordenado por popularidad. Se eligieron etiquetas actualizadas entre el 11 de noviembre y el 11 de diciembre de 2026. Para cada etiqueta se indica el tamaño de la ventana de contexto que figura en su ficha. [Catálogo de Ollama](https://ollama.com/library?sort=popular)

| Etiqueta de modelo Ollama | Tamaño declarado de la ventana de contexto, en tokens |
| --- | --- |
| [`qwen3.8:27b-dflash2-nvfp4`](https://ollama.com/library/qwen3.8/tags) | 256K |
| [`qwen4:35b-a3b`](https://ollama.com/library/qwen4/tags) | 1M |
| [`inkling-2-mini:26b-a5b`](https://ollama.com/library/inkling-2-mini/tags) | 1M |
| [`medgemma2:e4b`](https://ollama.com/library/medgemma2/tags) | 128K |
| [`medgemma2:26b`](https://ollama.com/library/medgemma2/tags) | 256K |
| [`molmo3:4b`](https://ollama.com/library/molmo3/tags) | 16K |

Las dos variantes de MedGemma 2 difieren en cuanto al factor de duración del contexto. Para un despliegue local, verifica cuántos tokens Ollama ha asignado en su máquina. Carga el modelo y ejecuta `ollama ps`. La columna `CONTEXT` muestra la ventana de tiempo para esa instancia. Una solicitud que requiere 40 000 tokens no podrá caber en una ventana de 32 768 tokens, incluso si la tarjeta del modelo indica 256K de tokens disponibles. [Cómo Ollama asigna la memoria de contexto](https://docs.ollama.com/context-length)

**¿Qué ocurre si la solicitud no puede caber en el área de contexto del modelo?** El resultado depende de la configuración del programa que procesa la solicitud. Por ejemplo, en la API OpenAI Responses, cuando se utiliza `truncation=disabled`, una entrada demasiado larga resulta en un error 400. Cuando se utiliza `auto`, el servicio puede eliminar elementos anteriores de la conversación. Antes de enviar la solicitud, es importante estimar la longitud de la entrada, teniendo en cuenta la plantilla, y dejar suficiente espacio para la respuesta. [Parámetro: truncation](https://developers.openai.com/api/reference/python/resources/responses/methods/create)

---

## 12. Perplejidad {#12-perplexity}

La perplejidad indica hasta qué punto el modelo consigue predecir los tokens de un texto. Cuanto menor es, mejor predice el modelo ese conjunto de tokens.

!!! use-cases "Cuándo te será útil"
    - Comparar puntos de control del ajuste fino con el mismo texto reservado y la misma tokenización.
    - Comprobar si adaptar el modelo a manuales técnicos empeoró la predicción de consultas de soporte habituales.

Calcula la perplejidad por separado en manuales y consultas. Si tras el ajuste baja en los manuales y sube en las consultas, una cifra conjunta puede ocultar el deterioro.

!!! analogy "Analogía cotidiana"
    Intenta adivinar las palabras de una receta familiar, a medida que se revelan una por una. Después de «añadir sal», podrías esperar que aparezca la palabra «sabor». Una frase inusual puede sorprenderte aún más. La perplejidad resumiría cuán predecibles eran los tokens en todo el texto para el modelo. Una receta con las cantidades mezcladas puede seguir sonando perfectamente predecible.

**¿Por qué usamos la media geométrica?** Supongamos que en «Snow falls tonight» cada palabra ocupa un token. Los dos modelos reciben «Snow». ¿Cuál asigna mayor probabilidad a la continuación «falls tonight»?

Para calcular la perplejidad, anota las probabilidades que el modelo asigna a las palabras que aparecen en «Snow falls tonight». Aunque después de «Snow» el modelo espere «melts», anota la probabilidad que asigna a «falls». A continuación, muestra «Snow falls» a ambos modelos y anota la probabilidad que cada uno asigna a «tonight». Así los dos evalúan el mismo texto.

| Magnitud | Modelo `A` | Modelo `B` |
| --- | --- | --- |
| Probabilidad de «falls» después de «Snow» | 0.50 | 0.30 |
| Probabilidad de «tonight» después de «Snow falls» | 0.125 | 0.30 |
| Media aritmética | 0.3125 | 0.30 |
| Probabilidad de la continuación completa | 0.50 × 0.125 = 0.0625 | 0.30 × 0.30 = 0.09 |

En el modelo `A`, la media aritmética de las probabilidades de los dos tokens es más alta. Sin embargo, el modelo `B` asigna una probabilidad mayor a la continuación completa «falls tonight» después de «Snow». Para calcular la probabilidad de esa secuencia multiplicamos las probabilidades condicionales de sus tokens.

¿Qué probabilidad tendríamos que asignar a ambos tokens para obtener el mismo producto? Para `A` es `√0.0625 = 0.25` y para `B`, `√0.09 = 0.30`. Esta cantidad se llama **media geométrica**. Para n tokens, calcula la raíz enésima del producto.

La perplejidad es el inverso de esa media. Para `A` obtenemos `1 / 0.25 = 4` y para `B`, `1 / 0.30 ≈ 3.33`. En el [ejemplo de entrenamiento](#pretraining-next-token) obtenemos el mismo valor de 4 para `A` a partir de la pérdida media.

Para comparar directamente la perplejidad por token de dos modelos, utiliza el mismo texto y la misma tokenización. Si cambian los límites de los tokens, pueden cambiar tanto el número de factores del producto como el índice de la raíz.

**Relación con [Mirostat](#72-mirostat).** Si la información media de los tokens observados es H bits, la perplejidad es 2 elevado a H. Para saber si la respuesta es objetivamente correcta hace falta otra comprobación.

---
