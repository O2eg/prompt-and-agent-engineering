# Cómo usa el agente los tokens y la ventana de contexto {#agent-context}

!!! principle "Principio de ingeniería"
    Si pegas todo el registro de las pruebas en el prompt, puede que no quede espacio en la ventana de contexto para el código y los requisitos. **Dale al agente el comando que ejecutaste, las líneas que rodean el primer error y la ruta al registro completo.** Con eso puede empezar a investigar y consultar más líneas si las necesita.

Supongamos que una aplicación móvil comienza a fallar en el proceso de compilación después de una actualización del compilador. El registro contiene miles de líneas de información. Los últimos cien registros indican que las etapas dependientes fueron canceladas. Si se envía solo el final del registro, el agente podrá ver las consecuencias del error. Pero si se envía todo el archivo, es posible que el agente tenga que revisar la mayor parte del contenido antes de que pueda examinar el módulo correspondiente.

Dale al agente el comando de compilación, la versión del compilador, el primer fragmento del registro que ayude a explicar el error y la ruta al registro completo. Indica también la última versión que compilaba sin errores. Los datos que conviene añadir dependen de la hipótesis. Si sospechas que dos dependencias son incompatibles, comparte los archivos con las versiones de los paquetes. Si el error está en el código generado, muestra el esquema de entrada y el comando que generó el código.

!!! distinction "Conceptos que suelen confundirse"
    - El **tamaño de la ventana de contexto** limita la información disponible en una llamada. Compáralo con la entrada actual más el espacio para responder.
    - El **consumo de tokens por tarea** suma todas las llamadas. Enviar el mismo registro cinco veces puede caber en cada ventana y aun así elevar mucho el coste.

## Cómo calcular el presupuesto de tokens de una llamada al modelo {#agent-context-window}

El agente cliente prepara una nueva entrada para cada llamada al modelo. Instrucciones, descripciones de herramientas, historial de conversaciones, archivos de origen y resultados de las herramientas pueden ocupar espacio en la ventana de contexto del modelo. Deja también espacio para la respuesta. En este ejemplo, el modelo tiene una ventana compartida de 16 384 tokens, y el cliente envía toda la información sin acortarla automáticamente.

| Qué cosas ocupan espacio… | Tokens |
| --- | ---: |
| Instrucciones y descripciones de las herramientas | 1 600 |
| Historial de la conversación actual | 2 400 |
| Archivos de fuente seleccionados y resultados | 4 000 |
| El espacio reservado para la respuesta… | 2 048 |
| **Espacio disponible para nuevas entradas** | **6 336** |

