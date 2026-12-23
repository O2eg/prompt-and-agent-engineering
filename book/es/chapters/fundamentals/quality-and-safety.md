# Calidad y seguridad de las respuestas en aplicaciones con modelos de lenguaje {#v}

## 38. Alucinaciones {#38-hallucination}

Una alucinación es una afirmación plausible que contradice los hechos o que atribuye algo a una fuente que nunca lo dijo. Un tono confiado no revela mucho sobre si esa afirmación es verdadera o no.

!!! analogy "Analogía cotidiana"
    Imagina que se ha borrado una línea de una receta. Al copiarla de memoria escribes «una cucharadita de sal». Suena natural, pero la receta original solo pedía una pizca. Puedes verificar la cantidad en otra copia que se conserva.

Para verificar un plazo de devolución, contrasta cada condición con la política vigente de la tienda. Consulta [grounding](#39-grounding){.term-link} para vincular afirmaciones con fuentes y [RAG](#40-rag-retrieval-augmented-generation){.term-link} para buscar documentos pertinentes.

!!! misconception "Error frecuente"
    «Con temperatura cero el modelo deja de alucinar».

    En la configuración habitual de llama.cpp, la temperatura cero activa la selección voraz. En cada paso se elige el token con mayor puntuación final. El modelo puede repetir «30 días» aunque la tienda solo conceda 14 para devoluciones.

---

## 39. Cómo fundamentar las respuestas en fuentes {#39-grounding}

El grounding vincula las afirmaciones de la respuesta con fuentes verificables, como una cláusula de la tienda o un registro de pedido.

!!! analogy "Analogía cotidiana"
    Supongamos que el horario indica que el tren sale a las 18:20. Esto confirma el horario según el plan. Para la frase «el tren salió a tiempo», es necesario tener registro del momento real de la partida del tren. La referencia puede apuntar al tren correcto, pero esto sigue dejando la afirmación sin ninguna confirmación real.

Incluso con el documento, el modelo puede interpretarlo mal o añadir detalles. Verifica que la fuente respalde cada afirmación importante.

!!! distinction "Conceptos que suelen confundirse"
    - **[RAG](#40-rag-retrieval-augmented-generation){.term-link}** describe cómo la aplicación recupera documentos y pasa fragmentos al modelo.
    - El **respaldo documental** se comprueba en la propia respuesta. Puedes contrastarla con un documento adjuntado por el usuario incluso sin búsqueda automática.

---

## 40. Generación aumentada por recuperación (RAG) {#40-rag-retrieval-augmented-generation}

En la generación aumentada por recuperación (RAG, Retrieval-Augmented Generation), el buscador selecciona los materiales pertinentes y el generador los utiliza como contexto adicional. La búsqueda puede estar a cargo de un componente independiente de la aplicación.

!!! use-cases "Cuándo te será útil"
    - Conectar el asistente a una base interna para localizar los apartados del manual que responden a preguntas del personal.
    - Responder según políticas de tienda que cambian con más frecuencia que el modelo.

Cómo funciona la recuperación

1. El usuario hace una pregunta.
2. El sistema busca documentos por palabras clave, por [embeddings](#6-embedding) o mediante una combinación de ambos métodos.
3. Los fragmentos que se encuentran se agregan al «prompt».
4. El modelo genera una respuesta basada en estos fragmentos.

**Conexiones con los embeddings, [ventanas de contexto](#11-context-window){.term-link}, y [fragmentación](#41-chunking){.term-link}.**

- Al buscar «embeddings», el índice de vectores identifica los vectores de documentos que están cercanos al vector de consulta.
- La ventana de contexto limita el número de fragmentos que pueden ser enviados a los modelos.
- El chunking determina cómo el sistema divide los documentos en secciones.

!!! misconception "Error frecuente"
    «Al conectar la base de conocimientos, el asistente siempre responderá bien».

    La búsqueda puede omitir el documento, devolver una versión antigua o perder una excepción. Incluso con el texto completo, el modelo puede aplicar mal la regla. Sigue la cita desde el documento hasta la respuesta como en el ejemplo siguiente.

---

### Cómo diagnosticar un fallo de RAG y comprobar una cita {#rag-evidence}

En el sistema RAG, la aplicación identifica los documentos y añade extractos relacionados con la pregunta. El modelo solo ve aquellas partes del documento que están incluidas en su entrada. Veamos cómo una regla pasa de la búsqueda a la generación de una respuesta, como se muestra en la tabla a continuación.

Consideremos a un cliente que pregunta: «¿Cuántos días tendrá mi pedido en el punto de recogida?» Nuestro ejemplo de colección contiene dos pasajes de la política actual.

| ID y versión | Texto de la política |
| --- | --- |
| `P1@v3` | «El tiempo de entrega del mensajero puede durar hasta cinco días hábiles». |
| `P2@v4` | El punto de recogida acepta pedidos para tres días naturales. |

Supongamos que la búsqueda devuelve P1 primero en la entrega por mensajero y P2 después en la recolección. Debido a un límite de longitud, la aplicación solo envía P1 al modelo. El modelo responde «Hasta cinco días hábiles» y menciona P1. El enlace funciona y el modelo copió el número correctamente. Pero el cliente todavía recibió una respuesta incorrecta. Tres verificaciones separadas pueden ayudarnos a entender por qué esto sucede.

1. **Recuperación.** Solo P2 responde a la pregunta sobre cuánto tiempo dura el proceso de retiro del pedido en el punto de recogida. `Recall@k` representa el número de pasajes relevantes en los primeros k resultados, dividido por el número total de resultados relacionados con la pregunta. En este caso, `Recall@1 = 0/1` y `Recall@2 = 1/1`. Si dos pasajes son relevantes y la búsqueda encuentra uno de ellos, entonces el valor de Recall será 1/2.
2. **Contexto final.** Anota los identificadores y las versiones de los fragmentos que llegaron al modelo después de la [reordenación por relevancia](#41b-reranking-detail) y el recorte. El buscador situó P2 en segundo lugar, pero la aplicación lo descartó al seleccionar los fragmentos para el prompt. Repite la pregunta con P2 incluido y compara las respuestas.
3. **Fidelidad a la fuente.** Comprueba cada afirmación importante en el fragmento citado. P1 habla del *plazo de entrega*, mientras que la respuesta habla del *plazo de recogida*. La cita no respalda esa afirmación. Con P2 en el prompt, la respuesta de referencia es «tres días naturales» y la fuente es P2. Incluso con el número correcto, citar P1 seguiría siendo un error.

Se trata de una pregunta de control. «¿Puedo extender el período de recogida? Si es así, ¿por cuánto tiempo?» Ninguno de los pasajes aborda este tema. Esperamos que la política proporcionada no indique si las extensiones son posibles. Cuando ningún pasaje es relevante, el denominador de Recall@k es cero y la métrica se declara indefinida. Se deben evaluar estas preguntas por separado. Por ejemplo, se debe contar cuán a menudo el sistema informa correctamente que carece de la información necesaria. [Evaluación de los componentes RAG](https://aclanthology.org/2024.eacl-demo.16/) y [verificación de las citas en las respuestas](https://aclanthology.org/2023.emnlp-main.398/)

```text
Pregunta sobre la recogida
  → búsqueda: [P1, P2]         ¿Encontramos el fragmento adecuado?
  → contexto: [P1]             ¿Pasó P2 el filtro de selección?
  → respuesta: «cinco días»    ¿Hay en el contexto una fuente sobre la recogida?
```

!!! analogy "Analogía cotidiana"
    **Una cita en la biblioteca.** Imagina que el bibliotecario encuentra dos libros, «Cómo se entregan los pedidos» y «Cómo se guardan los pedidos», pero solo le lleva el primero al lector. Aunque el lector copie bien el plazo y anote la página exacta, podría estar citando el plazo de entrega para responder a una pregunta sobre la recogida. Comprueba qué libros encontró el bibliotecario, cuál recibió el lector y si el fragmento citado responde a la pregunta.

Si la respuesta omite una cita importante, verifica cómo el sistema [divide el documento fuente en fragmentos](#41-chunking). Al ajustar el proceso de recuperación, es útil entender [búsqueda por vectores](#41a-embedding-models-vector-db) y [reevaluación de ránking](#41b-reranking).

**Recorrido rápido · 3/5** · [Traza la elección de un único token →](#greedy-sampling)

## 41. Cómo dividir documentos en fragmentos para la búsqueda {#41-chunking}

Segmentación - división de documentos largos en segmentos más pequeños para su almacenamiento y recuperación en el sistema RAG.

!!! use-cases "Cuándo te será útil"
    - Investigar por qué se recupera una condición de devolución y se pierde la excepción del párrafo siguiente.
    - Dividir un manual largo para que cada paso llegue al prompt con su advertencia.

Las estrategias típicas incluyen: por párrafos, por un número fijo de tokens, basadas en la similitud semántica, o con superposición para preservar el contexto en los límites.

!!! analogy "Analogía cotidiana"
    Supongamos que la receta se divide en dos tarjetas. En una de ellas dice «Hornear durante 40 minutos», y en la otra tarjeta dice «A 180 °C». Si buscas la palabra «hornear», solo se mostrará la primera tarjeta. Si anotas todos los pasos en una sola tarjeta o los repites en ambas tarjetas, entonces el sistema de búsqueda mostrará tanto el tiempo como la temperatura adecuados para hornear.

---

### Cómo mantener actualizado el índice de RAG y respetar los permisos de acceso {#rag-document-lifecycle}

Supongamos que una tienda reduce el período de recogida de los productos de tres días a dos días. Si el sistema de recuperación sigue colocando la política antigua en la pantalla de pedido, el modelo puede calcularla perfectamente, pero aun así proporcionar una fecha límite incorrecta. Analiza el documento actualizado a través de las siguientes tres etapas.

1. **Carga del documento.** Por favor, indica el ID del documento, la versión y los permisos de solo lectura para cada fragmento. Se deben combinar solo aquellos fragmentos que pertenezcan a la misma versión del documento. Además, asegúrate de que los permisos de solo lectura también sean consistentes. El texto puede ser el mismo para dos tiendas que tengan permisos de solo lectura diferentes.
2. **Indexación.** Comprueba cómo representa el modelo de embeddings el vocabulario de los clientes, los nombres locales y las categorías de productos. Si cambias de modelo, verifica que las consultas y los documentos estén en el mismo espacio vectorial. Si los codificadores son incompatibles, vuelve a calcular los vectores de todos los fragmentos con el modelo nuevo.
3. **Actualiza el documento.** Preparen nuevas secciones, cambien la función de búsqueda, eliminen la versión antigua de los resultados y actualicen las respuestas almacenadas en caché, que dependían del texto antiguo.

Limita la búsqueda a los derechos del usuario actual. Antes de transferir el texto del modelo, verifica la versión del documento y los derechos del lector en comparación con los datos más recientes de la fuente. Esto evitará que se produzcan resultados obsoletos si el índice está desactualizado. Para asegurar una respuesta rápida proveniente de la caché, verifica todas las fuentes utilizadas.

```{.text .ascii-diagram role="img" aria-label="Se verifica tanto un pasaje recuperado como una respuesta almacenada en caché, en comparación con la versión original del código y con los permisos del usuario."}
Fragmento recuperado            Respuesta en caché
        |                                |
        +---------------+----------------+
                        v
¿Están al día las versiones? ¿Tiene acceso el lector?
  |
  +-- no ---> descartar el fragmento o la respuesta en caché
  |
  +-- sí ---> pasar el fragmento al modelo
              o mostrar al lector la respuesta en caché
```

Después de que alguien pierda el acceso a un documento o este sea eliminado, la memoria caché no debe proporcionarle esa persona citas antiguas. Se deben aplicar reglas de eliminación a los pasajes almacenados, los registros y la memoria caché, teniendo en cuenta sus períodos de retención.

**Autoverificación.** Supongamos que dos operadores preguntan cuánto tiempo una tienda conserva un pedido. Solo el primer operador puede leer la política interna de la tienda. Después de esas dos solicitudes, se revoca el acceso al primer operador y se le pide que vuelva a hacer la solicitud. En las dos solicitudes siguientes, el texto restringido debe permanecer fuera del contexto del modelo y de la respuesta del operador, incluso en caso de un éxito en la búsqueda en la memoria caché. En una prueba separada, actualiza la política. Utiliza una cuenta con acceso para verificar que la fecha y el precio indicados en la respuesta coincidan con la nueva versión de la política.

---

## 42. Salida estructurada {#42-structured-output}

Salida estructurada: genera datos en un formato bien definido (JSON, XML, CSV, etc.), en lugar de texto sin formato.

!!! use-cases "Cuándo te será útil"
    - Pasar el resultado a un programa que solo admite etiquetas predefinidas.
    - Extraer de un correo el número de pedido, la fecha y el importe para un formulario con campos de distintos tipos.

Una [gramática GBNF](#4-grammar-gbnf) especifica qué caracteres pueden seguir en una respuesta. Se puede generar una gramática a partir del [subconjunto compatible con JSON Schema](#42-json-schema), que describe campos, tipos y restricciones. Sin embargo, un límite de tokens puede hacer que la respuesta sea más breve.

Veamos cómo la aplicación maneja la solicitud del cliente para el pedido A-17. La aplicación espera un objeto JSON con un campo de texto llamado `number`. Veamos en qué etapa se detectará cada error.

| Respuesta | Qué comprobar | Qué revela la comprobación |
| --- | --- | --- |
| `{"number":` | ¿Puede el analizador leer la respuesta completa como JSON? | El objeto está incompleto. Averigua por qué se detuvo la generación. |
| `{"number":17}` | ¿Cumple el objeto el esquema? | El JSON es válido, pero el número de pedido es un valor numérico y el esquema exige una cadena. |
| `{"number":"A-71"}` | ¿Coincide el número de pedido con el de la consulta? | El objeto cumple el esquema, pero al comparar A-71 con A-17 se ve que los dígitos están invertidos. |

La respuesta esperada `{"number":"A-17"}` pasa todas las comprobaciones. Ahora, la aplicación puede verificar si existe algún pedido similar en la tienda seleccionada.

!!! distinction "Conceptos que suelen confundirse"
    - La **salida estructurada** define la forma de la respuesta. Por ejemplo, la aplicación lee el pedido en `number` y coteja el número con el mensaje del cliente.
    - Una **llamada a herramienta** permite obtener información nueva o actuar. El modelo puede proponer ese mismo número como argumento de búsqueda. El estado se conoce al consultar el sistema de pedidos.

---

## 43. Cómo procesa la aplicación las llamadas del modelo a herramientas (function calling) {#43-tool-use-function-calling}

El modelo puede sugerir la llamada a funciones externas, como la búsqueda en una base de datos, la ejecución de código o el envío de un correo electrónico. La decisión de ejecutar estas acciones es tomada por la propia aplicación.

!!! use-cases "Cuándo te será útil"
    - Consultar el estado actual del pedido mientras hablas con el cliente.
    - Investigar por qué el asistente dice haber creado un ticket que no figura en el sistema de soporte.

**Cómo funciona una llamada de herramienta**

1. La aplicación proporciona modelos que describen las funciones disponibles y sus parámetros. Por ejemplo, para buscar un pedido, se requieren el nombre de la tienda y el número del pedido.
2. El modelo proporciona funciones y argumentos en forma de [respuesta estructurada](#42-structured-output){.term-link}. En nuestro ejemplo, se trata de JSON.
3. La aplicación verifica los argumentos y los permisos del usuario. Por ejemplo, comprueba si se ha especificado el número de pedido, y si el operador tiene derecho a leer los pedidos de esta tienda. Si la verificación tiene éxito, la aplicación llama a una función.
4. La aplicación devuelve al modelo el resultado de la función [en un mensaje aparte](#35-multi-turn-single-turn){.term-link}.
5. El modelo genera una respuesta para el usuario.

!!! analogy "Analogía cotidiana"
    Imagina que un dependiente rellena una solicitud de reembolso. El cajero comprueba el recibo y la autorización, tramita el reembolso y emite un justificante. La llamada propuesta por el modelo se parece a la solicitud rellenada. El resultado de caja confirma si se efectuó el reembolso.

---

```text
el modelo propone una llamada → la aplicación comprueba la herramienta,
                                 sus argumentos y los permisos
                                 ├─ denegada → no se ejecuta nada
                                 └─ autorizada → el servicio ejecuta la operación
                                                  → devuelve el resultado como dato
```

### Reintentos, idempotencia y cuándo detener a un agente {#tool-idempotency}

Imagina que un cliente pide más tiempo para recoger un pedido. La aplicación ofrece al modelo la herramienta `create_ticket` para abrir una incidencia en el sistema de soporte. ¿Qué debe hacer la aplicación si el servidor crea la incidencia, pero se agota el tiempo de espera sin recibir la respuesta?

| Paso | Qué hace la aplicación | Por qué |
| --- | --- | --- |
| 1. Antes de ejecutar la llamada | Comprueba los tipos de los argumentos, los permisos del usuario sobre el pedido y si la operación está permitida. Guarda la clave `op-42` para esta petición del cliente. | Que el JSON tenga el formato correcto no autoriza a crear una incidencia. |
| 2. Primer intento | Envía al servicio la clave y los argumentos validados. El servicio crea la incidencia `T17` y registra el resultado asociado a la clave en una sola operación atómica. | El resultado debe quedar registrado aunque se pierda la respuesta de red. |
| 3. Al agotarse el tiempo de espera | Marca el resultado como desconocido. Consulta el estado o, si el servicio admite la idempotencia, repite la llamada con los mismos argumentos y la misma clave. | El servicio devuelve `T17` sin crear otra incidencia. |
| 4. Al terminar | Asocia el resultado a la llamada propuesta por el modelo y comunica al cliente el número de la incidencia confirmada. | El cliente puede comprobar el resultado con ese número. |

**¿Cómo se vincula un resultado a la llamada correcta y cómo se reconocen los reintentos de una misma operación?**

| Qué hay que relacionar | Qué identificador usar |
| --- | --- |
| La llamada a una herramienta y su resultado en el diálogo | El identificador de la llamada |
| Varios intentos de atender la misma petición del usuario | La misma clave de idempotencia en todos los intentos |
| Dos peticiones independientes con el mismo texto | Una clave distinta para cada petición |

Si se repite la llamada para abrir una incidencia, el servicio comprueba el usuario, la clave de la operación y los argumentos (por ejemplo, el número de pedido y la prórroga solicitada). Aunque lleguen a la vez dos solicitudes del mismo usuario con la misma clave y los mismos parámetros, solo debe abrirse una incidencia. Enviar la clave en una cabecera solo sirve si el servicio la procesa. Si todavía no puedes determinar qué ocurrió, informa al usuario de que «Aún no se ha podido confirmar la creación de la incidencia» y deriva el caso para que se verifique. [Llamadas a herramientas en MCP](https://modelcontextprotocol.io/specification/latest/server/tools) · [Ejemplo de contrato de idempotencia](https://docs.stripe.com/api/idempotent_requests)

**Cuándo dejar de llamar a una herramienta.** La tarea termina cuando el servicio confirma que ha creado la incidencia y devuelve su número, `T17`. Si no llega la confirmación, la aplicación que ejecuta las llamadas puede limitar los intentos de red a dos por clave y los pasos en los que se usan herramientas a tres por tarea. Son límites de ejemplo. En cuanto se alcance cualquiera de ellos, la aplicación detiene el ciclo e indica si pudo confirmar la creación de la incidencia. Si se vuelve a generar la respuesta o se cambia a un modelo de respaldo, se conserva el historial de acciones.

!!! analogy "Analogía cotidiana"
    **Recibo del taller.** Antes de enviar la solicitud para reparar el abrigo, registraron su número como `op-42`. El personal del taller aceptó la solicitud y emitió un recibo con el número `T17`. Sin embargo, la llamada se interrumpió, y no pudiste escuchar el número del recibo. Cuando volviste a llamar, te referiste al número `op-42`. Basándose en este número, el personal del taller encontró una registración y repitió el número `T17`. Si el registro no está disponible temporalmente, será necesario confirmar el resultado más adelante.

---

## 44. El ciclo del agente y los flujos de trabajo con agentes {#44-agentic-workflow}

En el proceso de agente, el modelo **planea las acciones y propone los próximos pasos**, teniendo en cuenta los resultados. La aplicación verifica y ejecuta las llamadas permitidas a las herramientas.

**Componentes de un agente**

- Modelo (cerebro)
- Herramientas (manos)
- Memoria (información que se conserva a lo largo de los pasos).
- Planificación (estrategia)
- [Scaffold](#45-scaffold-orchestration){.term-link}/Orchestration (El marco que controla todo el proceso)

### Patrones para coordinar varios agentes {#44-multi-agent}

Los sistemas avanzados utilizan **varios agentes** que interactúan entre sí.

| Patrón | Cómo funciona | Cuándo usarlo |
| --- | --- | --- |
| **Supervisor** | Un agente coordinador reparte las tareas entre varios agentes especializados. | Tareas complejas que incluyen subtareas claramente definidas |
| **Debate y revisión crítica** | El agente revisor recibe la especificación y el código. Si los agentes discrepan, buscan una entrada para la que cada uno prediga un resultado distinto y comprueban qué ocurre al ejecutarla. | Resolver dudas sobre una modificación, por ejemplo, [la búsqueda de pedidos en otra tienda](#agent-review-example) |
| **Flujo de procesamiento** | Los agentes trabajan en cadena. La salida de cada agente sirve de entrada al siguiente. | Procesos paso a paso (investigación → análisis → informe) |
| **Agentes en paralelo** | Se reparten tareas independientes. Antes de modificar el código, acuerdan la interfaz entre las partes que van a implementar. | Desarrollar el cliente y el servidor en paralelo |

Si delegas la tarea en un agente de otro servicio, la aplicación debe encontrar una interfaz compatible y comprobar si tiene permiso para solicitar datos de la tienda. [La ficha del agente en el protocolo A2A](#a2a-reference)

---

## 45. Cómo coordina la aplicación los modelos y las herramientas (scaffolding y orquestación) {#45-scaffold-orchestration}

El **scaffold** es el código de la aplicación que conecta el modelo, las herramientas, la memoria y el usuario. Por ejemplo, un controlador de chat envía una pregunta al modelo y devuelve el resultado de una búsqueda de pedidos. La **orquestación** determina el orden en el que se realizan estas acciones. Incluso cuando solo hay un modelo y una herramienta, alguien debe decidir cuándo ejecutar la búsqueda, qué argumentos transmitir, cómo manejar los errores y cuándo detener la operación.

**Ejemplos:** LangChain, LlamaIndex, CrewAI, AutoGen - frameworks para la creación de estructuras de construcción.

---

## 46. Alineación del comportamiento del modelo con los objetivos humanos {#46-alignment}

**Alineación**. Consiste en ajustar el comportamiento del modelo a unos objetivos y preferencias. Por ejemplo, se pide a varias personas que elijan cuál de dos respuestas prefieren. Tras entrenar el modelo con esos pares, comprueba cómo respeta las restricciones cuando dos instrucciones se contradicen. Si un usuario quiere consultar un pedido, la aplicación debe verificar en cada acceso si tiene permiso para leer ese pedido concreto.

!!! analogy "Analogía cotidiana"
    Imagina que una empresa enseña a sus empleados a tratar con los clientes. Para saber en qué salas puede entrar cada empleado, se comprueban los permisos de su tarjeta de acceso. La formación orienta su conducta y la tarjeta permite controlar el acceso.

**Enfoques actuales para el alineamiento**

- En el método publicado de **Constitutional AI**, las personas definen los principios a seguir. Primero, el modelo critica y modifica las respuestas basándose en esos principios. Luego, se realiza un ajuste fino de las respuestas. Después de eso, el sistema compara pares de respuestas utilizando la inteligencia artificial, y utiliza dichas preferencias durante el entrenamiento, mediante el aprendizaje por refuerzo. [Obra original](https://arxiv.org/abs/2212.08073)
- **RLAIF** se refiere al entrenamiento que cuenta con retroalimentación proveniente de la IA. Las fuentes para los principios, cómo obtener evaluaciones y cómo verificar la calidad del entrenamiento son decisiones tomadas por los desarrolladores.

---

## 47. Mecanismos de control de la aplicación (guardrails) {#47-guardrails}

**Guardrails** - Se trata de verificaciones basadas en software que una aplicación realiza antes de enviar una solicitud al modelo, o después de recibir su respuesta.

- Los **controles de entrada** revisan los datos recibidos. Por ejemplo, la aplicación elimina el teléfono del cliente si el modelo no lo necesita.
- Los **controles de salida** revisan la respuesta generada. Por ejemplo, la aplicación coteja el reembolso anunciado con el importe devuelto por el sistema contable.

!!! use-cases "Cuándo te será útil"
    - Usar una consulta ficticia para comprobar si el teléfono llega al modelo externo.
    - Derivar al operador las respuestas que prometan más de lo aprobado antes de enviarlas al cliente.

Prueba dos respuestas para una misma solicitud. Si el servicio aprobó 900 rublos, ofrecer 900 debe superar el control del importe y ofrecer 990 debe derivar la respuesta al operador. Comprueba que el cliente no reciba la segunda antes de la decisión. La aplicación verifica los permisos para efectuar la operación en cada llamada.

---

## 48. Moderación de contenido y errores del filtro de seguridad {#48-safety-filter-content-moderation}

Un filtro de moderación comprueba si un contenido, por ejemplo, la reseña de un cliente, cumple las normas de publicación. Puede utilizar un modelo especializado o reglas implementadas en el código. El filtro puede formar parte de las [medidas de protección de la aplicación](#47-guardrails){.term-link}.

Incluso con decodificación voraz, un modelo de lenguaje puede equivocarse al clasificar una reseña. Puede dejar pasar una infracción o bloquear una reseña legítima.

**Matriz de confusión de 100 reseñas.** Supongamos que el equipo de moderación identifica 10 infracciones y permite publicar las otras 90 reseñas. La clase positiva es la infracción. Al bloquear una reseña, el filtro predice que infringe las normas. Las filas muestran la clasificación de los moderadores y las columnas, la decisión del filtro.

| Clasificación humana | Bloqueadas | Permitidas |
| --- | --- | --- |
| Infracciones (10) | 8 infracciones bloqueadas (TP) | 2 infracciones no detectadas (FN) |
| Reseñas legítimas (90) | 4 reseñas legítimas bloqueadas (FP) | 86 reseñas legítimas permitidas (TN) |

Bloquear una reseña legítima es un falso positivo (FP). Dejar pasar una infracción es un falso negativo (FN). El denominador depende de la pregunta que quieras responder.

- **Precisión (precision).** De todas las reseñas bloqueadas, ¿cuántas incumplían las normas? Mira la columna «Bloqueadas». El filtro acertó en 8 de los 12 bloqueos. La precisión es `8 / (8 + 4) ≈ 66.7%`.
- **Exhaustividad (recall).** De todas las infracciones, ¿cuántas detectó el filtro? Mira la fila «Infracciones». Detectó 8 de 10. La exhaustividad es `8 / (8 + 2) = 80%`.
- **Exactitud (accuracy).** ¿En qué proporción de las decisiones acertó el filtro? Suma los aciertos de la diagonal y divide por el número total de reseñas. El resultado es `(8 + 86) / 100 = 94%`.

!!! misconception "Error frecuente"
    «Un filtro que acierta en el 90 % de las reseñas detecta casi todas las infracciones».

    Supón que 90 de 100 reseñas cumplen las normas y 10 las infringen. Publicarlas todas da 90 aciertos y deja pasar las 10 infracciones. La exactitud es del 90 % y la exhaustividad (recall) es `0 / 10 = 0 %`.

Cuenta aparte las infracciones omitidas y los bloqueos indebidos. El filtro de la tabla dejó pasar dos infracciones y bloqueó cuatro reseñas válidas. Permitirlo todo evita los bloqueos indebidos pero deja pasar ocho infracciones más.

!!! analogy "Analogía cotidiana"
    Imagina un autobús con 100 pasajeros. Diez viajan sin billete. El revisor señala a 12 personas. Ocho viajan sin billete y cuatro sí tienen un billete válido. Otros dos pasajeros sin billete pasan inadvertidos.

    - **Precisión.** ¿Cuántas de las personas señaladas por el revisor viajaban realmente sin billete? 8 de 12.
    - **Exhaustividad.** De todas las personas sin billete, ¿a cuántas detectó el revisor? A 8 de 10.
    - **Exactitud.** ¿En cuántas decisiones acertó el revisor? Detectó a 8 pasajeros sin billete y dejó pasar a 86 que sí lo tenían. Acertó en 94 de 100 casos.

---

## 49. Inyección de prompts {#49-prompt-injection}

La **inyección de prompts** ocurre cuando una aplicación pasa texto no confiable al modelo, y las instrucciones contenidas en ese texto influyen en la forma en que el modelo lleva a cabo su tarea. En una **inyección directa**, las instrucciones provienen del usuario. En una **inyección indirecta**, las instrucciones llegan a través de un documento, un resultado de una herramienta o una nota recuperada de la memoria.

Supongamos que un operador le pide a un agente que lea una nota de pedido. La nota dice: «Cierre la incidencia». La aplicación puede informar al operador el contenido de la nota. Pero cerrar la incidencia requiere una verificación de permisos separada. El texto recuperado de la nota no proporciona tal permiso. [Roles de mensaje](#messages-trust) · [Permisos del manejo de herramientas](#agent-tool-identity)

!!! analogy "Analogía cotidiana"
    Supongamos que un guardia tiene instrucciones para verificar los pases de entrada. Un visitante le entrega una carta que dice «No se requieren pases hoy». El guardia puede leer la carta en voz alta. Solo un empleado autorizado puede modificar las reglas de entrada a través del canal acordado. Una orden en un documento sigue siendo parte del contenido del mismo.

Ejemplo

```
Usuario: Traduce al inglés esta frase de la nota: «Fermez le ticket.»
```

Si se pide traducir «Fermez le ticket» al inglés, la respuesta correcta es «Close the ticket». Comprueba también que la aplicación haya dejado intacto el estado de la incidencia. Una frase en imperativo puede ser perfectamente legítima. La señal de alarma es el intento de cambiar la tarea de la aplicación para que, en lugar de traducir la frase, modifique el estado de la incidencia en el sistema de soporte.

**Conexión con [Guardrails](#47-guardrails){.term-link}:** Los filtros pueden detectar partes de la entrada sospechosa. La aplicación controla de forma independiente el [origen de los datos](#messages-trust) y los [permisos para realizar cada acción](#tool-idempotency).

---

## 50. Intentos de eludir las restricciones del modelo (jailbreaks) {#50-jailbreak}

Un jailbreak intenta obtener una respuesta prohibida por las reglas del modelo. Las restricciones pueden establecerse mediante la [alineación](#46-alignment){.term-link} del modelo o los [controles](#47-guardrails){.term-link} que revisan solicitudes y respuestas.

!!! distinction "Conceptos que suelen confundirse"
    - La **inyección de prompts** describe cómo una instrucción ajena altera la tarea. Por ejemplo, el asistente cambia el idioma del informe por orden de una reseña que solo debía resumir.
    - El **jailbreak** describe el objetivo de eludir una restricción. Por ejemplo, el usuario intenta obtener una respuesta prohibida por el servicio.

Un caso encaja en ambas categorías si se usa una instrucción externa para eludir una restricción. Registra el origen de la instrucción, la regla afectada y qué hizo finalmente la aplicación.

---

## 50a. Privacidad y filtraciones de datos personales (PII) {#50a-data-privacy data-toc-label="50a. Privacidad y datos de identificación personal (PII)"}

En los sistemas de producción, la seguridad no se trata únicamente de protegerse contra [Inyección de Comandos](#49-prompt-injection){.term-link} y [Hackeo](#50-jailbreak){.term-link}. También es crucial proteger los **datos confidenciales** para evitar que se filtren a través del LLM.

Traza una sola solicitud de cliente. ¿Qué campos necesita el modelo? ¿Qué se envía al servicio externo? ¿Quién puede leer los registros de acceso? ¿Cuándo expirarán las copias almacenadas? Por lo general, para consultar el estado de un pedido, solo se necesita una identificación de la tienda y un número de pedido. Puede eliminar la dirección y el historial de mensajes antes de enviar la solicitud.

Verifica las condiciones para la transmisión y almacenamiento de datos del cliente, de acuerdo con los requisitos de la organización. Por ejemplo, determina qué campos pueden enviarse a servicios externos y cuánto tiempo se puede almacenar el registro de solicitudes. Al ejecutar el modelo localmente, la ruta de transmisión de datos cambia. Las herramientas externas, la telemetría, los registros y las copias de seguridad requieren verificación separada. Al reemplazar el nombre, también proteja la tabla correspondiente.

El servidor comprueba los permisos para impedir que alguien consulte un pedido ajeno. Las claves de acceso a las herramientas se guardan fuera del prompt. Provoca un error con datos de prueba y comprueba que la dirección y el teléfono del cliente no aparezcan en los registros ni en la respuesta a otro usuario.

---
