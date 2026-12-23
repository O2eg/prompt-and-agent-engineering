# Cómo usar un agente para crecer profesionalmente {#agent-learning data-edition-fallback="agent-method-combine"}

Supongamos que tienes que solucionar un problema al importar archivos de gran tamaño. Para que el servicio funcione de nuevo hoy, podrías proporcionar al agente un caso reproducible y probar la solución propuesta. Para mantener el sistema de importación el próximo mes, también será necesario entender cómo el sistema lee los datos en bloques. Estos dos objetivos requieren pruebas diferentes. ¿El proceso de importación funciona ahora? ¿Podrías encontrar un error similar en otro manejador por tu cuenta?

**¿Por qué conviene separar la entrega de un resultado del aprendizaje?** Si el agente elige el enfoque, escribe el código y explica la solución, al lector solo le queda decidir si entiende la explicación. En la tarea siguiente aún no habrá una respuesta que leer. El desarrollador tendrá que identificar una condición relevante, formular una hipótesis y decidir qué observaciones permitirían ponerla a prueba. Cuando estés aprendiendo una tecnología, reserva esas decisiones para ti.

!!! use-cases "Cuándo te será útil"
    - Explorar un módulo desconocido con pistas del agente y elegir tú la hipótesis y cómo comprobarla.
    - Tras analizar un fallo con el agente, comprobar si puedes detectar otro parecido en otro módulo sin ayuda.

## Cuándo pedir una implementación al agente y cuándo pedir una pista {#agent-learning-roles}

!!! principle "Principio de ingeniería"
    La respuesta completada se puede identificar fácilmente al leerla nuevamente. **Primero, decide qué acción desea aprender a realizar de forma independiente. Deja esa acción de lado y informa al agente en qué paso necesita ayuda.** Luego, podrá ver dónde cometió errores en su propio razonamiento.

Imagina que, después de realizar la revisión preliminar, el importador omite la primera línea del archivo. Selecciona el papel del agente en esta etapa del proceso.

| Papel del agente | Ejemplo de tarea | Tu responsabilidad |
| --- | --- | --- |
| Ejecutor | «Reproduzca la omisión en el archivo, que consta de dos líneas. Muestra el resultado de la prueba antes y después de la corrección.» | Estás comparando ambas líneas subidas con las originales. Esto incluye también el orden en el que están dispuestas. |
| Crítico técnico | Sugiero que lea el archivo desde el principio nuevamente. Busca la fuente de datos en nuestro proyecto para la cual esta solución no funcionará. | Estás comprobando si el proyecto realmente acepta tal fuente de datos, por ejemplo, una secuencia de datos que no admite el rebobinado. |
| Mentor | «Proporciona un ejemplo de tres líneas de texto. Espera mi predicción. Indica solo el primer paso en el que mi predicción difiere del resultado real.» | Sigues paso a paso la lectura de los datos y propones tú mismo las correcciones. |

