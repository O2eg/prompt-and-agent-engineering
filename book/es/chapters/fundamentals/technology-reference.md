# Guía de consulta sobre recuperación de documentos y protocolos {#technology-reference}

Cuando una respuesta contradice un documento, empieza por [verificar la citación](#rag-evidence). Esta sección abarca lo que sigue, desde el ajuste de la recuperación hasta la adición de monitoreo y la conexión a servicios externos.

## 41a. Modelos de embeddings y bases de datos vectoriales {#41a-embedding-models-vector-db data-toc-label="41a. Modelos de embeddings y bases de datos vectoriales"}

En un sistema de [RAG](#40-rag-retrieval-augmented-generation) se pueden buscar documentos por palabras clave, por vectores o con una combinación de ambos métodos. Para usar [vectores](#6-embedding) densos, hay que decidir cómo codificar los documentos y las consultas, dónde almacenar los vectores y con qué métrica compararlos.

### Cómo representan los modelos de embeddings las consultas y los documentos para la búsqueda {#41a-embedding-models}

Los modelos de embeddings para búsqueda se entrenan para situar cerca, en el espacio vectorial, las consultas y los fragmentos que responden a ellas. Es habitual utilizar un modelo específico para esta tarea.

!!! misconception "Error frecuente"
    «El nuevo modelo tiene la misma dimensión de embeddings, así que podemos reutilizar el índice sin comprobarlo».

    Supón que el codificador anterior asignó el mismo vector `(1, 0)` a una consulta y a un documento pertinente. El nuevo codificador intercambia los dos ejes. La consulta pasa a tener el vector `(0, 1)` y el índice conserva `(1, 0)` para el documento. El ángulo entre ambos es de 90°, por lo que la similitud del coseno baja de 1 a 0.

Si cambias de modelo de embeddings, comprueba que los codificadores de consultas y documentos sigan siendo compatibles. Mide también Recall@k con consultas para las que sepas qué fragmentos son pertinentes. Las dimensiones de la tabla proceden de las fichas de los modelos consultadas el 10 de diciembre de 2026.

| Modelo | Dimensiones | Descripción |
| --- | ---: | --- |
| `text-embedding-3-small` / `text-embedding-3-large` | 1536 / 3072 por defecto | Para estos modelos de API, se admite la reducción de dimensionalidad. [Documentación de OpenAI](https://developers.openai.com/api/docs/guides/embeddings) |
| `voyage-3` | 1024 | Búsqueda en varios idiomas. [Descripción de Voyage IA](https://docs.voyageai.com/docs/embeddings) |
| `BAAI/bge-m3` | 1024 | Además de la representación vectorial densa, el modelo también admite otras formas de representación para la búsqueda. [BGE-M3 Card](https://huggingface.co/BAAI/bge-m3) |
| `intfloat/e5-mistral-7b-instruct` | 4096 | La consulta de búsqueda debe estar formateada con instrucciones detalladas para realizar la tarea. [E5-Mistral Card](https://huggingface.co/intfloat/e5-mistral-7b-instruct) |
| `embed-multilingual-v3.0` | 1024 | La variante `light` de esa misma generación produce vectores de 384 dimensiones. [Documentación de Cohere](https://docs.cohere.com/docs/cohere-embed) |

**Métricas de similitud:**

- La **similaridad coseno** es igual al coseno del ángulo entre los vectores que no son nulos. Este valor se encuentra dentro del rango de [-1, 1]. Los vectores unitarios (1, 0) y (−1, 0) producen un valor de −1. Normalizar la longitud del vector no cambia su dirección.
- El **producto interior** tiene en cuenta tanto la dirección como la longitud de los vectores. Para dos vectores de unidad, es equivalente a la similitud en coseno. Indica si el servicio de búsqueda devuelve la similitud original, la distancia, o la puntuación transformada.
- **Distancia euclidiana** - Se trata de una medida estándar de la distancia entre puntos. Cuanto menor sea el valor, más cercanos estarán los dos puntos.

**En la práctica**, al elegir un modelo de embedding, verifica con qué frecuencia el fragmento deseado aparece entre los primeros k resultados de sus consultas. Si se encuentra ese fragmento, pero no está presente en el prompt, entonces verifique la siguiente [selección del fragmento](#rag-evidence).

### Bases de datos vectoriales {#41a-vector-db}

En la búsqueda de vecinos más cercanos (nearest neighbor search), el sistema compara vectores. Por ejemplo, puede localizar los diez fragmentos cuyos vectores estén más cerca del vector de la pregunta. Puedes usar una biblioteca de indexación, un almacén independiente o una extensión de la base de datos que ya utilizas. Por ejemplo, en PostgreSQL con pgvector puedes combinar la búsqueda de vecinos más cercanos con condiciones de igualdad sobre otros campos.

| Almacén vectorial o biblioteca | Tipo | Características |
| --- | --- | --- |
| FAISS | Biblioteca de indexación de vectores | El índice de la CPU puede ser escrito y leído utilizando las funciones `write_index` y `read_index`. El índice de la GPU se transfiere a la CPU antes de ser almacenado en el dispositivo de almacenamiento. El acceso al servidor y las transacciones son gestionadas por la propia aplicación. [Documentación FAISS](https://github.com/facebookresearch/faiss/wiki/Index-IO%2C-cloning-and-hyper-parameter-tuning) |
| Chroma | Se puede integrar en la propia aplicación | Es sencillo y adecuado para prototipos y proyectos pequeños. |
| Pinecone | Servicio en la nube | Servicio gestionado y escalable que evita administrar la infraestructura por cuenta propia |
| Qdrant | Servidor de código abierto | Implementado en Rust, con alto rendimiento y soporte de filtros |
| Weaviate | Servidor de código abierto | Modelos de embeddings integrados y búsqueda híbrida |
| pgvector | Extensión de PostgreSQL | Si ya utilizas PostgreSQL, puedes trabajar con vectores sin instalar otra base de datos. |

**Ejemplo [RAG](#40-rag-retrieval-augmented-generation) con vectores densos.** Los documentos se dividen en [secciones](#41-chunking). Se calculan los vectores y se crea un índice. Las preguntas se codifican en un formato compatible. Se encuentran las secciones más cercanas y se selecciona el contexto para fines de modelado.

---

## 41b. Reordenación de resultados y búsqueda híbrida {#41b-reranking}

Supón que un cliente busca una pieza por referencia. Comprueba primero si está entre los 50 primeros resultados y después si figura entre los cinco productos visibles.

!!! distinction "Conceptos que suelen confundirse"
    - La **búsqueda híbrida** combina candidatos de varios métodos. Una coincidencia exacta de referencia puede añadir un producto omitido por la búsqueda semántica.
    - La **reordenación** cambia el orden de los candidatos ya recuperados. Ayuda cuando otros modelos similares desplazan al producto buscado.

### Reordenación de resultados (reranking) {#41b-reranking-detail}

Tras la búsqueda inicial, un **modelo de reordenación (reranker)** vuelve a puntuar los fragmentos recuperados según su relevancia para la consulta.

- Un **codificador dual (bi-encoder)** calcula por separado los vectores de la consulta y del documento. Los vectores de los documentos se pueden calcular de antemano al crear el índice.
- Un **codificador cruzado (cross-encoder)** procesa juntos la consulta y cada documento candidato. Así puede afinar el orden de los resultados, a costa de un cálculo adicional por cada par de consulta y documento.

!!! analogy "Analogía cotidiana"
    Imagina que buscas bibliografía para un trabajo. Un bibliotecario consulta el catálogo y te trae 20 artículos que parecen pertinentes. Después, otra persona lee tu pregunta junto con cada artículo y elige los cinco que mejor la responden. El primer paso se parece al trabajo del codificador dual y el segundo, al del codificador cruzado.

**Algunos modelos de reordenación** son Cohere Rerank, BGE Reranker, Jina Reranker y Voyage Rerank.

Supón que la búsqueda inicial recupera 50 fragmentos. El modelo de reordenación elige los cinco que pasarán al contexto. Si el fragmento que necesitas no está entre esos 50, cambiar el orden no hará que aparezca. Mide con tus propias consultas cuánto mejoran los primeros resultados y cuánta latencia añade esta etapa.

### Búsqueda híbrida {#41b-hybrid-search}

La búsqueda híbrida combina los resultados de las búsquedas basadas en vectores y las búsquedas léxicas. Por ejemplo, BM25 clasifica los documentos según la similitud de los términos, teniendo en cuenta tanto la frecuencia de esos términos como la longitud del documento. Las coincidencias exactas entre los campos se verifican por separado.

| Tipo de búsqueda | Qué encuentra bien | Dónde puede fallar |
| --- | --- | --- |
| **Semántica (embeddings)** | Encuentra expresiones de significado similar, como sinónimos y paráfrasis. | Puede pasar por alto términos poco frecuentes o números de documento que deben coincidir exactamente. |
| **Léxica (BM25)** | Busca en el índice palabras concretas, nombres y símbolos poco frecuentes. | Puede pasar por alto una paráfrasis. La forma de dividir un identificador en partes depende del analizador. |
| **Híbrido** | Combina listas obtenidas a partir de palabras y sus significados. | Se requiere la alineación de los rangos. Las comprobaciones se realizan a partir de las solicitudes operativas. |

**Ejemplo.** Busca el producto `ZX-81` en un catálogo que también contenga el producto `ZX-18`. Para una coincidencia exacta, compara los códigos de los productos completos, después de aplicar la misma normalización a ambos. En una búsqueda de texto completo, un [analizador](https://www.elastic.co/docs/reference/text-analysis/analysis-standard-analyzer) puede dividir `ZX-81` en `zx` y `81`. Compara el rango del producto en las búsquedas exactas, léxicas y vectoriales.

**Práctica.** Antes de realizar el reordenamiento, verifica con qué frecuencia aparece el fragmento deseado en la lista de documentos encontrados. Después del reordenamiento, calcula con qué frecuencia aparece ese fragmento entre los resultados más importantes que la aplicación devuelve a los modelos. El reordenamiento puede hacer que un fragmento relevante se destaque más, siempre y cuando ya haya sido incluido en el conjunto de candidatos.

---

## Qué contiene la ficha de un agente A2A {#a2a-reference}

**A2A (Agent2Agent)** es un protocolo abierto de comunicación entre agentes. Por ejemplo, el agente de soporte puede pedir al del punto de recogida que averigüe hasta cuándo se guarda un pedido. En A2A 1.0, la ficha `Agent Card` describe las capacidades del agente y enumera sus interfaces en `supportedInterfaces`. Cada entrada indica la dirección, el protocolo de comunicación y la versión. La aplicación que envía la tarea elige una interfaz compatible. Aunque la firma de la ficha sea válida, el servicio debe comprobar por separado si el solicitante puede acceder a la tarea de esa tienda. [Cambios en A2A 1.0](https://a2a-protocol.org/latest/whats-new-v1/)

!!! distinction "Conceptos que suelen confundirse"
    - **MCP** permite que la aplicación del agente llame a una herramienta, por ejemplo, para consultar la fecha de recogida por número de pedido.
    - **A2A** permite delegar una tarea en otro agente. Por ejemplo, el agente del punto de recogida puede averiguar si cabe ampliar el plazo. Decide qué datos pedir y puede usar una herramienta mediante MCP.

Para saber qué tareas puede realizar el agente, busca el campo `skills` en su `Agent Card`. Para ver si admite la transmisión de respuestas en tiempo real, verifica si `capabilities.streaming = true` está configurado. [Campos de la Agent Card](https://a2a-protocol.org/latest/specification/)

!!! analogy "Analogía cotidiana"
    La guía de referencia proporciona la dirección y los servicios ofrecidos en el punto de entrega. Al seguir las instrucciones contenidas en la guía, se puede encontrar el lugar adecuado para recoger el paquete deseado. Para recoger un paquete específico, el cliente aún debe presentar un documento o código para su verificación.

## Cómo rastrear una llamada al modelo con OpenTelemetry {#otel-reference}

En el ejemplo de recogida vimos cómo reunir una traza con OpenTelemetry. Abre ahora la de una solicitud de un operador. Localiza un paso del agente y distingue las llamadas al modelo y a herramientas por los campos de los spans.

!!! use-cases "Cuándo te será útil"
    - Localizar en una traza guardada las llamadas al modelo y a herramientas de una misma solicitud del cliente.
    - Identificar el paso que causó la demora y la llamada que lo inició.

| Campo | Qué comprobar |
| --- | --- |
| `span_id` | ¿Qué llamada de individuo estás considerando actualmente? |
| `gen_ai.operation.name` | ¿Qué operación se ejecutó? Busca `chat` para una llamada al modelo en modo de conversación y `execute_tool` para la ejecución de una herramienta. |
| `gen_ai.usage.input_tokens` | Si el contador está disponible, ¿coincide con los datos reportados por el modelo? |

Indica qué versión de los acuerdos de OpenTelemetry se aplica a los nombres de los campos en su biblioteca de seguimiento. En el rastro exportado, verifica si puede vincular las solicitudes del operador con las llamadas al modelo y a las herramientas. Asegúrate de que las claves sensibles y los datos del cliente no se incluyan en los campos del rastro. [Acuerdos de OpenTelemetry para GenAI](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md)

En la ruta de solicitud del operador, abre el rango de búsqueda que contiene información sobre la llamada realizada con el instrumento utilizado para encontrar el pedido. Al principio y al final del rango, puede calcular la duración de la llamada. Al hacer clic en el rango padre, puede ver qué llamada inició la búsqueda. Si solo cuenta con exportaciones de rangsos individuales, encuentra el rango en la misma ruta cuyo `span_id` coincida con el ID del rango padre especificado en la búsqueda. [Ejemplo de rangsos padre e hijo](https://opentelemetry.io/docs/concepts/signals/traces/#traces)

!!! analogy "Analogía cotidiana"
    Imagina que un técnico anota en una orden de trabajo «Diagnóstico, 10:00-10:20» y en otra línea «Comprobación de la batería, 10:03-10:08, parte del diagnóstico». La segunda línea indica que la comprobación duró cinco minutos y a qué tarea pertenece. Su identificador permite localizarla en el registro.