Un registro de 9 000 tokens no cabe en el espacio restante. Guarda el resultado completo en el archivo `md_protocols/artifacts/build-42.log`. En el registro en formato Markdown, indica el orden de ejecución, el código de salida, unas pocas líneas alrededor del primer error y un enlace relativo al archivo `.log`. El agente podrá localizar el primer error y leer únicamente esas líneas. En la práctica, el *modelo de chat* también ocupa espacio. Cuenta los datos de entrada incluyendo ese formato y verifica los límites de la API. Es posible que el modelo tenga un límite de salida separado, y que los tokens de razonamiento utilicen parte del presupuesto. [Contexto](#11-context-window) · [Presupuesto de razonamiento](#51-thinking-budget)

!!! result-check "Cómo comprobar el resultado"
    Multiplica la longitud de la solicitud por el modelo, y luego multiplica esa cantidad por la reserva. Compara esta suma con el tamaño de la ventana de contexto. Luego, abre la referencia del registro de trabajo del agente y encuentra el primer error que el agente reportó en el registro completo.

## Cómo contar los tokens de una tarea completa del agente {#agent-context-cost}

!!! principle "Principio de ingeniería"
    Una respuesta breve puede requerir docenas de intentos costosos. **Resume los tokens de entrada y salida para todas las llamadas al modelo, desde el momento en que se asigna una tarea hasta la aceptación del resultado, incluyendo las llamadas a otros agentes.** Así, se pueden comparar dos enfoques, incluso cuando hay diferentes números de intentos.

La ventana de contexto limita lo que cabe en una llamada. El consumo total se acumula en todas las llamadas, incluidos los reintentos y el trabajo de los agentes que se ejecutan en paralelo. Supón que haces tres intentos y en cada uno consumes 1900 tokens de entrada y 300 de salida. Son 6600 tokens en total. Un solo intento bien preparado con 3600 tokens de entrada y 800 de salida consume 4400. Estas cifras indican el volumen de trabajo. Para calcular el coste, aplica las tarifas de entrada, salida y entrada en caché por separado. Reutilizar un prefijo de la caché puede acelerar el procesamiento, pero el prefijo sigue ocupando espacio en la ventana de contexto. [Coste de los tokens](#56-token-economics) · [Caché de prompts](#37-prompt-caching)

**Cómo trabajar con un gran repositorio.** Primero, determina dónde comienza la operación deseada y qué módulo produce el resultado observado. Luego, abre la función que está siendo llamada, su implementación y la prueba más cercano. Continúa buscando cuando surjan preguntas específicas (por ejemplo, de dónde proviene el valor del parámetro al ejecutar en CI). A veces, una referencia al directorio y una explicación de su función son más útiles que una larga lista de detalles.

Si la investigación se divide entre diferentes agentes, entonces cada agente debería recibir los criterios generales y las secciones de código correspondientes. Un agente podría tener preguntas relacionadas con las modificaciones en el compilador, mientras que otro agente podría tener preguntas relacionadas con los generadores de modelos. En el cuadro de diálogo principal, se deben incluir los resultados que confirman las líneas de los registros y las rutas hacia el código fuente. Transferir la historia completa de ambos diálogos volverá a ocupar una parte significativa del espacio en la ventana.

**Cómo evitar trabajos repetitivos.** Si el agente tiene que encontrar el orden de ejecución en cada conversación, especifícala en las reglas del proyecto. Si tienes que escribir scripts para analizar los registros cada vez, agrega un comando en el harness que muestre el primer error y la ruta hacia el registro completo. Compara los costes antes y después de realizar estos cambios en las tareas que cumplen los mismos criterios de aceptación.

!!! result-check "Cómo comprobar el resultado"
    Según las estadísticas de llamadas al modelo, verifica el total de tokens consumidos para una tarea determinada. Si un agente envía un archivo tres veces, ten en cuenta ambas transmisiones. Si los tokens en caché ya están incluidos en la entrada total, restelos de la entrada calculada. Para cada categoría de entrada y salida, utiliza la tarifa de su propio servicio.

## Cuándo compactar la conversación y cuándo iniciar otra {#agent-compact data-edition-fallback="agent-context-window"}

!!! principle "Principio de ingeniería"
    **Calcula cuánto espacio necesitará el siguiente paso y qué partes de la conversación aún importan.** Un buen momento para compactar es al final de una etapa, cuando puede resumir los hallazgos en unas pocas líneas y el siguiente paso traerá una gran cantidad de nuevo código o salida de prueba.

Si el cliente del agente admite `/compact`, escribe el comando en el chat. El cliente resume el historial que enviará al modelo en las llamadas siguientes e intenta conservar los datos esenciales de la tarea en curso. Algunos clientes lo hacen automáticamente cuando la ventana de contexto está a punto de llenarse. Lo que se conserva depende del cliente. Anota de antemano las restricciones importantes en un archivo del proyecto.

!!! use-cases "Cuándo te será útil"
    - Hacer sitio para comparar dos versiones de una API conservando las conclusiones de un registro de compilación largo.
    - Decidir si basta un resumen del chat cuando aún necesitas líneas exactas de dos registros para probar una hipótesis.
    - Averiguar por qué tras cada compactación el agente vuelve a llenar la ventana con los mismos datos.

**Ejemplo con el registro de construcción.** El agente ha determinado en qué etapa se detuvo la construcción de la biblioteca del cliente. Ahora, es necesario comparar dos versiones de la descripción de la API. Después de varias llamadas, el historial ha crecido hasta 8 000 tokens. Supongamos que, después de comprimir los datos, solo quedan 1 000 tokens. En este ejemplo educativo, las instrucciones y los fragmentos de código necesarios se mantienen intactos.

```{.text .ascii-diagram role="img" aria-label="En un rango de 16,384 tokens, al reemplazar la conversación por un resumen, quedan 7,736 tokens para los nuevos datos, en lugar de los 736 originales. En ambos casos, se reservan 2,048 tokens para la respuesta."}
Ventana de 16 384 tokens       Antes de compactar  Después
Instrucciones y herramientas       1,600           1,600
Código fuente relevante            4,000           4,000
Historial del chat                 8,000  ------>  1,000  resumen
Reserva para la respuesta          2,048           2,048
                                --------        --------
Espacio para datos nuevos            736           7,736
```

Si todo lo que necesitas es pasar los 200 tokens del último control y obtener su respuesta final, entonces tienes suficiente espacio. Pero si comparar dos versiones del esquema requiere otros 3 000 tokens, los 736 restantes no serán suficientes. Después de la compresión, sí lo serán. **El mismo porcentaje de contexto en uso puede requerir diferentes decisiones.**

| ¿Qué está sucediendo en esta tarea? | ¿Qué hacer? |
| --- | --- |
| El agente compara las líneas exactas de los dos registros. La próxima solicitud se mostrará en la ventana. | Completa la comparación en la ventana de diálogo actual. Guarda los números de fila y el resultado antes de acortar el historial. |
| La investigación está completada. Ahora, el siguiente paso es implementar la misma función. | Si hay muy poco espacio para el código y las pruebas, [grabe las decisiones](#agent-compact-check) y ejecuta `/compact`. |
| Después de cada abreviatura, el agente lee todo el registro nuevamente. | Solo solicite la gama de líneas relevantes del comando. De lo contrario, el mismo registro llenará nuevamente la ventana de contexto. |
| El agente confunde las versiones, o regresa al motivo que antes fue descartado, incluso después de aclarar la situación. | Inicia un nuevo diálogo con hechos verificados. El resumen puede contener las mismas hipótesis erróneas. |
| Se trata de una tarea que no puede realizarse de forma independiente; es necesario realizar una revisión independiente. | Abre un nuevo cuadro de diálogo. Envíale los requisitos, la versión que se va a verificar y los métodos para realizar las verificaciones al revisor. |

!!! result-check "Cómo comprobar el resultado"
    En este ejemplo, la compresión liberó 7 000 tokens. ¿Puedes ahora incluir una construcción con 9 000 tokens, manteniendo el reservo para la respuesta? Tienes disponibles 7 736 tokens. Pide las líneas que rodean al primer error.

## Qué guardar antes de compactar el contexto y qué comprobar después {#agent-compact-check data-edition-fallback="agent-handoff"}

!!! principle "Principio de ingeniería"
    **Antes de la edición de la historia, mantén los hechos que son cruciales para la edición posterior en la sección de no diálogo. Después de completar la edición, compara el plan del agente con estos hechos.** En un breve resumen, es fácil pasar por alto ciertos detalles o confundir la verificación planificada con otra cosa.

**Ejemplo del contenido escrito en `md_protocols/build-42.md`.** El equipo está investigando un error que ocurre durante la generación de la biblioteca de clientes. Es importante tener en cuenta los límites de las tareas asignadas, y especificar qué versiones se han comparado hasta ahora.

```text
Objetivo - restablecer la generación del cliente sin cambiar la API pública.
Compilación 42, revisión 829af17. Aún no hay cambios locales.
El primer error de md_protocols/artifacts/build-42.log afecta a created_at.
La generación funciona con el mismo compilador y el esquema de la compilación 41.
Se desconoce la causa. No se ha comprobado el efecto de la caché.
Siguiente paso - comparar created_at en api.yaml en las compilaciones 41 y 42.
```

**Instrucciones antes de la compactación**

> Actualizaciones al protocolo de trabajo. Registra los objetivos, las limitaciones, las decisiones tomadas y sus razones. Indica la versión del código, los archivos que han sido modificados, los comandos ejecutados y los resultados. Separa las hipótesis rechazadas de las que no han sido verificadas. Mantén los enlaces a los datos originales e indique el siguiente paso a dar.

Lee el texto y verifica si los archivos y versiones mencionados están disponibles para el agente. Si los datos importantes solo se encuentran en la correspondencia, guarda las partes relevantes tal como están escritas. Después de eso, ejecuta el comando `/compact`. Este comando es necesario si el cliente lo admite; además, ayuda a liberar espacio para futuras operaciones.

**Primera tarea después de la compactación**

> Lee el archivo `md_protocols/build-42.md`. No realice ningún cambio por ahora. Compara la versión del código con las ediciones locales realizadas en el protocolo. Indica que no hay nada que cambiar, que las comprobaciones ya se han realizado, y que lo que queda sigue siendo una hipótesis. También indique qué más va a verificar. Si existen cualquier discrepancia entre los datos, indíquelas.

**Medición de los ahorros.** Liberar 7 000 tokens te indica cuánto espacio has ganado en la ventana de contexto. Para estimar el coste del trabajo, incluye las llamadas utilizadas para producir el resumen, cualquier archivo que el agente vuelva a leer y los cambios en la proporción de entrada almacenada en caché. Si pierdes el acceso a la conversación, el mismo registro puede ayudarte a [encargar el trabajo a otro agente](#agent-handoff).

!!! result-check "Cómo comprobar el resultado"
    Supongamos que, después de comprimir el historial de conversaciones, el agente solicita de inmediato un cambio en el campo `created_at` en la API pública. Se debe detener el proceso de edición. El protocolo prohíbe cambiar la API, y el hecho de que se haya generado el archivo con el esquema antiguo no explica ningún error. Primero, compara la descripción del campo en ambas versiones del esquema.