Imagina que el agente te advierte de que no se puede rebobinar un flujo de datos. Si insistes en que vuelva a leerlo desde el principio, puede dejar de cuestionar tu propuesta y empezar a implementarla. [Comprueba si la objeción sigue siendo válida](#agent-design-evidence). Si el importador admite tanto archivos como flujos, una prueba satisfactoria con un archivo no demuestra que la solución funcione con un flujo que solo se puede leer una vez.

**Cómo aprender una tecnología desconocida.** Elige un mecanismo que necesites para la tarea. Pídele al agente un ejemplo mínimo y las condiciones de las que depende. Escribe lo que esperas antes de ejecutarlo. Investiga la primera discrepancia incluso si el resultado final es correcto. Prueba el siguiente ejemplo sin pistas. Si estás asesorando a un colega, [acordar qué pasos tomarán por sí mismos](#agent-mentoring-steps). Finalmente, cambia las condiciones de partida tú mismo y explica dónde se descompone el enfoque.

Los roles pueden cambiarse durante el proceso de trabajo en el problema. Después de realizar las correcciones necesarias, guarda el ejemplo mínimo posible del error. En un cuadro de diálogo separado, pídele al agente que realice una tarea similar pero con datos diferentes. Intenta explicar el error antes de abrir el archivo editado finalmente.

!!! result-check "Cómo comprobar el resultado"
    Completa la frase «Después del ejercicio seré capaz de…» con una acción concreta. Por ejemplo, «Localizaré el punto en que el programa ya ha leído la primera línea y mostraré qué datos recibe el siguiente componente». Para comprobar que sabes hacerlo, elige otro componente que lea datos y anota de antemano qué resultado esperas.

## Cómo pedirle al agente que revise tu solución {#agent-reverse-review}

!!! principle "Principio de ingeniería"
    Al leer la versión finalmente corregida, es fácil pasar por alto los errores que uno habría cometido de otra manera. **Formula su decisión y las condiciones bajo las cuales esa decisión es válida. Pídele al agente que encuentre un caso de prueba para verificarla.** Así, los comentarios del revisor pueden ser aceptados o rechazados, según el comportamiento del programa.

En una **revisión inversa** como esta, el desarrollador actúa como el autor, y el agente verifica la lógica detrás de las ideas del desarrollador. Esto es conveniente si se quiere aprender sobre el diseño o determinar si el código puede ser simplificado. Para fines de análisis, es suficiente tener un breve esquema de la solución.

1. Antes de contactar al agente, especifica el objetivo, el enfoque elegido y las suposiciones en las que se basa dicho enfoque.
2. Pregunta las condiciones en las que se aplica la negativa, así como el ejemplo mínimo requerido. Deja la corrección finalizada para más adelante, de modo que pueda determinar tú mismo la causa del error.
3. Determina si tales condiciones son posibles en tu proyecto. Además, indícalo por separado si el código ha sido verificado, y qué información es necesaria con respecto al entorno en el que opera ese código.
4. Corrige tu propia solución, o justifícala en los comentarios. Sugiere al agente que repita el ejemplo original y también otro caso similar.

Considera la solución que el desarrollador propuso para previsualizar los datos. El programa abre el archivo `incoming/data.csv` dos veces. En la primera apertura, el programa muestra algunas filas de datos al usuario. Después de la confirmación, el programa vuelve a abrir el archivo e importa todas las filas de datos. Esta solución devuelve la primera fila de datos de nuevo al proceso de importación, pero asume que el mismo archivo todavía se encuentra en ese camino.

> Verifica mi propuesta de acuerdo con los requisitos: «Importar solo aquellos datos para los cuales el usuario ya ha visto una vista previa». Primero, averigua quién en el proyecto puede modificar el archivo entre dos aperturas diferentes. Propón la secuencia de acciones más breve que viole este requisito. Por ahora, deja que sea yo quien se encargue de la implementación.

El agente señala que una tarea en segundo plano puede actualizar el archivo exportado. Repasa la secuencia en papel. A las 10:00 el usuario ve una vista previa del archivo `A`. A las 10:01 la tarea lo sustituye por el archivo `B`, que tiene el mismo nombre y el mismo número de filas. A las 10:02 el usuario confirma la importación. La comprobación del número de filas da el resultado esperado, aunque se importan los datos del archivo `B`.

Si la aplicación ya almacena una copia separada y no modificable para cada descarga, y siempre abre esa misma copia cada vez, entonces el escenario propuesto para reemplazarla no es aplicable. Indica en el código cómo se relaciona esa copia con la confirmación del usuario. Si no existe tal conexión, entonces se puede guardar la instantánea y su identificador se puede pasar a ambos controladores. Discute cuándo se puede eliminar la instantánea.

!!! result-check "Cómo comprobar el resultado"
    Para verificar esto, prepárate dos versiones del archivo, cada una conteniendo una línea con valores diferentes. Por ejemplo, `red` y `blue`. Después de revisar la primera versión, sustituye el archivo original por `red`. Si se elige esta solución, la línea `red` debe ser importada al archivo. Anota por qué comprobar el mismo número de líneas podría causar un error.

## Cómo conservar la capacidad de leer documentación técnica por tu cuenta {#agent-reading-docs}

!!! principle "Principio de ingeniería"
    **Antes de leer el resumen de las acciones del agente, elige una pregunta para ti.** Busca la respuesta en la documentación de la versión instalada de la biblioteca. Luego, prediga el resultado basándose en su propio experimento. Así, podrá determinar si el agente ha mezclado métodos similares, ha pasado por alto algún detalle importante, o si está utilizando otra versión de la biblioteca.

Supongamos que el importador lee el archivo a través de la red. Después de reemplazar la biblioteca, a veces los archivos pequeños se cargan solo parcialmente. El agente explica que si se solicitan 8 bytes, pero solo se reciben 3 bytes, entonces el archivo se considera incompleto. ¿Cómo se puede verificar esto? Si no ha trabajado con esta biblioteca antes…

**Ejercicio: Lectura del contrato.** Se proporciona suficiente texto a continuación. La biblioteca y ambos fragmentos son ficticios. El proyecto está instalado con la versión 2.4. El importador llama a `stream.read(n)`, donde `n` es un número entero positivo.

| Fuente | Contrato de método |
| --- | --- |
| Guía de lectura de archivos locales, versión 1.8 | `file.read(n)` devuelve hasta `n` bytes de datos. Si se reciben menos bytes, significa que ya han llegado al final del archivo. |
| Referencia de flujo de red, versión 2.4 | `stream.read(n)` devuelve entre uno y `n` bytes disponibles. Al final del stream, devuelve `b""`, una cadena vacía de bytes. Si el tiempo de espera excede el límite establecido, se genera un error `TimeoutError`. |

Describe el resultado antes de leer el análisis. La secuencia de datos devuelta por la red es `b"abc"`, `b"de"`, `b""`, en orden. Cada vez que el programa llama al método, solicita 8 bytes de datos. ¿Cuántas veces debe llamarse al método para obtener todos los datos y indicar el final de la secuencia de datos?

**Análisis:** La primera solicitud envió tres bytes. La documentación no proporciona ninguna razón para dejar de procesar esta solicitud. La segunda solicitud envió dos bytes más. Solo la tercera solicitud confirmó que el proceso estaba completo. Así, un total de cinco bytes fueron enviados: `abcde`. Si seguimos el consejo del agente y dejamos de procesar después del primer bloque corto, entonces `de` se perderá. Si se produce un `TimeoutError` durante la tercera solicitud, entonces la finalización del proceso permanecerá sin confirmar. No es posible declarar el archivo como completamente cargado.

**Cómo utilizar esta documentación**

1. Determina qué objeto y qué método son llamados por el programa. Compara la versión de la biblioteca utilizada en el entorno donde se reprodujo el error. En el archivo de dependencias del proyecto, se puede especificar toda la gama de versiones disponibles.
2. Encuentra el valor de retorno, los posibles errores y las restricciones en los argumentos en la documentación. En este ejemplo, la condición `n > 0` es importante. La garantía no cubre solicitudes para cero bytes.
3. Separa la garantía del autor y el monitoreo de una única ejecución. Incluso si los bloques completos se reciben diez veces seguidas, el contrato sigue permitiendo el procesamiento de bloques cortos.
4. Crear un ejemplo mínimo en el que dos interpretaciones produzcan resultados diferentes. Si existen discrepancias con la documentación, registrar la versión, los parámetros y los resultados. Verifica si hay algún encabezado adicional en su código o biblioteca que pueda cambiar su comportamiento.

**Qué preguntarle al agente tras leer la documentación por tu cuenta**

> Creo que, cuando el tamaño de la solicitud es positivo, el hecho de que un bloque de datos sea corto no significa necesariamente que haya llegado al final del flujo de red. Busca en la documentación de la versión que utilizo una condición que contradiga mi conclusión. También especifica el tipo de objeto, el método, la sección y la referencia. Además, proponga una verificación que se realice en el flujo de prueba. Si no tiene ninguna descripción de este tipo, entonces liste lo que sigue siendo desconocido.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que el agente encuentra un ejemplo en la documentación de la versión 2.4, donde todos los bloques, excepto el último, tienen una longitud de 8 bytes. ¿Cambia esto el resultado en relación con el bloque corto? El ejemplo muestra un intercambio válido. Para cambiar la condición para detener el proceso, necesitamos encontrar una garantía para el método que se está llamando. Es necesario verificar si el resultado seguirá siendo válido cuando se dividen esos mismos cinco bytes en cinco bloques de un byte cada uno.

## Cómo convertir un error del agente en un ejercicio {#agent-learning-lab}

!!! principle "Principio de ingeniería"
    Si el agente corrigió el error que causó la pérdida de la primera línea de datos al importar el archivo, entonces ya has visto una solución viable. **Identifica el mecanismo que causó el error, elimina los detalles relacionados con ese proyecto, y prueba el mismo mecanismo en otra tarea.** La capacidad de detectar errores similares en un nuevo entorno demuestra qué reglas has aprendido a aplicar.

**En primer lugar, identifica la suposición incorrecta.** Considera el error que cometió el agente al agregar la función de vista previa al proceso de importación de datos. Para la vista previa, creó un segundo nombre para la fuente de los datos, asumiendo que esto permitiría que los datos pudieran ser leídos de forma independiente. Como resultado, la primera línea de datos desapareció del proceso de importación. Para entender el motivo de esto, necesitamos determinar dónde se almacena la posición actual de lectura.

En Python, un iterador es un objeto que mantiene un registro de qué elemento ha alcanzado en la secuencia que se está leyendo. La métrica `next` recupera el siguiente elemento. Al llamar a la función `list` sobre el iterador, se recogen todos los elementos restantes. Puedes trabajar con este ejemplo en papel o ejecutándolo en el entorno interactivo de Python 3, utilizando `python3`. Antes de leer la explicación, adivina qué elementos quedarán por importar.

```python
rows = iter(["red", "green", "blue"])
preview = iter(rows)
print(next(preview))
print(list(rows))
```

La primera línea de la salida es `red`, y la segunda es `['green', 'blue']`. Al llamar a `iter` sobre un iterador, se devuelve ese mismo iterador. Ambos nombres se refieren a un único objeto que comparte una posición de lectura común. Verifica esto con `preview is rows`.

**Luego, encuentra el límite de la regla.** Sustituye la primera línea con `rows = ["red", "green", "blue"]`, y repite el mismo proceso para las tres líneas restantes. Ahora, `rows` es una lista. Se crea un iterador separado para recorrer la lista. La lista todavía contiene tres elementos. Esta experiencia ayuda a formular preguntas para la revisión de un importador real. ¿Recibe una colección que pueda ser recorrida nuevamente, o ya es un flujo de datos que ha sido procesado?

**Por último, cambiemos la tarea.** Imagina que el servicio recibe los eventos uno por uno. Antes de procesar cada evento, lee el primer evento para determinar el formato del mensaje. No es posible saltar la fuente de los eventos. ¿Cómo podemos procesar todos los eventos, incluido el primero, sin tener que cargar toda la secuencia de eventos? Describan la secuencia de acciones para una secuencia vacía, con un evento y tres eventos.

> Actúa como mentor. Espera mi decisión. Si mi decisión es incorrecta, proporcione los datos de entrada sobre los cuales se basa esa decisión, y pídele que prediga el resultado. Si mi decisión es correcta, cambia una de las condiciones, y luego pídele qué necesita ser reevaluado. No me envíe el código corregido hasta que lo haya revisado.

!!! result-check "Cómo comprobar el resultado"
    Si se recibe un evento, guárdelo para un momento posterior, cuando se determine el formato adecuado. Luego, pásalo al controlador. Después de eso, continúe leyendo desde el mismo flujo de datos. En el caso de un flujo de datos vacío, no se llama al controlador. Para los eventos `A`, `B` y `C`, se esperan llamadas en el orden de `A`, `B`, `C`, cada uno exactamente una vez. Explica por qué crear un segundo nombre para el iterador no permitirá que se devuelva el valor `A`.
