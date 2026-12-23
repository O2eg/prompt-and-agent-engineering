# Entrenamiento y adaptación de un modelo {#iii}

En la primera lectura, fíjate en [qué aprende un modelo durante el preentrenamiento](#pretraining-next-token) y [cómo cambian sus respuestas al entrenarlo con ejemplos de instrucciones](#21-instruction-tuning-instruction-following). Después, pasa a [definir tu propia tarea](#task-acceptance). Vuelve a los métodos de entrenamiento y adaptación cuando necesites elegir un modelo o ajustarlo.

## Cómo aprende un modelo a predecir el siguiente token {#pretraining-next-token}

En el **preentrenamiento** autorregresivo, el modelo aprende a continuar un texto. El propio texto proporciona los tokens que debe predecir. Esta forma de obtener ejemplos de entrenamiento se llama *aprendizaje autosupervisado*.

!!! use-cases "Cuándo te será útil"
    - Preparar pares de instrucción y respuesta de referencia para el ajuste fino y elegir qué tokens incluir en la pérdida.
    - Verificar que el programa empareje cada posición de entrada con el token siguiente.

Supongamos que «Snow falls tonight» se divide en exactamente tres tokens. Para calcular la pérdida, tomamos los dos primeros («Snow», «falls») como **entradas** y los que les siguen («falls», «tonight») como **objetivos**. Las probabilidades de la tabla son ilustrativas.

| Prefijo visible | Token que viene a continuación | Probabilidad que le asigna el modelo | Pérdida en bits |
| --- | --- | --- | --- |
| Snow | falls | 1/2 | −log₂(1/2) = 1 |
| Snow falls | tonight | 1/8 | −log₂(1/8) = 3 |

Durante el entrenamiento con «Snow falls tonight», el modelo podría preferir «melts» después de «Snow». Aun así, para predecir la tercera palabra recibe el prefijo real «Snow falls». Esta técnica se llama *teacher forcing*. La máscara causal permite calcular las dos predicciones en una sola pasada sin que ninguna posición vea el token que le corresponde predecir.

Si cada posición del texto de entrenamiento tiene un solo token objetivo, su pérdida (loss) es `−log p`, donde `p` es la probabilidad que el modelo asigna a ese token. Cuanto menor es la probabilidad, mayor es la pérdida. Es la entropía cruzada con un objetivo codificado como vector one-hot, también llamada log-verosimilitud negativa (NLL).

**¿Cómo aprende el modelo a partir de la pérdida?** Los pesos del modelo son valores ajustables, como los coeficientes que transforman un vector de entrada en una consulta Q. El gradiente indica cómo variaría la pérdida si modificáramos ligeramente cada peso. El optimizador usa esa información para ajustar los pesos para reducir la pérdida.

!!! distinction "Conceptos que suelen confundirse"
    - Los **pesos del modelo**, como los coeficientes que transforman un vector de entrada en una consulta Q, cambian durante el entrenamiento y se guardan en el modelo.
    - El modelo recalcula los **pesos de atención** (como ¾ y ¼ en §8) para cada entrada.

**De la pérdida a la [perplejidad](#12-perplexity).** Con logaritmos en base 2, la pérdida media de la tabla es `(1 + 3) / 2 = 2` bits. Al elevar 2 a esa potencia obtenemos 4. Con logaritmos naturales, la pérdida media es `ln 4` nats. La operación inversa da el mismo resultado, `exp(ln 4) = 4`. [Modelado causal del lenguaje](https://huggingface.co/docs/transformers/tasks/language_modeling) y [perplejidad](https://huggingface.co/docs/transformers/perplexity)

**¿Qué cambia entre el ajuste fino supervisado (SFT) y la generación?** En el SFT puedes entrenar al modelo con pares de instrucciones y respuestas de referencia. Por ejemplo, a «¿Qué tipo de precipitación se menciona en “Esta noche nevará”?» le corresponde «nieve». Si calculas la pérdida solo sobre la respuesta, la pregunta aporta contexto y únicamente los tokens de la respuesta cuentan para la pérdida. Durante la generación habitual no hay respuesta de referencia y los pesos se mantienen fijos. Cada token elegido por el decodificador pasa a formar parte del prefijo del paso siguiente. [Modalidades de SFT](https://huggingface.co/docs/trl/sft_trainer)

```text
posición         1                   2
entrada          Snow                falls
prefijo visible  Snow                Snow falls
objetivo         falls               tonight
pérdida          −log₂ P(falls)      −log₂ P(tonight)   (dado el prefijo)
```

!!! analogy "Analogía cotidiana"
    **Imagina que tapas el resto de una frase.** Un estudiante ve «Snow» y reparte sus apuestas entre las posibles palabras siguientes. El profesor destapa «falls». Cuanto menos haya apostado el estudiante por esa palabra, más pierde. Ahora vuelve a apostar con «Snow falls» a la vista. Cuando escriba su propio relato, tendrá que continuar a partir de las palabras que él mismo haya elegido.

---

## 21. Cómo enseñar al modelo a seguir instrucciones (instruction tuning) {#21-instruction-tuning-instruction-following}

Un modelo base aprende a continuar el texto que recibe. Ante una pregunta, puede responderla, añadir otra a la lista o generar cualquier otra continuación plausible. El **ajuste para seguir instrucciones** entrena al modelo con ejemplos de lo que se espera que haga cuando recibe una instrucción.

!!! use-cases "Cuándo te será útil"
    - Elegir entre las versiones base y de chat de un modelo para un asistente de soporte.
    - Averiguar por qué un modelo local amplía la lista de preguntas y deja sin responder la primera.

**Qué implica para tus prompts.** Si usas un modelo de chat, presenta los mensajes en el formato que se utilizó durante el entrenamiento. [Cómo aplicar la plantilla de chat](#30-prompt-template-chat-template)

---

## 22. Aprendizaje a partir de preferencias humanas (RLHF, DPO y PPO) {#22-rlhf-dpo-ppo}

Al entrenar con preferencias humanas, el modelo aprende qué respuesta prefiere el evaluador entre varias opciones.

!!! use-cases "Cuándo te será útil"
    - Decidir cómo aprovechar en el ajuste fino las elecciones guardadas de los operadores entre dos respuestas.
    - Determinar si necesitas entrenar otro modelo para puntuar respuestas.

Supongamos que un revisor compara dos respuestas a la misma pregunta y prefiere la que describa con precisión la política de devolución. Existen varias formas de entrenar un modelo utilizando ese par de datos.

- En el **aprendizaje por refuerzo con retroalimentación humana (RLHF)** clásico, las personas comparan pares de respuestas. Sus preferencias sirven para entrenar un modelo de recompensa que puntúa respuestas nuevas. Un algoritmo de aprendizaje por refuerzo como **PPO** usa esas puntuaciones para actualizar el modelo que genera las respuestas.
- **DPO entrena directamente al modelo con pares de respuestas.** En cada par se indica cuál prefirió el evaluador. El objetivo es favorecer esa respuesta frente a la descartada, tomando como referencia las probabilidades de otro modelo. El método original prescinde de un modelo de recompensa independiente y de la generación de nuevas respuestas en cada ronda de aprendizaje por refuerzo. [Artículo sobre DPO](https://arxiv.org/abs/2305.18290)

!!! analogy "Analogía cotidiana"
    Según las evaluaciones de los probadores, un juez puede ser entrenado para asignar puntuaciones a los nuevos platos. Otra opción es mostrar al chef un par de recetas, y luego ver qué receta se prefería en cada caso. Ambas procedimientos dependen de lo que realmente valoraron los probadores.

El entrenamiento de las preferencias influye en las respuestas que un modelo tiende a dar y en las solicitudes que tiende a rechazar. Aun así, es posible que cometa errores en cualquier solicitud dada.

---

## 23. Ajuste fino y adaptadores (LoRA y QLoRA) {#23-fine-tuning-lora-qlora}

El **ajuste fino** consiste en seguir entrenando un modelo ya entrenado con datos elegidos para una tarea o un ámbito concreto.

!!! use-cases "Cuándo te será útil"
    - Enseñar al modelo a distinguir categorías de consultas que sigue confundiendo tras aclarar la instrucción y añadir ejemplos.
    - Estimar si la memoria de la GPU alcanza para ajustar todos los pesos o conviene probar un adaptador.
    - Preparar adaptadores intercambiables para distintas tareas con un mismo modelo base.

- El **ajuste fino completo** actualiza todos los pesos del modelo base. Para entrenarlo hace falta memoria para los pesos, los gradientes, el estado del optimizador y los resultados intermedios. Para un modelo pequeño puede bastar un solo dispositivo. En modelos más grandes, el número de dispositivos depende del tamaño del modelo, la precisión numérica, la longitud de las secuencias y la memoria disponible.
- **LoRA (Low-Rank Adaptation)** mantiene fijos los pesos del modelo base y entrena pares de matrices que introducen ajustes de bajo rango en las capas elegidas. El tamaño del adaptador depende del rango, del número de capas y de las dimensiones de las matrices.
- **QLoRA** mantiene fijos los pesos cuantizados del modelo base mientras se entrenan los adaptadores. Los autores consiguieron entrenar un adaptador para un modelo de 65 000 millones de parámetros en una sola GPU de 48 GB. La memoria necesaria depende también de la longitud de las secuencias y del tamaño del lote. [Dettmers et al., QLoRA](https://arxiv.org/abs/2305.14314)

En una capa lineal con un adaptador LoRA, la entrada `x` toma dos caminos. La matriz base `W` se mantiene fija, mientras que el entrenamiento actualiza `A` y `B`. Para simplificar el ejemplo, establecemos el factor de escalado para la actualización en 1. Al desactivar el adaptador, solo queda el camino superior en el diagrama.

```{.text .ascii-diagram role="img" aria-label="Una de las ramas aplica la matriz congelada W a la entrada. La otra rama aplica primero A y luego B. Las dos ramas se suman en el resultado final."}
         +--> W (fija) --------> W x ------+
         |                                 |
Entrada x+                                +--> (+) --> salida
         |                                 |
         +--> A --> B ---------> B (A x) --+
          matrices entrenables
```

**¿Cuántos parámetros hay que entrenar?** Supongamos que tanto la entrada como la salida de una capa son vectores de 100 componentes. La matriz `W` contiene `100 × 100 = 10 000` coeficientes. En la rama inferior del diagrama, la matriz `A` reduce el vector de 100 componentes a 4 y la matriz `B` vuelve a ampliarlo a 100. Así podemos sumar la corrección a la salida de la rama superior.

El adaptador solo tiene `100 × 4 + 4 × 100 = 800` parámetros entrenables. La dimensión intermedia de 4 limita a 4 el rango de la matriz de actualización. La capa sigue usando los 10 000 pesos originales para calcular la salida, pero esos pesos permanecen fijos durante el entrenamiento del adaptador.

**Cómo estimar la memoria para el ajuste fino.** Supón un modelo de 4000 millones de parámetros y un adaptador de 10 millones. Una GPU almacena los pesos y todo lo necesario para actualizarlos. Cada parámetro entrenable requiere aquí cuatro números FP32 de 4 bytes (peso, gradiente y dos valores de estado de Adam), es decir, `4 × 4 = 16` bytes. Para la parte congelada cuenta solo los pesos. Aquí 1 GB equivale a mil millones de bytes.

| Método | Pesos congelados | Parámetros entrenables, gradientes y estado de Adam | Total |
| --- | --- | --- | --- |
| Ajuste completo en FP32 | Ninguno | 4000 millones × 16 bytes | 64 GB |
| LoRA con base FP16 | 4000 millones × 2 bytes = 8 GB | 10 millones × 16 bytes = 0,16 GB | 8,16 GB |
| QLoRA con base de 4 bits | 4000 millones × 4 bits / 8 = 2 GB | 10 millones × 16 bytes = 0,16 GB | 2,16 GB |

Con 8 GB libres solo cabe probar QLoRA en este ejemplo. Faltan las escalas de cuantización, capas con otra precisión, resultados intermedios y búferes. Ejecuta varios pasos de entrenamiento con actualización de pesos en una copia del adaptador. Mide el pico de memoria con el ejemplo más largo y el tamaño de lote elegido. Si cambias de precisión u optimizador, recalcula los bytes por parámetro entrenable.

!!! analogy "Analogía cotidiana"
    Imagina que se ha aplicado una capa transparente sobre el mapa de la ciudad, con indicaciones de rutas alternativas temporales. La ruta hacia la estación de tren ha cambiado, aunque nada se ha eliminado del propio mapa. Una ruta alternativa obsoleta puede incluso prolongar el viaje. De manera similar, un adaptador LoRA separado puede empeorar los resultados en situaciones donde los pesos subyacentes permanecen inmutables.

Antes de entrenar el modelo adicionalmente, prepara las preguntas de prueba y las respuestas esperadas. Si el modelo carece de datos relevantes, proporciónale la información necesaria (por ejemplo, las políticas de retorno actuales). Si la respuesta no sigue el formato requerido, aclare las instrucciones y muestra un ejemplo de una respuesta correcta. Cuando el modelo comete el mismo error repetidamente en los datos de prueba, podrá determinarse si es necesario realizar más entrenamiento. Las instrucciones y ejemplos presentes en las preguntas de prueba son útiles incluso después de que el modelo haya sido adaptado.

---

## 24. Cuantización de pesos, GGUF, GPTQ, AWQ y EXL2 {#24-quantization-gguf-gptq-awq-exl2}

La cuantización reduce la precisión numérica de los pesos del modelo, para ahorrar memoria y, potencialmente, acelerar la inferencia.

!!! use-cases "Cuándo te será útil"
    - Elegir una variante que quepa en tu GPU junto con su caché KV.
    - Valorar el ahorro de memoria cuando el modelo debe copiar sin errores los números de pedido del texto al JSON.

| Formato o método | Finalidad |
| --- | --- |
| GGUF | Contenedor para pesos y metadatos. Puede almacenar tensores de varios tipos, incluyendo tensores de tipo F16 y tensores cuantificados. |
| GPTQ | Usa las entradas de la capa en los ejemplos de calibración para estimar cómo afectará el redondeo de los pesos a la salida. Cada vez que cuantiza un peso, ajusta los restantes para reducir el error. |
| AWQ | Se utilizan estadísticas de activación para identificar los canales que son particularmente sensibles a los errores de redondeo. Además, se eligen las escalas de los canales antes de la cuantificación. |
| EXL2 | Formato: ExLlamaV2. Para diferentes partes del modelo, se pueden elegir diferentes profundidades de bits y especificar el número promedio de bits por peso. |

**¿Qué es la activación?** Se refiere a los valores que recibe o calcula una capa durante el procesamiento de una entrada específica. Por ejemplo, en varios ejemplos, uno de los números de entrada a menudo resulta ser mayor de lo esperado. Cuando este número se multiplica por el peso, incluso un pequeño error de redondeo puede afectar significativamente el resultado. Tanto GPTQ como AWQ utilizan ejemplos de entradas. La característica distintiva de AWQ es que determina la escala adecuada para cada componente del vector de entrada.

Las etiquetas Q8, Q5 y Q4 designan familias de métodos de cuantización con distintas precisiones. El espacio que ocupa el modelo y su velocidad de ejecución también dependen de los factores de escala, de la combinación de tipos de tensores y de las operaciones que admite el hardware.

**¿Cabrá el modelo durante la generación?** Supón que tienes 8 GiB libres en la GPU. El registro de prueba indica 4,5 GiB para los pesos cuantizados. Reserva 1 GiB para búferes y otros gastos. Para la caché KV quedan `8 − 4,5 − 1 = 2,5 GiB`. Si en FP16 cada conversación de 8192 posiciones ocupa 1 GiB (§10), caben dos y sobran 0,5 GiB. Tres exigirían 8,5 GiB en total. La precisión de los pesos por sí sola no determina la de la caché.

!!! analogy "Analogía cotidiana"
    Si las dimensiones de los paneles se registran con arreglo a los centímetros más cercanos, la documentación se vuelve más sencilla. Para un estante, tal precisión puede ser suficiente. Sin embargo, la unión entre dos componentes no estará perfectamente alineada. Consulta la tarea específica para la cual se requieren las mediciones.

Prueba ambos modelos, original y cuantizado, con los mismos correos con números de pedido. Analiza el JSON y coteja cada número carácter por carácter con la referencia, incluidos guiones y ceros iniciales. Cuenta aparte las respuestas imposibles de analizar. Si no se admite perder ningún número, investiga incluso un único fallo. Mide pico de memoria y latencia con dos solicitudes largas simultáneas.

---

## 25. Destilación de conocimiento {#25-distillation}

En la destilación, el modelo alumno aprende a imitar al profesor. Por ejemplo, uno pequeño puede aprender a clasificar consultas por tema como lo hace uno grande.

!!! use-cases "Cuándo te será útil"
    - Abaratar la clasificación masiva de consultas si el modelo grande acierta pero cada llamada es cara.
    - Transferir la extracción de campos de documentos a un modelo pequeño que puedas ejecutar en local.
    - Comprobar si un modelo menor responde antes a consultas habituales con la exactitud requerida.

En la destilación clásica, el alumno aprende de la distribución de probabilidades del profesor. En la destilación a nivel de secuencia aprende de las respuestas generadas por el profesor. Para esta última bastan pares de solicitud y respuesta. [Kim y Rush, Sequence-Level Knowledge Distillation](https://aclanthology.org/D16-1139/)

!!! analogy "Analogía cotidiana"
    Supón que el profesor elige `A`. Si solo ve esa letra, el alumno no sabe si el profesor asignó a `A` y `B` un 51 % y un 49 % o un 99 % y un 1 %. En ambos casos gana `A`, pero solo en el primero `B` queda cerca.

Antes de entrenar al alumno, reserva consultas con categorías conocidas. Compara los errores, el tiempo de respuesta y el coste de ambos modelos. Examina aparte cuándo el alumno repitió un error del profesor.

---

## 26. Mezcla de expertos (MoE) {#26-mixture-of-experts-moe}

Un modelo de mezcla de expertos (MoE) contiene varias subredes llamadas «expertos». En una capa MoE dispersa, solo algunos de ellos procesan cada token. Así, un modelo con muchos parámetros puede mantener un coste de cálculo moderado por token.

!!! analogy "Analogía cotidiana"
    Imagina un gran hospital con docenas de especialistas. Cuando un paciente llega, es remitido a 2 o 3 médicos que son realmente los más adecuados para manejar ese caso en particular, en lugar de a todos los médicos del hospital. La competencia general del hospital es impresionante, pero cada caso es manejado por un pequeño equipo de expertos.

En cada capa MoE de Mixtral 8×7B, un enrutador elige dos de los ocho expertos para procesar cada token. También intervienen las capas compartidas. Conviene distinguir cuántos parámetros se activan por token, cuánta memoria hace falta para guardar todos los pesos y cuánto tarda el usuario en recibir la respuesta. [Arquitectura de Mixtral](https://arxiv.org/abs/2401.04088)

!!! misconception "Error frecuente"
    «Si se activan dos de ocho expertos, basta una cuarta parte de la memoria para todos los pesos».

    El enrutador puede elegir otra pareja para el siguiente token. Para almacenar todos los pesos cuenta cada experto y las capas compartidas. El número de activos ayuda a estimar el cómputo por paso.

---

## 27. Olvido catastrófico durante el ajuste fino {#27-catastrophic-forgetting}

El olvido catastrófico ocurre cuando el [ajuste fino](#23-fine-tuning-lora-qlora){.term-link} con datos nuevos perjudica considerablemente tareas que el modelo dominaba.

!!! use-cases "Cuándo te será útil"
    - Elegir qué habilidades conservar antes del ajuste fino.
    - Averiguar por qué un adaptador mejora la clasificación por tema pero omite más números de pedido.
    - Decidir si desplegar el modelo actualizado para todas las tareas de soporte.

**¿Qué cambia al usar [LoRA](#23-fine-tuning-lora-qlora)?** Los pesos del modelo base permanecen fijos durante el entrenamiento, pero al activar el adaptador cambian las salidas de las capas en las que interviene. El modelo puede rendir peor en tareas que antes resolvía bien. Si guardas el adaptador por separado y conservas intacto el modelo base, puedes desactivarlo para recuperar el comportamiento original. [Experimentos con LoRA](https://arxiv.org/abs/2405.09673)

Compara el mismo modelo con el adaptador activado y desactivado en dos conjuntos de validación. Usa uno para la tarea nueva, clasificar incidencias, y otro para una habilidad previa, extraer números de pedido. Si empeora la extracción, incorpora al entrenamiento otros ejemplos de esa tarea y repite la comparación con los mismos conjuntos de validación. Reserva ejemplos de ambas tareas para la [evaluación final](#eval-paired-holdout).

---

## 28. Sobreajuste y subajuste {#28-overfitting-underfitting}

Supón que el clasificador comete más errores tras el ajuste. Compara ejemplos de entrenamiento, consultas nuevas del mismo tipo y la tarea anterior. Cada prueba responde a una pregunta distinta.

!!! distinction "Conceptos que suelen confundirse"
    - **Sobreajuste.** El modelo acierta en el entrenamiento pero empeora mucho con ejemplos nuevos de la misma distribución.
    - **Subajuste.** El modelo apenas aprendió los patrones y falla incluso con ejemplos de entrenamiento.
    - **Olvido catastrófico (§27).** El modelo empeora en la tarea anterior. Evalúalo con los mismos ejemplos de esa tarea antes y después del ajuste.

**Una sola tarea.** Acertar el tema en 99 de 100 consultas de entrenamiento y en 68 de 100 nuevas del mismo tipo supone una diferencia de 31 puntos porcentuales. Para detectar olvido faltan los resultados de la tarea anterior antes y después del ajuste.

!!! analogy "Analogía cotidiana"
    Imagina a un estudiante que puede resolver problemas de práctica comunes, pero se encuentra en dificultades cada vez que el examinador reformula los mismos problemas. Esa situación se asemeja al fenómeno del sobreajuste. Un estudiante que tiene dificultades incluso con problemas comunes puede necesitar seguir aprendiendo el método subyacente.

**¿Sobreajuste o cambio en los datos?** Supongamos que [ajustas un modelo](#23-fine-tuning-lora-qlora) con incidencias breves en ruso y observas errores en producción. Primero, evalúalo con incidencias independientes del mismo tipo y con la misma configuración. Una gran diferencia entre el rendimiento en entrenamiento y en esa prueba apunta al sobreajuste. Si el modelo supera la prueba pero falla en incidencias largas y bilingües, comprueba cómo han cambiado los idiomas y la longitud de las consultas reales. Ambos problemas pueden coexistir. [Cómo comparar los datos de entrenamiento y de prueba](https://developers.google.com/machine-learning/crash-course/overfitting/overfitting)

---

## 29. Comparación de modelos con pruebas de referencia como MMLU, HumanEval y GSM8K {#29-benchmark-mmlu-humaneval-gsm8k}

Pruebas estándar de las capacidades del modelo

| Prueba de referencia | Lo que mide |
| --- | --- |
| MMLU | Conocimiento en 57 temas diferentes, desde la física hasta el derecho. |
| HumanEval | Generación de código en Python |
| GSM8K | Problemas de matemáticas escolares |
| HellaSwag | Sentido común |
| ARC | Razonamiento científico |
| TruthfulQA | Resistencia a las alucinaciones |

!!! misconception "Error frecuente"
    «El primer modelo de la clasificación también será el mejor para nuestra tarea».

    Supón que necesitas extraer datos de facturas. MMLU mide el rendimiento en preguntas de distintas disciplinas. Compara los modelos con las mismas facturas por la proporción de campos JSON correctos.

**Pruebas modernas (2024–2025):**

| Prueba de referencia | Lo que mide |
| --- | --- |
| GPQA | Preguntas relacionadas con los estudios de posgrado en física, química y biología. |
| MATH / AMC | Problemas matemáticos complejos (de nivel olímpico) |
| SWE-bench | Corrección de errores reales en repositorios de GitHub |
| LiveBench | Actualiza las tareas para reducir el solapamiento con los datos de entrenamiento. |
| Chatbot Arena | Recoge las preferencias de los participantes al comparar dos respuestas a una misma consulta. |
| IFEval | Grado de cumplimiento de las instrucciones |
| BigCodeBench | Generando código que utiliza bibliotecas y API’s |

**Saturación de una prueba de referencia (benchmark saturation).** Si casi todos los modelos resuelven 99 de 100 tareas, la puntuación final apenas te ayuda a elegir. Compara los casos concretos en los que falla cada modelo y añade ejemplos más difíciles de tu aplicación. El 90 % no es un umbral universal de saturación. Ten en cuenta el tamaño de la muestra, la variabilidad de los resultados y las diferencias que importan en tu tarea.

**Contaminación de los datos de evaluación.** Si un problema ya apareció en el entrenamiento, el resultado puede llevarte a sobreestimar la capacidad del modelo para resolver problemas nuevos. Renovar las tareas reduce ese riesgo. En Arena, los usuarios pueden plantear preguntas conocidas o inéditas. Reserva un conjunto independiente para evaluar tu sistema y comprueba si alguno de sus ejemplos también aparece en los datos de ajuste. [LiveBench](https://arxiv.org/abs/2406.19314), [Chatbot Arena](https://arxiv.org/abs/2403.04132)

---

## 29a. Cómo influyen los datos de entrenamiento en el comportamiento del modelo {#29a-training-data data-toc-label="29a. Datos de entrenamiento"}

Los datos de entrenamiento afectan los idiomas, los hechos, los métodos de solución y las suposiciones que el modelo tiende a reproducir con más frecuencia. La arquitectura, los objetivos de entrenamiento, las preferencias, el contexto disponible y el proceso de decodificación también influyen en las respuestas específicas que produce el modelo.

!!! use-cases "Cuándo te será útil"
    - Averiguar por qué cambiar de idioma encareció el procesamiento de consultas.
    - Comprobar si se usaron copias de ejemplos de evaluación en el entrenamiento.

**Conceptos clave:**

- La **fecha de corte del conocimiento** indica hasta qué momento se supone que llega la información de entrenamiento. Nada garantiza que el modelo conozca todos los hechos anteriores a esa fecha. Puedes aportar datos más recientes en la propia solicitud o recuperarlos de fuentes externas.
- **Coste de tokenización.** Toma mensajes equivalentes en distintos idiomas y cuenta cuántos tokens produce el mismo tokenizador en cada idioma. El resultado depende del idioma, del corpus y del tokenizador. El número de tokens por sí solo no mide la calidad de la respuesta.
- **Contaminación de los datos.** Si el entrenamiento incluye ejemplos del [conjunto de evaluación](#29-benchmark-mmlu-humaneval-gsm8k), la puntuación puede sobrestimar la capacidad del modelo para resolver tareas nuevas. Que un ejemplo aparezca en ambos conjuntos no demuestra que el modelo recordara la respuesta.
- **Bias en los datos** - Si los datos de entrenamiento contienen más textos con ciertas opiniones políticas, contextos culturales o estilos específicos, entonces el modelo reproducirá esos patrones. Esto no representa una «opinión» del modelo; es simplemente un reflejo estadístico de los datos de entrenamiento.

**Para el ingeniero de prompts:**

- Prueba prompts equivalentes en los idiomas que usas a diario y compara los resultados en las mismas tareas. Anota la longitud de la entrada, los errores y el coste.
- Si la respuesta depende de datos actualizados, envíe el documento junto con la fecha de publicación (por ejemplo, una nueva lista de precios). Luego, verifica la respuesta basándose en esa información. No basta con un solo error para determinar si el hecho se ha encontrado durante el proceso de entrenamiento.

Por muchos datos que haya visto el modelo, una respuesta concreta puede ser falsa. Si un dato importa para la decisión del usuario, cita una fuente que pueda consultar y comprueba que respalda la conclusión. [Cómo fundamentar una respuesta en fuentes verificables](#39-grounding)

---
