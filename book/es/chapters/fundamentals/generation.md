# Cómo genera texto un modelo {#ii}

## 13. Inferencia {#13-inference}

**Inferencia** significa ejecutar un modelo entrenado. Durante la generación de texto estándar, el modelo realiza un paso hacia adelante con pesos fijos y produce logits para el siguiente token. El decodificador selecciona un token. Si la generación continúa, ese token se convierte en parte de la entrada para el siguiente paso.

**Dos medidas del rendimiento de la inferencia**

- **[Latencia](#15-latency-ttft-time-to-first-token){.term-link}** - ¿Cuánto tiempo se necesita para que se dé una respuesta?
- **[Throughput](#16-throughput-tokenssec){.term-link}** - ¿Cuántos tokens genera el modelo por segundo?

---

## 14. Procesamiento de la entrada y generación de tokens (prefill y decode) {#14-prefill-decode-phases}

Cuando se procesa una única solicitud al modelo de lenguaje, normalmente hay dos etapas involucradas [inferencia](#13-inference){.term-link}.

**Prefill.** El servidor procesa la solicitud de entrada. En el caso de un modelo que utiliza una caché de tipo KV, se guardan las claves y los valores. La «máscara causal» permite que el modelo procese varias posiciones de forma paralela, respetando el orden de los tokens. El servidor puede dividir una entrada larga en fragmentos más pequeños.

¿De dónde proviene el primer token de la respuesta? Al final de la pregunta, el modelo ya ha calculado las puntuaciones posibles para las continuaciones en la posición final de la pregunta. El decodificador selecciona el primer token. Por ejemplo, si la pregunta termina con «Snow falls», el primer token de la respuesta podría ser «tonight».

**Decodificación.** Si es necesario continuar con la respuesta, el modelo procesa el token seleccionado «tonight» utilizando la caché KV y devuelve puntuaciones para el segundo token de respuesta. El ciclo se repite una vez por token.

!!! analogy "Analogía cotidiana"
    En el examen, primero lees toda la pregunta. Luego, escribes tu respuesta, continuando desde donde dejaste. En el modelo utilizado para procesar la pregunta de entrada, existe una función llamada «prefill». Durante el proceso de «decode», la continuación de la respuesta se añade uno por uno, en forma de tokens.

En el diagrama [TTFT](#15-latency-ttft-time-to-first-token), se mide el tiempo que transcurre desde el envío de una solicitud hasta la recepción del primer token. Durante este período, existe tiempo de espera en la cola, transmisión de datos y procesamiento de los datos de entrada.

```text
solicitud → cola → prefill → primer token → decode → token → … → último token
|                  K/V de entrada           más pares K/V en cada paso      |
|←                      tiempo hasta la respuesta completa                 →|
```

---

## 15. Tiempo hasta el primer token (TTFT) y latencia de extremo a extremo {#15-latency-ttft-time-to-first-token}

- Bajo la categoría **Latencia**, nos referimos al tiempo que transcurre desde el momento en que se envía una solicitud hasta que el modelo recibe una respuesta completa.
- El **TTFT** (*time to first token*) mide cuánto tiempo espera el cliente desde que envía la solicitud hasta que recibe el primer token.

**Para los ingenieros de prompt:** Medir el tiempo necesario para obtener el primer token, TTFT, de forma separada para solicitudes cortas y largas. Compara una caché «frío» con una solicitud repetida, donde el servidor pueda reutilizar un prefijo que ya haya sido procesado anteriormente. Una cola larga puede hacer que el cliente espere incluso durante un breve tiempo.

---

## 16. Capacidad de procesamiento de un servidor de modelos de lenguaje {#16-throughput-tokenssec}

Distingue la tasa que cada cliente ve en comparación con el rendimiento total del servidor. Si cuatro clientes reciben 25 tokens por segundo, entonces el servidor ha entregado 100 tokens en ese segundo. Al comparar las ejecuciones, registra el número de solicitudes concurrentes y informa los números de tokens recibidos y emitidos por separado.

!!! analogy "Analogía cotidiana"
    Supongamos que hay cuatro estaciones de salida en la tienda. Cada estación maneja a un cliente por minuto. Cuatro clientes por minuto son el resultado total del funcionamiento de la tienda. Por supuesto, cada compra individual también toma un minuto para ser procesada.

**Conexión con [cuantización](#24-quantization-gguf-gptq-awq-exl2).** Reduce la cantidad de almacenamiento necesario para los pesos. Su impacto en la velocidad de procesamiento depende del hardware, del formato y de los núcleos de procesamiento disponibles.

---

## 17. Tamaño de lote y procesamiento continuo por lotes {#17-batch-size-continuous-batching}

El **tamaño del lote** se refiere al número de solicitudes que el servidor procesa juntos en este paso.

En **el procesamiento continuo**, el servidor puede aceptar una nueva solicitud mientras sigue procesando las demás. Supongamos que hay dos lugares disponibles. La solicitud `A` se completa después del segundo paso. La solicitud `B` toma cinco pasos para completarse, y la solicitud `C` está en espera. El punto indica un lugar libre.

```{.text .ascii-diagram role="img" aria-label="En un lote fijo, C espera hasta el paso seis, después de que A y B hayan terminado. Con el lote continuo, C toma el lugar de A en el paso tres, mientras que B sigue en funcionamiento."}
Paso          1 2 3 4 5 6 7 8

Lote fijo
Posición 1    A A . . . C C C
Posición 2    B B B B B . . .

Procesamiento continuo por lotes
Posición 1    A A C C C . . .
Posición 2    B B B B B . . .
```

La **API de lote asincrónico** permite enviar, por ejemplo, 10 000 tarjetas para su clasificación, con los resultados recibidos más adelante. La forma en que se distribuyen las operaciones de procesamiento dentro de este proceso está determinada por el servidor.

---

## 18. Decodificación especulativa con un modelo auxiliar {#18-speculative-decoding}

Se acelera el proceso de generación utilizando un «modelo preliminar» más pequeño, que genera rápidamente varios tokens candidatos. Luego, el modelo más grande verifica todos ellos de una sola vez.

!!! analogy "Analogía cotidiana"
    Imagina que tu asistente redacta rápidamente la carta. Tú, como experto, revisas el borrador y apruebas párrafos enteros de una sola vez, en lugar de dictar cada palabra por separado. Si el asistente comete algún error, tú lo corriges de inmediato.

En el descifrado especulativo, el algoritmo de verificación y corrección preserva la distribución de probabilidades del modelo objetivo. La velocidad de procesamiento depende de cuán rápido el modelo preliminar propone tokens y de cuántos tokens acepte el modelo objetivo. Si el modelo objetivo rechaza demasiadas propuestas, puede que no haya ningún aumento en la velocidad de procesamiento. [Leviathan et al., Speculative Decoding](https://arxiv.org/abs/2211.17192)

---

## 19. Cómo explorar varias continuaciones con la búsqueda en haz (beam search) {#19-beam-search}

La decodificación voraz conserva una única continuación. En cada paso, la búsqueda por haces mantiene **varias secuencias candidatas**, llamadas «haces» (beams). Amplía esas secuencias y conserva las mejor puntuadas. Al final elige la mejor de las que quedan. [Otras formas de elegir tokens](#sampling){.term-link}

!!! analogy "Analogía cotidiana"
    Al resolver un problema de ajedrez, se puede realizar una sola jugada y luego considerarse solo esa jugada. Alternativamente, después de cada jugada, se pueden mantener tres posibles soluciones en consideración, y se pueden explorar sus desarrollos posteriores. En el segundo caso, la lista de posibles soluciones se actualiza en cada paso. Así funciona la búsqueda por haz, con un ancho de haz de tres.

Almacenar y comparar múltiples prefijos requiere recursos de memoria y computación adicionales. Si el resultado es adecuado para la traducción o para diálogos, esto se determina mediante la prueba con ejemplos de la tarea en cuestión.

---

## 20. Probabilidad de un token y su logaritmo (logprob) {#20-token-probability-log-probability}

En cada paso, el modelo asigna a cada token una puntuación. Estas puntuaciones se llaman [logits](#logits). Para elegir el token permitido con mayor puntuación basta con compararlas. Para muestrear al azar, el decodificador convierte las puntuaciones de los candidatos que quedan en una distribución de probabilidad.

La **probabilidad de un token** es la probabilidad condicional de que aparezca a continuación, dado el prompt y la parte de la respuesta generada hasta ese momento. Ambos forman el prefijo. Comprueba en qué momento se midió la probabilidad. El filtro top-K, por ejemplo, cambia la distribución. En el [experimento sobre la posición de una regla en el prompt](#_13) registramos las puntuaciones antes de aplicar los filtros.

El logaritmo de la probabilidad condicional de un token se llama **logprob** (del inglés log-probability). Con logaritmos naturales, si `p = 10⁻⁶`, se obtiene `ln(p) ≈ −13.82`. Para `10⁻⁷`, el resultado es aproximadamente `−16.12`. En base 10, los valores correspondientes son −6 y −7. Comprueba la base antes de comparar los valores. Para calcular el logaritmo del producto de las probabilidades de varios pasos consecutivos, basta con sumar sus logaritmos.

La probabilidad de que la respuesta empiece por el token `A` seguido del token `B` es `P(A | input) × P(B | input, A)`. Si además exigimos que el modelo genere el token de fin de secuencia (EOS) justo después de `B`, multiplicamos el resultado por `P(EOS | input, A, B)`. Que el servidor interrumpa la generación al alcanzar el límite de longitud es un suceso distinto.

!!! analogy "Analogía cotidiana"
    Imagina dos mapas con las mismas rutas. Uno indica las distancias en millas y el otro en kilómetros. Las cifras cambian, pero la ruta más larga sigue siendo la misma. Con los logaritmos naturales y los de base 10 ocurre algo parecido. En ambas escalas, al token más probable le corresponde el valor más alto.

Si el modelo asigna una probabilidad alta a «entregado», significa que esa palabra encaja bien como continuación del texto. Para saber si un pedido concreto llegó a su destino, consulta los registros del servicio de reparto.

---
