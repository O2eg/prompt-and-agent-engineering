# Modelos de lenguaje en producción {#vi-modern}

En su primer paso, empieza por [Comparación de dos versiones de un prompt](#eval-paired-holdout). Las secciones restantes le ayudarán cuando elija un modelo y se prepare para lanzar la aplicación.

## 51. Modelos de razonamiento y consumo de tokens {#51-reasoning-models}

Un modelo de razonamiento puede utilizar tokens adicionales para los pasos intermedios antes de producir una respuesta final. Lo que la aplicación puede ver depende de la API del servicio. Por ejemplo, en modo de pensamiento, la API de DeepSeek devuelve `reasoning_content` y `content` por separado. Otras API pueden devolver solo la respuesta o incluir un breve resumen del razonamiento. [DeepSeek API modo de pensamiento](https://api-docs.deepseek.com/guides/thinking_mode/) y [razonamiento en la API de OpenAI](https://developers.openai.com/api/docs/guides/reasoning/).

!!! use-cases "Cuándo te será útil"
    - Averiguar por qué se cobraron más tokens de los que aparecen en una respuesta breve.
    - Medir cuánto tarda en aparecer la respuesta visible si el servicio envía antes el razonamiento intermedio.

Si la API devuelve resultados intermedios y la respuesta final en campos separados, lee el JSON del campo que contiene la respuesta final (por ejemplo, `content`). Para evaluar la latencia, mida el tiempo que el usuario tarda en esperar que se devuelva esa respuesta específica.

### Cómo fijar un presupuesto de tokens de razonamiento {#51-thinking-budget}

Algunas API permiten especificar un presupuesto para el razonamiento en tokens. Otras ofrecen un nivel de esfuerzo o un modo de conmutación. El modelo determina qué valores son válidos, qué significan y cómo el servicio factura por ellos. Establecer el valor en 0 no desactiva universalmente el razonamiento.

| ¿Qué se puede modificar en el experimento? | ¿Qué medir? |
| --- | --- |
| Presupuestos de tokens de razonamiento más bajos y más altos | Exactitud en las mismas tareas, tiempo de respuesta y consumo de tokens |
| Se activa y se desactiva el modo de razonamiento, si ambos ajustes están disponibles. | Porcentaje de tareas resueltas, tiempo de respuesta y número de respuestas incompletas |
| Límite de tokens de salida | Después de contar los tokens, ¿hay espacio para la respuesta final? |

### Cuándo usar un modelo de razonamiento {#51-when-reasoning}

| Tarea | Cómo comparar los modos |
| --- | --- |
| Matemáticas y código | Verifica el resultado final mediante cálculos o pruebas, y compara el coste de la solución obtenida. |
| Planificación | Establece límites de antemano y verifica si el plan propuesto realmente cumple con esos límites. |
| Extracción y clasificación | Comencemos con el modo simple. Compararemos los errores y los ejemplos ambiguos para ver si existe alguna razón para el retraso adicional. |

Especifica en el prompt los datos de entrada, la tarea y un resultado que puedas comprobar. Una explicación larga puede diferir del cálculo que hizo el modelo. Para verificar la respuesta, suele ser más útil pedir un paso concreto, como la fórmula utilizada o el pasaje del documento en el que se basa la conclusión.

---

## 52. Modelos multimodales {#52-multimodal}

El modelo multimodal puede manejar **varios tipos de datos de entrada**, como texto e imágenes. El tipo de datos que la aplicación puede transmitir directamente depende del modelo y del formato de solicitud soportado por la API del servicio. Al cargar un PDF, la aplicación puede transmitir los modelos de las páginas de imágenes, el texto extraído, o ambas representaciones.

### Cómo se convierten las imágenes en tokens {#52-image-tokens}

El modelo recibe representaciones numéricas de la imagen. Para calcular la carga, un modelo puede tener en cuenta los parches dentro de la cuadrícula, mientras que otro modelo puede considerar las piezas después del escalado y el nivel de detalle. El coste de tener la misma captura de pantalla puede variar. [Ejemplos de cálculos para modelos de OpenAI](https://developers.openai.com/api/docs/guides/images-vision)

Para evaluar la puntuación en términos de reconocimiento de etiquetas, se toma una fotografía y una pregunta relacionada con el texto pequeño. Para la versión del modelo seleccionado, se comparan los niveles de detalle aceptables. Para cada nivel de detalle, se registra el tamaño de la imagen en píxeles y el número de tokens utilizados, según las estadísticas de la API. Se compara la etiqueta reconocida con la etiqueta que aparece en la etiqueta de la cámara. Esto permitirá una evaluación específica para esta cámara y esta tarea.

!!! analogy "Analogía cotidiana"
    Para determinar el color de la caja, es suficiente utilizar una imagen general. Sin embargo, para leer el número de serie, es necesario tener una vista de primer plano de la etiqueta. El coste del procesamiento depende de cómo el servicio maneje la imagen. El nivel de detalle requerido para leer el número de serie determina la complejidad del procesamiento.

### Cómo redactar prompts para tareas multimodales {#52-multimodal-prompting}

Si la solicitud incluye una imagen, ayuda al modelo a localizar e interpretar los datos que te interesan.

- **Indica dónde mirar.** «Extrae los datos de la tabla de la esquina superior derecha» ayuda a localizar la información mejor que «Extrae los datos».
- **Describe qué aparece en la imagen.** «En esta captura hay un error en el código. Localiza la línea que lo contiene». Así diriges la atención del modelo al código entre todos los elementos de la interfaz.
- **Precisa qué dato necesitas.** De una misma etiqueta puedes extraer el código del producto, el precio o la fecha de caducidad. Indica qué campo te interesa y qué debe devolver el modelo si no consigue leerlo.
- **Ten en cuenta las limitaciones.** Los modelos de visión pueden tener dificultades para leer letra pequeña, confundir cifras o contar mal los objetos de una imagen. Si necesitas mucha exactitud al extraer texto, considera utilizar una herramienta especializada de reconocimiento óptico de caracteres (OCR).

Antes de procesar un lote, mide cuántos tokens consumen algunas imágenes representativas de tu aplicación. Usa el tamaño, el nivel de detalle y la versión del modelo previstos para el lote. Con esos datos podrás [estimar el coste](#56-token-economics).

### Cómo trabajar con audio y vídeo {#52-audio-video data-toc-label="Codificadores de audio, vídeo e imágenes"}

El servicio puede recibir audio de forma directa, o puede reconocer el habla y luego transmitir el texto en formato digital. Al procesar videos, factores como la duración, la resolución y la presencia de un sonido de fondo son importantes. Los episodios que se omiten entre los fotogramas no serán reconocidos por el modelo.

Para calcular los costes, verifica las unidades de precios de la versión específicamente elegida, y compáralas con los datos presentados en el informe sobre las solicitudes reales. Lleva consigo la versión del modelo, la fecha y los parámetros del muestreo seleccionado. No existe una forma universal para convertir minutos de video o audio en tokens de texto.

---

## 53. Evaluación de las respuestas del modelo {#53-evals}

Las evaluaciones sistemáticas (evals) sirven para comprobar cómo funcionan los prompts y cómo responde el modelo en una serie de casos de prueba. Un [benchmark](#29-benchmark-mmlu-humaneval-gsm8k){.term-link} de uso general permite comparar modelos. Con tus propias evaluaciones puedes medir cómo funciona *tu sistema* en *las tareas que te interesan*.

Compara dos prompts bajo las mismas consultas de clientes. Así, podrás ver, por ejemplo, que el modelo está volviéndose más preciso en la respuesta a preguntas relacionadas con la entrega, pero comete más errores cuando se trata de devoluciones. Lleva un registro de las respuestas esperadas para cada consulta, así como de la versión del script de prueba y ejemplos de los errores cometidos.

### Comparación por pares de prompts con un conjunto de datos reservado {#eval-paired-holdout}

Supongamos que estás determinando el orden de los bloques para el clasificador de solicitudes. En el **conjunto de desarrollo**(dev), puedes analizar los errores, modificar las instrucciones y seleccionar ejemplos relevantes. El **conjunto de control** debe abrirse después de haber elegido las opciones finales y los criterios de éxito. Mantén la secuencia de mensajes de un cliente por solicitud, junto con sus copias relacionadas, en un mismo grupo durante el proceso de división. De lo contrario, el resultado del proceso podría parecer exitoso debido a casos que ya has manejado. Si quieres evaluar el rendimiento en futuras solicitudes, utiliza un período posterior para la evaluación.

Antes de cada lanzamiento, realiza el mismo conjunto de **pruebas de regresión**. Actualiza estas pruebas a medida que encuentre errores. Por ejemplo, agrega una entrada para el problema en el que las tiendas tuvieron problemas ayer. En la próxima versión del código, se indicará si el mismo error ha sido corregido de nuevo.

Supongamos que un modelo indica el estado de un pedido proveniente de una tienda incorrecta en una prueba realizada. Una vez que investigues el error y revisa el prompt, agrega la solicitud original y el estado correcto a tu conjunto de datos de regresión. El equipo ahora ha utilizado ese resultado para elegir un cambio adecuado. Para una evaluación independiente, utiliza un conjunto de incidencias nuevas, que nadie involucrado en la revisión haya examinado.

```{.text .ascii-diagram role="img" aria-label="Revisa el prompt y verifica si hay regresiones en el conjunto de desarrollo. Utiliza el conjunto reservado solo después de arreglar las versiones candidatas."}
Agrupar las incidencias casi idénticas antes de dividir los datos
  |
  +--> Desarrollo: ajustar el prompt <-----------+
  |          |                            |
  |          v                            |
  |    ¿Pasa la regresión? -- no ---------+
  |          |
  |          v sí
  |    Fijar los prompts A y B y el criterio de éxito
  |          |
  v          v
Reserva --> comparar A y B con las mismas incidencias
```

**Comparación pareada.** Envía cada consulta al mismo modelo dos veces, una con el prompt anterior y otra con el nuevo. Mantén la misma configuración y compara cada respuesta con la referencia. Decide de antemano cómo puntuar las respuestas que el programa no pueda interpretar. En este ejemplo cuentan como errores. Cada una de las 100 consultas independientes se contabiliza en una sola fila de la tabla.

| Resultados para dos preguntas relacionadas con la misma incidencia. | Número de incidencias | Cambio en las respuestas correctas |
| --- | ---: | ---: |
| Ambos son correctos. | 70 | 0 |
| Ambos son incorrectos. | 10 | 0 |
| El nuevo prompt corrigió un error. | 15 | +15 |
| El nuevo «prompt» introdujo un error. | 5 | −5 |

De 100 consultas, el prompt anterior acertó `70 + 5 = 75` y el nuevo `70 + 15 = 85`. La exactitud subió del 75 % al 85 %, una mejora de **10 puntos porcentuales**.

!!! misconception "Error frecuente"
    «Diez aciertos más significan que el nuevo prompt corrigió exactamente diez errores».

    Supón que el nuevo prompt corrige 15 errores y añade 5 en las mismas 100 consultas. La ganancia neta es de `15 − 5 = 10` aciertos. Examina los cinco errores nuevos. En moderación, las aprobaciones indebidas podrían superar el límite del [criterio de aceptación](#task-acceptance).

**Recorrido rápido · 2/5** · [Descubre dónde desapareció ese pasaje →](#rag-evidence)

### Cómo evaluar el propio conjunto de pruebas {#eval-verifier-quality}

Una puntuación alta en un ejercicio de programación solo es útil si las pruebas comprueban el comportamiento exigido. Elige varias soluciones aceptadas y rechazadas. Anota qué prometía el enunciado y contrasta cada solución con esos requisitos sin mirar la puntuación. Examina en especial las dos soluciones rechazadas. Puede que una implementación correcta se haya descartado por una restricción sobre la estructura interna que el enunciado omitía. También puede haberse aceptado una solución incorrecta si todas las pruebas usaban la misma combinación de datos, por ejemplo, un único número de pedido en dos tiendas. [Prueba con el mismo número en dos tiendas](#agent-independent-verification)

Esto también aplica a las pruebas públicas. En la auditoría de la versión de código abierto de SWE-bench Pro (con 731 tareas), los autores estimaron que la proporción de tareas problemáticas era aproximadamente del 30 %. Las razones incluyeron requisitos de prueba demasiado estrictos y requisitos difíciles de cumplir. Esta evaluación es aplicable al conjunto de tareas que se investigaron. Para su propio conjunto de tareas, analiza los casos específicos, documenta las especificaciones, las pruebas y los entornos involucrados. Si solo los métodos de prueba han cambiado, reevalúe las versiones existentes de las soluciones e indique qué evaluaciones han cambiado y por qué. [Auditoría SWE-bench Pro](https://openai.com/index/separating-signal-from-noise-coding-evaluations/)

!!! analogy "Analogía cotidiana"
    Si las básculas indican un peso incorrecto para el paquete, tanto el propio paquete como las básculas deben ser revisadas. Estas básculas están equipadas con pesos de masa conocida, incluyendo dos pesos combinados. Esto permite identificar el dispositivo que pesa correctamente los pesos ligeros, pero que calcula incorrectamente los pesos de las cargas más pesadas. En este conjunto de herramientas de prueba, estos pesos son soluciones con comportamiento previamente verificado.

Para la primera comparación de las instrucciones dadas, es suficiente comparar las respuestas de ambas versiones con los puntos de referencia. También es importante identificar los casos en los que solo una de las versiones cometió errores. Si la decisión de lanzar el producto depende del beneficio que obtiene una de las versiones, entonces [la puntuación de la desviación](#eval-statistics) es útil. Para asignar puntos a las respuestas correctas, utiliza los [criterios del juez](#53-eval-rubrics).

### Métodos para evaluar las respuestas del modelo {#53-eval-types}

Primero, decide qué constituye la respuesta correcta. Para la etiquetación de una categoría, es necesario que haya una coincidencia exacta con el estándar de referencia. En el caso del programa generado, a menudo es más importante cómo se comporta en los datos de prueba.

| Tipo | Método | ¿Cuándo debemos utilizarlo? | Ejemplo cotidiano |
| --- | --- | --- | --- |
| **Coincidencia exacta** | La respuesta coincide exactamente con la referencia. | Clasificación y extracción de datos | Pregunta de opción múltiple, donde la respuesta correcta es `B`. |
| **Métricas de procesamiento del lenguaje natural** (BLEU, ROUGE, F1 por token) | Comparan palabras o secuencias de tokens con un texto de referencia. | Resumen, traducción y extracción de datos | «Se admiten devoluciones» y «No se admiten devoluciones» comparten casi todas las palabras, pero significan cosas opuestas. |
| **Ejecución del código** | Ejecutar el código contra un conjunto de pruebas | Generación de código | El programa debe pasar todas las pruebas unitarias. |
| **LLM como evaluador** | Otro modelo evalúa la respuesta. | Preguntas abiertas y calidad de la escritura | Un editor revisa el artículo escrito por un reportero. |
| **Human Evaluación** | La gente evalúa las respuestas. | Validación final y casos disputados | Un grupo de discusión prueba un producto. |

### Cómo usar un modelo de lenguaje como juez (LLM-as-a-judge) {#53-llm-as-judge}

Puedes pedirle a un modelo de lengua extranjera, como ChatGPT o Claude, que evalúe una respuesta. Dale al juez la pregunta original, la respuesta que se está revisando, los hechos relevantes y una escala de puntuación para la evaluación. Pídele que aplique esa escala y explica su veredicto. Esto te permite comparar las respuestas del mismo modelo bajo diferentes prompts.

!!! use-cases "Cuándo te será útil"
    - Comparar respuestas que admiten muchas formulaciones y para las que la coincidencia literal aporta poco.
    - Enviar a revisión humana las respuestas en las que el juez detecte contradicciones entre lo prometido al cliente y el registro del pedido.

**Fuentes de sesgo en la evaluación de respuestas**

- **Parcialidad en la expresión de las respuestas.** Un juez puede preferir una respuesta más larga, incluso cuando esta no aporta ninguna información útil.
- **Parcialidad en la evaluación.** Un juez puede favorecer la primera o la segunda respuesta, independientemente de su calidad. Se debe aleatorizar cuál respuesta será la primera en cada par. Si una decisión de publicación depende de una comparación, se debe mostrar al juez el mismo par de respuestas en orden inverso. Se puede pedir a un revisor humano que investigue si el ganador cambia.
- **Preferencia propia.** En los experimentos realizados por Panickssery y sus colegas en 2024, algunos modelos otorgaron puntuaciones más altas a sus propias respuestas, incluso cuando los revisores humanos calificaron las respuestas de los demás de manera similar. Una sola familia de modelos no es suficiente para establecer este efecto. Para tu propio trabajo, compara los veredictos del juez con las calificaciones humanas independientes, agrupando las respuestas según el modelo que las generó.

!!! analogy "Analogía cotidiana"
    Imagina que, al probar dos tazas de té, alguien prefiere la primera. Cambias las tazas de sitio y vuelve a elegir la primera. Ahora ha ganado otro té. Antes de cambiar de proveedor, averigua cuánto influye el orden de presentación en la elección.

### Cómo organizar un proceso de evaluación {#53-eval-practice}

1. **Recopila los ejemplos marcados, junto con sus respuestas esperadas.** Incluye casos frecuentes y excepcionales, entradas vacías, así como tipos de errores críticos. Elegir el tamaño del muestreo en función de la exactitud deseada y de la frecuencia de los casos raros.
2. **Elige las métricas.** Si moderas reseñas, calcula por separado qué proporción de las decisiones fue correcta (exactitud), qué proporción de los bloqueos estaba justificada (precisión) y qué proporción de las infracciones logró detectar el filtro (exhaustividad).
3. **Automatiza la ejecución de los ejemplos de prueba.** Escribe un script que envíe cada solicitud al modelo, compara la respuesta con el punto de referencia y calcula las métricas correspondientes. Guarda tanto los resultados finales como las respuestas para cada ejemplo.
4. **Guarda los resultados de la combinación original de prompt y modelo.** Cuando cambies el prompt o el modelo, vuelve a ejecutar los mismos escenarios y compara las respuestas.
5. **Guarda los errores confirmados en el conjunto de datos de regresión.** Después de realizar las correcciones a los ejemplos conocidos, verifica los resultados también en otros conjuntos de datos, que se encuentran en un estado más avanzado de procesamiento.

## 54. Cómo afecta la posición de los datos relevantes a la respuesta (Lost in the Middle) {#54-lost-in-middle}

En el estudio *Lost in the Middle*, los investigadores cambiaron la posición del documento relevante en una tarea de preguntas y respuestas y la del par buscado en una tarea de consulta por clave. En varios modelos, situar la información en medio de una entrada larga redujo la exactitud. La magnitud del efecto dependía del modelo y de la tarea. Estas mediciones no bastan para atribuir el efecto a cabezas de atención concretas. [Liu et al., Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)

!!! use-cases "Cuándo te será útil"
    - Averiguar por qué el modelo acierta con un documento y falla al añadir otros.
    - Probar si influye el orden de los fragmentos recuperados cuando todos caben en la solicitud.

**Cómo probar su canal de procesamiento RAG.** Toma una pregunta con una respuesta conocida, junto con un conjunto de documentos, donde solo un documento contiene la respuesta. Coloca el documento que contiene la respuesta al principio, luego a media lista, y finalmente al final de la lista de documentos en el prompt. Mantén la pregunta en la misma posición relativa a la lista de documentos. Repite este proceso con varias preguntas y contextos diferentes. Verifica si cada opción encaja dentro del rango de respuestas posibles, y compara la proporción de respuestas correctas para cada posición. Para organizar las instrucciones en el clasificador, se necesita un [experimento separado](#2).

---

## 55. Cómo dividir una tarea en una cadena de prompts {#55-prompt-chaining}

La concatenación de prompts divide una tarea compleja en **una secuencia de pasos sencillos**. Cada paso se ejecuta en una llamada independiente al modelo. La salida de una llamada se convierte en la entrada para la siguiente.

!!! analogy "Analogía cotidiana"
    Imagina que una persona mide las dimensiones de las cortinas, otra persona corta el tejido, y una tercera persona cose las bordes juntas. Si las medidas indicadas en el primer registro son incorrectas, entonces los pasos siguientes llevarán a la creación de cortinas inadecuadas. Verificar las medidas antes del corte ahorra trabajo, pero también requiere tiempo.

**¿Por qué dividir una tarea en pasos?**

- **Cada paso tiene su propio resultado.** Por ejemplo, antes de preparar el informe de ventas, es necesario comparar las cantidades que el modelo ha extraído de los registros contables con las cantidades mencionadas en los documentos originales.
- **Cada paso puede ser verificado por separado.** Si el resultado final es incorrecto, verifica qué números recibió el modelo en el paso anterior, y compruegue si esos números coinciden con las sumas indicadas en los registros contables. Si ocurre un error antes de eso, vuelve al punto en el que se produjo la primera discrepancia. Soluciona ese problema, y luego realiza todo el proceso nuevamente.
- **Puedes utilizar diferentes modelos.** Los modelos más económicos son adecuados para tareas simples, mientras que los modelos más potentes son ideales para tareas complejas.
- **Entre las llamadas al modelo, puede verificar los datos intermedios.** Por ejemplo, antes de calcular los ingresos, asegúrate de que cada cantidad esté acompañada de la moneda correspondiente.

### Cómo enlazar varias llamadas al modelo {#55-patterns}

Si la aplicación resuelve el problema con solo unas pocas llamadas al modelo, el orden de estas llamadas depende de los pasos que utilicen los resultados de las llamadas anteriores. Por ejemplo, se puede determinar el tono de la revisión y extraer los nombres de ella de forma independiente. Para preparar un resumen basado en estos resultados, es necesario esperar a ambas respuestas.

| Patrón | Descripción | Ejemplo |
| --- | --- | --- |
| **Cadena Secuencial** | Los pasos se ejecutan en secuencia. | Extraer datos → Clasificar → Generar una respuesta |
| **Cadena Condicional** | El siguiente paso depende del resultado del paso anterior. | Determinar el idioma → (si es ruso, entonces traducirlo) → Clasificar |
| **Cadena paralela** | Se llevan a cabo varios pasos simultáneamente, y los resultados se combinan entre sí. | Análisis de la tonalidad + Extracción de los elementos esenciales → Informe final |
| **Cadena iterativa** | Se repite un paso con ajustes. | Prepara un borrador → Comprueba si cumple los requisitos → Corrige las omisiones sin superar el número de intentos acordado. |

### MapReduce para documentos largos {#55-map-reduce}

Cuando el documento no puede ser colocado en la [ventana de contexto](#11-context-window){.term-link}, se utiliza el patrón Map-Reduce.

1. **División:** El documento está dividido en secciones, las cuales se colocan dentro del contexto correspondiente.
2. **Procesamiento (Mapa):** Cada canal se procesa mediante una llamada separada (de forma simultánea).
3. **Combinación (Reducción):** Los resultados de todas las llamadas se agregan en el prompt final.

```text
capítulos → resumir cada uno con números de sección → ¿caben todos los resúmenes?
                                                      ├─ sí → combinar y cotejar
                                                      │       con el original
                                                      └─ no → resumir por grupos
                                                              y repetir
```

!!! analogy "Analogía cotidiana"
    Cuenta las ocurrencias de la palabra «presupuesto» en un informe de 500 páginas. Distribuye las páginas entre los lectores de manera que no se superpongan entre sí. Luego, pídele a cada lector que cuente las ocurrencias de esta palabra en sus respectivas páginas. Después de eso, suma estos números juntos. Los lectores pueden trabajar simultáneamente. Si necesitas determinar las razones del exceso de gastos, entonces, en el último paso, debe comparar las explicaciones de los diferentes capítulos.

En un libro de gran tamaño, incluso los resúmenes de los capítulos pueden no caber en una sola solicitud. Estos pueden combinarse según el nivel de detalle, y se reserva espacio para los resultados en cada etapa. Si las condiciones del contrato se establecen al principio, mientras que las excepciones se especifican en un apéndice, los resúmenes separados pueden perder su conexión entre sí. Es importante llevar un registro de las referencias a las fuentes originales, hacer preguntas sobre varias secciones y establecer un presupuesto para el tiempo y el número de solicitudes.

---

## 56. Coste de los tokens {#56-token-economics}

En esta aplicación, los costes dependen de la tarifa, la longitud de la entrada y la salida, el número de intentos en la caché, y el número de llamadas repetidas. Es conveniente comparar el coste de una sola tarea exitosa.

!!! distinction "Conceptos que suelen confundirse"
    - El **coste por llamada** incluye procesar una solicitud y generar la respuesta.
    - El **coste por tarea resuelta** incluye los intentos fallidos. Repetir llamadas a un modelo barato puede encarecer la solución aceptada.

### Cómo reducir el coste de las llamadas al modelo {#56-cost-optimization}

Considera la entrada y la salida por separado, según la tarifa elegida para el modelo. Si el proveedor considera la presencia de tokens de caché o tokens de razonamiento por separado, utiliza la información detallada sobre el consumo proporcionada en la respuesta de la API.

| ¿Qué se debe cambiar? | ¿Por qué los costes cambian? | ¿Qué más hay que verificar? |
| --- | --- | --- |
| Almacenar un prefijo compartido en caché | Algunos insumos pueden ser facturados a un precio diferente. | Tasa de éxito en la memoria caché |
| Modo de modelado o procesamiento | Costo por unidad de trabajo | Exactitud y número de reintentos |
| Solicitudes de procesamiento en lotes asincrónicas | El servicio puede ofrecer una tarifa separada. | Es hora de completar el trabajo. |
| Longitud del prompt y de la respuesta | Cambia el número de tokens facturados. | ¿Se conserva toda la información necesaria? |
| Formato de respuesta | Las claves y la sintaxis añaden tokens. Los campos cortos pueden reducir la necesidad de explicaciones. | Cuenta de tokens para el mismo contenido |
| Límite de generación | Uso de letras en mayúsculas por cada llamada | Respuestas truncadas y costes de reintentos |

**Para este ejercicio** necesitas `llama-tokenize` de llama.cpp y el [archivo del modelo Q6_K](#prompt-order-reproduction). En la carpeta del modelo, ejecuta `llama-tokenize -m Qwen3.5-4B-Q6_K.gguf --no-bos --ids -p 'Approved'`. En una terminal con `sh`, repite el comando con `'{"status":"Approved"}'` como último argumento. Compara la longitud de las dos listas de identificadores de tokens. No hace falta iniciar un servidor.

**Contando tokens.** Usando el Qwen3.5-4B tokenizador en `Qwen3.5-4B-Q6_K.gguf`, `Approved` toma 1 token y `{"status":"Approved"}` toma 5. Hemos tokenizado ambas cadenas sin una plantilla de chat. Aquí la clave y la sintaxis de JSON añaden cuatro tokens. Unos pocos campos compactos pueden, a su vez, tomar menos tokens que una explicación detallada.

**Estimar el coste de una solicitud**

```
Coste = (tokens de entrada × precio de entrada) + (tokens de salida × precio de salida)

Tarifas ficticias de este ejemplo (por millón de tokens):
  Entrada:  $2.50 / 1 M de tokens
  Salida:  $10.00 / 1 M de tokens

  Prompt de 2000 tokens + respuesta de 500 tokens:
  = (2000 × $0.0000025) + (500 × $0.000010) = $0.005 + $0.005 = $0.01

  10 000 solicitudes diarias = $100 al día = $3000 al mes
```

**¿Cuánto cuesta resolver una tarea?** Imagina que para 10 tareas se hicieron 12 llamadas de 0,01 USD cada una. Solo 8 soluciones pasaron las pruebas. Suma el coste de todas las llamadas, incluidos los reintentos y las dedicadas a las dos tareas que quedaron sin resolver. El total es `$0.01 × 12 = $0.12`. Divídelo entre las soluciones aceptadas. El coste medio por tarea resuelta es `$0.12 / 8 = $0.015`.

Compara los costes de resolver un problema utilizando los [modelos alternativos](#57-model-selection), [dividir la solicitud en pasos](#55-prompt-chaining) y [almacenamiento de prefijos](#37-prompt-caching). Para cada opción, midense nuevamente la proporción de respuestas correctas.

---

## 57. Cómo elegir un modelo para tu tarea {#57-model-selection}

Antes de elegir modelo, define qué aceptarás en cada etapa. Para clasificar correos puede bastar con identificar el tema. Responder a una reclamación puede exigir además localizar la cláusula contractual y justificar la decisión.

!!! misconception "Error frecuente"
    «Conviene usar el modelo más potente en todas las etapas».

    Supón que dos modelos clasifican el correo igual de bien y el más caro interpreta mejor los contratos. Prueba a usarlo solo para reclamaciones. Compara errores, tiempo de respuesta y coste en todo el correo.

### Cómo comparar modelos con tus propios datos {#57-decision-framework}

Empieza por abordar los requisitos necesarios de la aplicación. Por ejemplo, si el usuario necesita recibir una respuesta en un plazo de dos segundos, compara los modelos bajo carga esperada y las longitudes de las solicitudes.

| ¿Qué se debe comparar? | Cómo evaluar los modelos que han pasado a la lista de selección |
| --- | --- |
| Calidad | Se aplican los mismos requisitos, estándares y criterios de aceptación. Veamos qué grupos de tareas son propensos a cometer errores. |
| Coste | Para la API, calcula el coste de la tarea completada, teniendo en cuenta cualquier repetición necesaria. En el caso de la ejecución local, considera el equipo utilizado, el proceso de carga y los requisitos de mantenimiento. |
| Latencia | Mide el tiempo necesario para alcanzar el primer token y una respuesta completa, en las longitudes y condiciones de carga deseadas. |
| Privacidad y disponibilidad | Sigue la ruta de los datos a través de los servicios y los registros. Verifica los límites de las API o la disponibilidad de los recursos informáticos. |
| Configuración | Comprueba qué admite la versión que has elegido. Puede permitir instrucciones, adaptadores, entrenamiento adicional o el uso de herramientas. |

**Elegir un modelo para diferentes tipos de solicitudes**

1. Empieza con un modelo económico y un conjunto de solicitudes que su aplicación realmente pueda manejar.
2. Ejecuta [evaluaciones (evals)](#53-evals){.term-link} sobre las solicitudes que tienen respuestas conocidas.
3. Si el modelo no cumple con los criterios de aceptación (por ejemplo, a menudo confunde productos similares entre sí), entonces es necesario probar un modelo más potente, utilizando los mismos ejemplos.
4. Si los modelos pueden manejar bien diferentes tipos de tareas, entonces la aplicación puede distribuir las solicitudes entre ellos (**routing**). Por ejemplo, la extracción del número de pedido de una sola línea de texto puede ser asignada a un modelo más pequeño, mientras que el procesamiento de mensajes largos relacionados con devoluciones puede ser asignado a un modelo más potente.

---

## 58. Control de versiones y ciclo de vida de un prompt {#58-prompt-versioning}

Supongamos que el martes cambiaste las instrucciones del modelo. El viernes recibiste una queja relacionada con la respuesta dada el lunes. Basándose en el texto actual de las instrucciones, es difícil determinar qué regla se aplicó en el momento de la solicitud. Guarda cada versión revisada del prompt bajo un identificador separado y regístrala en el registro de llamadas. Así, podrás encontrar la versión anterior de las instrucciones, comparar las revisiones y, si es necesario, volver a la versión funcional.

!!! distinction "Conceptos que suelen confundirse"
    - La **versión de la plantilla** identifica la instrucción vigente al enviar la solicitud. Una versión puede recibir miles de valores de `{question}`.
    - La **solicitud real** incluye los valores sustituidos, el historial usado y los fragmentos recuperados. Para reproducirla también necesitas el orden de los mensajes.

Define qué puedes guardar y cómo limitar el acceso. Si solo conservas el ID de plantilla, indica qué parte de la solicitud pudiste reconstruir.

### Registros de prompts y comprobaciones en CI/CD {#58-prompt-registry}

Un **registro de prompts** (prompt registry) reúne en un solo lugar los prompts y sus metadatos.

- **Versión** (v1.0, v1.1, v2.0, etc.)
- **Autor y fecha** indican quién realizó el cambio y en qué momento.
- Las entradas de **Changelog** explican qué ha cambiado y por qué.
- Los **resultados de la evaluación** indican la calidad de cada versión.
- **Modelo** identifica el modelo objetivo de prompt.

**Cómo decidir si publicar un cambio de prompt.** Cuando cambies el prompt, compara ambas versiones con los mismos casos del [conjunto de regresión para la publicación](#eval-paired-holdout). Fija de antemano cuánto puede bajar la proporción de aciertos y qué porcentaje de errores críticos aceptarías. Por ejemplo, si confirmas que la aplicación ha mostrado el estado de un pedido de otra tienda, detén la publicación aunque haya subido la tasa de aciertos. Ten en cuenta la variabilidad de los resultados y el tamaño de la muestra. Diez consultas sin errores dicen poco sobre el riesgo de un fallo infrecuente. Anota en el informe las versiones del modelo y del prompt, ejemplos de errores nuevos y los motivos de la decisión. Tras las comprobaciones de CI, pasa a las [pruebas con tráfico real](#production-rollout).

!!! analogy "Analogía cotidiana"
    En la fábrica, antes de instalar la pieza, su diámetro se verifica utilizando un calibrador. Las piezas que son demasiado anchas serán rechazadas. Este tipo de inspección puede no detectar grietas dentro del metal. De manera similar, antes de liberar el «prompt», los errores se eliminan mediante las comprobaciones adecuadas que se realizan con las herramientas disponibles.

El nombre del modelo puede ser un alias que apunte a distintas versiones con el tiempo o el identificador de una versión concreta. Si el servicio devuelve la revisión utilizada, anótala. Antes de cambiar de configuración, prueba la antigua y la nueva con los mismos ejemplos. Compara los errores, la latencia y los costes.

**Herramientas.** Por ejemplo, PromptLayer, LangSmith, Braintrust o Git. Todas estas herramientas tienen sus propios scripts para la puntuación.

---

## 59. Cómo gestionar los fallos en llamadas al modelo y elegir una alternativa {#59-error-handling}

Imagina que el comprador ve el mensaje «No se puede obtener el estado del pedido». Para elegir la siguiente acción, la aplicación necesita saber dónde falló la solicitud y si el servicio ya ha completado la operación.

!!! distinction "Conceptos que suelen confundirse"
    - Un **reintento** da otra oportunidad al mismo servicio. Por ejemplo, se vuelve a consultar el estado del pedido tras un corte breve.
    - Una **alternativa (fallback)** cambia el procedimiento. Si falla la consulta del estado actual, la aplicación puede ofrecer contacto con un operador.

### Cuándo reintentar la solicitud y qué comunicar al usuario {#59-retry-patterns}

Cuando la solicitud dirigida al modelo o a la herramienta que invoca falla, es necesario determinar primero si el servicio logró llevar a cabo sus acciones con éxito. Esto es especialmente importante para operaciones que modifican datos.

| ¿Qué pasó? | ¿Qué hace la aplicación? |
| --- | --- |
| El servicio impone limitaciones temporales a las solicitudes. | Toma en consideración el valor `Retry-After`, si el servidor lo ha enviado. Entre los intentos, aumenta el retraso y se añade algo de aleatoriedad, de modo que los clientes no vuelvan al mismo tiempo. El número de intentos y el tiempo total de espera son limitados. |
| La cuota pagada ya se ha agotado. La contraseña es incorrecta, o el usuario no tiene acceso a ella. | Termina la solicitud con un mensaje claro. Intentar nuevamente bajo las mismas condiciones no solucionará el problema. En el caso de HTTP 429, algunas API requieren que verifiques el cuerpo de la respuesta para averiguar por qué la solicitud falló. |
| Se agotó el tiempo de espera tras enviar el comando. | Puedes volver a consultar el estado del pedido sin superar los límites de tiempo y de reintentos. Antes de repetir una operación que modifica datos (por ejemplo, abrir una incidencia), consulta el resultado por el identificador de la operación o usa la clave de idempotencia que admite el servicio. [Ejemplo con una solicitud de soporte](#tool-idempotency) |
| La respuesta fue truncada o no cumplió con los requisitos de validación del esquema. | Verifica la causa de la interrupción y valida el objeto. En el caso de errores relacionados con el formato, se permite un número limitado de generaciones del mismo. |
| La respuesta parece plausible, pero el estado del pedido genera dudas. | Verifica el número de pedido y su valor informado con el sistema de registro. Una expresión regular puede verificar el formato del número de pedido. Incluso si dos modelos coinciden, todavía se necesita evidencia de que el pedido realmente existe. Informa si la fuente de información no está disponible. |
| El modelo rechazó la solicitud. | Devuelve la respuesta especificada por el algoritmo. Si la tarea es realmente ambigua, se pide al usuario que la aclare. Una negativa justificada termina esta etapa de procesamiento. |
| El servicio principal no está disponible. | La solicitud puede dirigirse a un servicio de respaldo previamente verificado, si tales servicios están autorizados para manejar estos datos y operaciones, y si soportan el contrato requerido. De lo contrario, la aplicación informará sobre una interrupción temporal. |

---

### Cómo investigar una respuesta incorrecta del modelo tras el despliegue {#observability-trace}

Supongamos que un cliente pregunta sobre el momento de recogida del producto, y el modelo proporciona una fecha límite incorrecta. Una **traza** conecta las diferentes etapas de una solicitud, a través de un `trace_id` común. Cada etapa, o «span», tiene su propio `span_id`. Su `parent_span_id` identifica la etapa que la inició. En este ejemplo, utilizaremos IDs cortos y ficticios.

| trace_id | span_id | parent_span_id | ms |
| --- | --- | --- | ---: |
| ex-42 | s1 | - | 360 |
| ex-42 | s2 | s1 | 35 |
| ex-42 | s3 | s1 | 310 |
| ex-42 | s4 | s1 | 8 |

El elemento `s1` abarca toda la solicitud. Los tres elementos secundarios se refieren a él. El más largo, `s3`, tarda 310 milisegundos en completarse. Esos 310 milisegundos ya están incluidos en los 360 milisegundos totales de la solicitud. Para determinar la causa del resultado incorrecto, es necesario analizar cada uno de los elementos.

- **s2. Búsqueda de condiciones de entrega y recogida.** La herramienta `lookup_policy` encontró `P1@v3` y `P2@v4` en el índice `i7`.
- **s3. Generación.** Solo llegó al modelo `P1@v3` sobre plazos de mensajería. Con el prompt `pickup-v3` y la revisión `m2` hubo 260 tokens de entrada y 18 de salida. El primero llegó en 140 ms y la generación terminó normalmente.
- **s4. Verificación de la respuesta.** El JSON coincide con el esquema establecido, pero la fuente `P1@v3` cubre los aspectos relacionados con la entrega por mensajero, y el cliente preguntó sobre la recolección del producto. La aplicación envía la respuesta a un operador para que verifique el plazo límite para la recolección.

El modelo terminó dentro del límite. La búsqueda encontró `P2@v4` sobre el plazo de conservación en el punto de recogida, pero se perdió al montar el contexto. La traza permite reproducir la selección con datos anonimizados y [contrastar la respuesta con la fuente](#rag-evidence). El estado HTTP 200 no basta para ello.

**Qué medir en el conjunto de solicitudes.** Si sube el percentil 95 del tiempo hasta el primer token (p95 de TTFT), ha aumentado el tiempo de espera que marca el umbral del 5 % de las solicitudes más lentas. Si crece la proporción de respuestas truncadas, investiga por qué termina la generación. Si en una muestra etiquetada baja la proporción de respuestas respaldadas por las fuentes, ha empeorado la calidad. Cada indicador tiene su propio denominador y puede variar por razones distintas. Compara los valores anteriores y posteriores al lanzamiento, separando los resultados por modelo y por versión del prompt y del índice.

!!! analogy "Analogía cotidiana"
    **Rastreo de un paquete.** Para un solo paquete, se puede saber qué almacén lo recibió, a dónde fue y dónde se confundió la dirección del destino. Eso es un rastro. En todos los paquetes, se pueden contar los envíos retrasados y aquellos que llegan a direcciones incorrectas. Si el camión llega a tiempo, pero a una dirección equivocada, un camión más rápido no ayudará en nada.

**Cómo reunir spans de varios servicios en una traza.** Supón que un servicio busca documentos y otro llama al modelo. ¿Cómo saber qué llamadas corresponden a una misma solicitud del cliente?

**OpenTelemetry (OTel)** es un conjunto abierto de especificaciones, bibliotecas y herramientas para recoger y transmitir datos sobre el funcionamiento de una aplicación. Esa telemetría incluye [trazas, métricas y registros](https://opentelemetry.io/docs/concepts/observability-primer/). Con OpenTelemetry puedes seguir una solicitud por ambos servicios.

1. Integra las bibliotecas de OpenTelemetry en la aplicación y en ambos servicios. Propaga los ID de la traza y del span actual en las cabeceras HTTP para que cada servicio cree un span hijo en la misma traza.
2. En la búsqueda, añade al span `s2` los ID recuperados (`P1@v3`, `P2@v4`). Al llamar al modelo, registra en `s3` los que entraron en el prompt (solo `P1@v3`). Las duraciones por sí solas no revelan la pérdida.
3. Envía los spans a un sistema de almacenamiento y consulta de trazas como Jaeger. Abre la traza por `trace_id` y compara las listas. Puedes hacerlo sin textos de documentos ni datos del cliente.

Registra también el ID de cada intento al reintentar. Limita el acceso a las trazas y define su plazo de conservación.

**Por qué usamos OpenTelemetry.** Un servicio en Python y otro en Go pueden compartir reglas, incluidas las [convenciones para nombrar campos](#otel-reference) de llamadas al modelo y a herramientas. Si envías los spans a través de OpenTelemetry Collector, normalmente basta reconfigurar el Collector para cambiar de destino compatible sin tocar el código de los servicios.

**Alternativas a OpenTelemetry para trazas.** Si ya usas Datadog, puedes integrar las bibliotecas de Datadog APM. Para seguir los pasos del agente en Python, aplica el decorador `@traceable` de LangSmith a las funciones de búsqueda y llamada al modelo. [Revisa qué registra el decorador](#langsmith-data) antes de usar datos reales.

<span id="langsmith-data"></span>**Qué registra LangSmith.** Con las trazas activadas, `@traceable` puede guardar argumentos y resultados, incluida la pregunta del cliente y los documentos recuperados. Si solo necesitas los ID de fragmentos, configura `LANGSMITH_HIDE_INPUTS=true` y `LANGSMITH_HIDE_OUTPUTS=true` antes de arrancar la aplicación. Envía los ID permitidos aparte como metadatos. Prueba con un pedido ficticio. Verifica que la traza exportada incluya ambas listas de ID y omita la pregunta y los textos. Revisa también metadatos y mensajes de error.

### Cómo desplegar un asistente de IA y cuándo volver a la versión anterior {#production-rollout}

Imagina que vas a publicar una nueva versión de un asistente que informa del estado de los pedidos. En **modo sombra (shadow)**, la nueva versión recibe una copia de las consultas autorizadas para la prueba. El cliente solo ve la respuesta de la versión en uso. La nueva versión puede leer datos, pero tiene desactivadas las escrituras y las notificaciones. Compara ambas respuestas con el estado que constaba en el sistema de la tienda elegida en el momento de la consulta.

En un **despliegue canario**, la nueva versión recibe una pequeña fracción del tráfico real, elegida de antemano. Antes de empezar, acuerda cuándo detener el despliegue y cuántas solicitudes harán falta para que la comparación sea útil. Por ejemplo, si un cliente ve el estado de un pedido de otra tienda, detén el despliegue de inmediato. Para comparar la latencia y el coste, espera a reunir suficientes solicitudes similares. Mide los percentiles p95 y p99 tanto del tiempo hasta el primer token como del tiempo de respuesta total. Registra la tasa de éxito y el coste por solicitud resuelta. Comprueba si ha cambiado la proporción de solicitudes largas.

Si ocurre un fallo crítico durante el lanzamiento del «canary», como por ejemplo que un operador vea los pedidos de otra tienda, hay que redirigir el tráfico a una combinación conocida de «prompt», «modelo» e «índice». Repite las solicitudes de referencia. Verifica nuevamente que las respuestas sean correctas, y que la latencia y la tasa de éxito hayan mejorado.

Un rollback afecta las llamadas futuras. Si el agente envió una solicitud de creación de incidencia durante el lanzamiento del producto «canary», verifica por separado si el servicio de soporte realmente creó la incidencia. Corrige la clave de operación en el registro de la incidencia con la clave en el registro de operaciones. Si la respuesta se perdió, deja el resultado pendiente hasta que pueda confirmarlo. Cierra una incidencia existente solo si las reglas del servicio y sus permisos lo permiten. [Recuperar el resultado mediante la clave de operación](#agent-recovery)

---

## 60. Cómo conectar herramientas mediante el protocolo MCP (Model Context Protocol) {#60-mcp}

MCP (Model Context Protocol) define el intercambio de mensajes entre aplicaciones y servidores. El cliente lee un **recurso** (por ejemplo, un documento), inserta parámetros en la **plantilla de prompt**, o llama a **herramientas** (por ejemplo, para buscar algo en un calendario).

!!! use-cases "Cuándo te será útil"
    - Conectar la búsqueda de documentación del proyecto a varios clientes de agentes compatibles con MCP.
    - Decidir cómo dar acceso al agente a una referencia de comandos y a la ejecución de pruebas.

### Arquitectura de MCP {#60-mcp-architecture}

- **Host** - Es una aplicación, como una IDE o una herramienta de chat. Crea clientes, gestiona los permisos y determina qué datos y herramientas están disponibles para los modelos.
- **Cliente** - Este es un componente del host que intercambia mensajes con un servidor. En cada solicitud, envía la versión del protocolo y las capacidades que el cliente soporta.
- **Servidor** - proporciona las capacidades anunciadas, como herramientas y recursos. Un solo servidor puede atender a clientes provenientes de diferentes hosts.

```text
Usuario → Aplicación anfitriona (IDE o chat) ↔ modelo
           ├── Cliente A ↔ Servidor A (documentos)
           └── Cliente B ↔ Servidor B (calendario)
```

Supón que el modelo propone buscar una cita en el calendario. La aplicación anfitriona comprueba los permisos y envía la consulta al servidor del calendario a través del cliente `B`. Al recibir la respuesta del servidor, decide qué parte mostrar al modelo. En la revisión de MCP del 28 de julio de 2026, cada solicitud contiene la información necesaria para procesarla. El servidor puede anunciar de antemano sus capacidades en la respuesta a `server/discover`. [Arquitectura de MCP en la especificación vigente](https://modelcontextprotocol.io/specification/latest/architecture)

**Qué implica esto al redactar un prompt**

- **Estándarización.** El cliente utiliza operaciones comunes para detectar e invocar herramientas. El servidor todavía necesita un controlador, que convierta la solicitud de la herramienta en acciones que puedan ser ejecutadas por el servicio específico.
- **Ecosistema:** El número de servidores MCP listos para usar está aumentando. Estos incluyen bases de datos, GitHub, Slack, Google Drive y sistemas de archivos.
- **Descripción de las herramientas.** El host selecciona las herramientas disponibles y convierte sus descripciones del formato del MCP-server a un formato adecuado para invocar las herramientas de un modelo específico. [Sistema prompt](#31-system-prompt) ayuda al modelo a decidir cuándo proponer la invocación. El permiso para ejecutar las herramientas es verificado por la aplicación.

El equipo encargado de conectar la herramienta a través del MCP determina quién está utilizando el servicio en nombre de quién. Por ejemplo, puede ser el operador de la tienda o una cuenta de personal. Este proceso ayuda a verificar los permisos y a determinar qué ocurre en caso de error. También se verifica la carga y la recuperación del servicio seleccionado. [Cómo verificar los permisos al acceder al servicio](#agent-tool-identity)

---
