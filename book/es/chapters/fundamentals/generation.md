# Cómo genera texto un modelo {#ii}

## 13. Inferencia {#13-inference}

**Inferencia** significa ejecutar un modelo entrenado. Durante la generación de texto estándar, el modelo realiza un paso hacia adelante con pesos fijos y produce logits para el siguiente token. El decodificador selecciona un token. Si la generación continúa, ese token se convierte en parte de la entrada para el siguiente paso.

**Dos medidas del rendimiento de la inferencia**

- **[Latencia](#15-latency-ttft-time-to-first-token){.term-link}** - ¿Cuánto tiempo se necesita para que se dé una respuesta?
- **[Throughput](#16-throughput-tokenssec){.term-link}** - ¿Cuántos tokens genera el modelo por segundo?

---

## 14. Procesamiento de la entrada y generación de tokens (prefill y decode) {#14-prefill-decode-phases}

Cuando se procesa una única solicitud al modelo de lenguaje, normalmente hay dos etapas involucradas [inferencia](#13-inference){.term-link}.

!!! use-cases "Cuándo te será útil"
    - Averiguar por qué añadir documentos retrasa el primer token de respuesta.
    - Elegir qué medir si la respuesta empieza enseguida pero el informe tarda un minuto en completarse.

**Prefill.** El servidor procesa la solicitud de entrada. En el caso de un modelo que utiliza una caché de tipo KV, se guardan las claves y los valores. La «máscara causal» permite que el modelo procese varias posiciones de forma paralela, respetando el orden de los tokens. El servidor puede dividir una entrada larga en fragmentos más pequeños.

¿De dónde proviene el primer token de la respuesta? Al final de la pregunta, el modelo ya ha calculado las puntuaciones posibles para las continuaciones en la posición final de la pregunta. El decodificador selecciona el primer token. Por ejemplo, si la pregunta termina con «Snow falls», el primer token de la respuesta podría ser «tonight».

**Decodificación.** Si es necesario continuar con la respuesta, el modelo procesa el token seleccionado «tonight» utilizando la caché KV y devuelve puntuaciones para el segundo token de respuesta. El ciclo se repite una vez por token.

!!! analogy "Analogía cotidiana"
    En un examen, primero lees toda la pregunta y luego escribes la respuesta palabra por palabra. El modelo procesa la entrada durante la fase de prefill. En la de decode amplía la respuesta token a token.

En el diagrama, el [TTFT](#15-latency-ttft-time-to-first-token) abarca desde el envío de la solicitud hasta la recepción del primer token. Incluye la espera en la cola, la transferencia de datos y el procesamiento de la entrada.

```text
solicitud → cola → prefill → primer token → decode → token → … → último token
|                  K/V de entrada           más pares K/V en cada paso      |
|←               TTFT                  →|
|←                      tiempo hasta la respuesta completa                 →|
```

---

## 15. Tiempo hasta el primer token (TTFT) y latencia de extremo a extremo {#15-latency-ttft-time-to-first-token}

Imagina que la aplicación muestra las instrucciones a medida que se generan. El cliente ve el principio casi al instante y espera ocho segundos más hasta el último paso. Su experiencia se describe con dos medidas.

!!! distinction "Conceptos que suelen confundirse"
    - El **tiempo hasta el primer token (TTFT)** va del envío de la solicitud a la recepción del primer token. Si llega a los 0,4 segundos, el TTFT es de 0,4 segundos.
    - La **latencia** se mide aquí desde ese mismo envío hasta recibir la respuesta completa. Si faltaban 8 segundos tras el primer token, el total es `0,4 + 8 = 8,4` segundos.

**Para quienes diseñan prompts.** Mide el tiempo hasta el primer token (TTFT) por separado con prompts cortos y largos. En cada caso, compara una primera solicitud con la caché vacía y una repetición que permita reutilizar el prefijo ya procesado. Incluso con un prompt breve, el cliente puede esperar mucho si la cola es larga.

---

## 16. Capacidad de procesamiento de un servidor de modelos de lenguaje {#16-throughput-tokenssec}

El rendimiento mide cuánto trabajo realiza el servidor por unidad de tiempo. Al generar texto suele expresarse en tokens de salida por segundo.

!!! analogy "Analogía cotidiana"
    Supongamos que hay cuatro estaciones de salida en la tienda. Cada estación maneja a un cliente por minuto. Cuatro clientes por minuto son el resultado total del funcionamiento de la tienda. Por supuesto, cada compra individual también toma un minuto para ser procesada.

Indica la concurrencia y cuenta por separado los tokens de entrada y salida. Para medir la velocidad de una respuesta, cuenta solo sus tokens durante el mismo intervalo.

!!! misconception "Error frecuente"
    «Si el servidor genera 100 tokens por segundo, cada usuario recibe 100 tokens por segundo».

    Si cuatro clientes reciben 25 tokens cada uno en un segundo, el servidor entrega `4 × 25 = 100` tokens de salida/s. A cada cliente le llegan 25 tokens/s.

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

!!! distinction "Conceptos que suelen confundirse"
    - Un **lote del servidor** agrupa solicitudes que el modelo procesa juntas en un paso. Su composición puede cambiar en cada paso.
    - Una **Batch API asíncrona** permite enviar, por ejemplo, 10 000 fichas para clasificar y recoger los resultados después. El servidor decide cuántas procesa a la vez.

---

## 18. Decodificación especulativa con un modelo auxiliar {#18-speculative-decoding}

En la decodificación especulativa, un modelo borrador pequeño propone varios tokens y el principal verifica toda la secuencia en una pasada.

!!! use-cases "Cuándo te será útil"
    - Probar si un segundo modelo pequeño acelera las respuestas largas.
    - Investigar por qué la misma técnica acelera mucho el autocompletado de código y apenas ayuda en el chat.

En el descifrado especulativo, el algoritmo de verificación y corrección preserva la distribución de probabilidades del modelo objetivo. La velocidad de procesamiento depende de cuán rápido el modelo preliminar propone tokens y de cuántos tokens acepte el modelo objetivo. Si el modelo objetivo rechaza demasiadas propuestas, puede que no haya ningún aumento en la velocidad de procesamiento. [Leviathan et al., Speculative Decoding](https://arxiv.org/abs/2211.17192)

!!! analogy "Analogía cotidiana"
    Imagina que tu asistente redacta rápidamente la carta. Tú, como experto, revisas el borrador y apruebas párrafos enteros de una sola vez, en lugar de dictar cada palabra por separado. Si el asistente comete algún error, tú lo corriges de inmediato.

**Cómo medir la aceleración.** Prueba las mismas solicitudes con y sin borrador. Mantén fijos el modelo principal, el hardware, la selección de tokens y la concurrencia. Repite tras el calentamiento. En cada modo divide los tokens emitidos por el tiempo de generación. Incluye la propuesta y la verificación y excluye el procesamiento de la entrada.

Supón que emitir 240 tokens lleva 12 segundos sin borrador y 8 con él. La velocidad pasa de 20 a 30 tokens/s, un factor de `30 / 20 = 1,5`. Si el modelo principal acepta 180 de 300 tokens propuestos, la tasa de aceptación es `180 / 300 = 60 %`. La salida incluye también tokens elegidos por el propio modelo principal. Compara ambas métricas por separado en código y chat. Una aceptación alta por sí sola no demuestra una aceleración.

---

## 19. Cómo explorar varias continuaciones con la búsqueda en haz (beam search) {#19-beam-search}

La decodificación voraz conserva una única continuación. En cada paso, la búsqueda por haces mantiene **varias secuencias candidatas**, llamadas «haces» (beams). Amplía esas secuencias y conserva las mejor puntuadas. Al final elige la mejor de las que quedan. [Otras formas de elegir tokens](#sampling){.term-link}

!!! analogy "Analogía cotidiana"
    Al resolver un problema de ajedrez, se puede realizar una sola jugada y luego considerarse solo esa jugada. Alternativamente, después de cada jugada, se pueden mantener tres posibles soluciones en consideración, y se pueden explorar sus desarrollos posteriores. En el segundo caso, la lista de posibles soluciones se actualiza en cada paso. Así funciona la búsqueda por haz, con un ancho de haz de tres.

Guardar y comparar varios prefijos consume más memoria y cómputo. Mide con qué frecuencia esas alternativas mejoran la respuesta.

!!! use-cases "Cuándo te será útil"
    - Ver si mantener alternativas reduce las negaciones omitidas al traducir instrucciones breves.
    - Elegir el ancho del haz al reconocer palabras de sonido parecido que se distinguen por el final de la frase.

Traduce las mismas instrucciones con selección voraz y con un haz de ancho 4. Marca antes dónde la negación cambia la acción. Compara el número de negaciones omitidas, la latencia y el pico de memoria.

---

## 20. Probabilidad de un token y su logaritmo (logprob) {#20-token-probability-log-probability}

En cada paso, el modelo asigna a cada token una puntuación. Estas puntuaciones se llaman [logits](#logits). Para elegir el token permitido con mayor puntuación basta con compararlas. Para muestrear al azar, el decodificador convierte las puntuaciones de los candidatos que quedan en una distribución de probabilidad.

La **probabilidad de un token** es la probabilidad condicional de que aparezca a continuación, dado el prompt y la parte de la respuesta generada hasta ese momento. Ambos forman el prefijo. Comprueba en qué momento se midió la probabilidad. El filtro top-K, por ejemplo, cambia la distribución. En el [experimento sobre la posición de una regla en el prompt](#_13) registramos las puntuaciones antes de aplicar los filtros.

El logaritmo de la probabilidad condicional de un token se llama **logprob** (del inglés log-probability). Con logaritmos naturales, si `p = 10⁻⁶`, se obtiene `ln(p) ≈ −13.82`. Para `10⁻⁷`, el resultado es aproximadamente `−16.12`. En base 10, los valores correspondientes son −6 y −7. Comprueba la base antes de comparar los valores. Para calcular el logaritmo del producto de las probabilidades de varios pasos consecutivos, basta con sumar sus logaritmos.

!!! analogy "Analogía cotidiana"
    Imagina dos mapas con las mismas rutas. Uno indica las distancias en millas y el otro en kilómetros. Las cifras cambian, pero la ruta más larga sigue siendo la misma. Con los logaritmos naturales y los de base 10 ocurre algo parecido. En ambas escalas, al token más probable le corresponde el valor más alto.

La probabilidad de que la respuesta empiece por el token `A` seguido del token `B` es `P(A | input) × P(B | input, A)`. Si además exigimos que el modelo genere el token de fin de secuencia (EOS) justo después de `B`, multiplicamos el resultado por `P(EOS | input, A, B)`. Que el servidor interrumpa la generación al alcanzar el límite de longitud es un suceso distinto.

!!! misconception "Error frecuente"
    «Si la probabilidad del token “entregado” es 0,98, hay un 98 % de probabilidad de que se haya entregado el pedido».

    El 0,98 se refiere a cómo continuará el texto dada la solicitud. Para confirmar una entrega concreta consulta el registro del transportista.

---
