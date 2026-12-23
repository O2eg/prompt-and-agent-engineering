# Cuándo asignar al agente una tarea autónoma de larga duración {#agent-autonomy data-edition-fallback="agent-feature-milestones"}

Imagina que vas a dejar a un agente trabajando toda la noche. Podrías pedirle que compruebe si el editor sigue abriendo 60 documentos en formatos antiguos o que simplifique el modo en que guarda los documentos. En el primer caso, por la mañana quizá encuentres una lista de archivos que el editor ya no puede abrir. En el segundo, tal vez descubras que el editor ha perdido la compatibilidad con un formato antiguo porque el agente no encontró ningún ejemplo en los datos de prueba actuales.

**¿Qué tipo de solución necesita el agente a las tres de la mañana, cuando no está allí para ayudar?** Si es suficiente comparar los resultados con el estándar acordado para el siguiente paso, entonces el trabajo puede continuar. Sin embargo, si necesita decidir qué documentos personalizados se pueden descontinuar, entonces el límite de la tarea debe determinarse antes.

Aquí el trabajo autónomo consiste en ejecutar varios pasos sin esperar una respuesta del desarrollador después de cada uno.

!!! misconception "Error frecuente"
    «Para trabajar toda la noche, el agente necesita permisos completos sobre el proyecto».

    El agente puede analizar registros durante horas con acceso de solo lectura. Un solo comando breve puede alterar datos compartidos de forma irreversible. Ajusta los permisos a las acciones que exige el encargo.

## ¿Qué tareas puede realizar un agente sin supervisión constante? {#agent-autonomy-fit}

!!! principle "Principio de ingeniería"
    **Prueba una pequeña parte de la tarea para ver si el agente puede elegir independientemente el siguiente paso, detectar errores y detenerse en un resultado útil.** Si el procedimiento es completamente conocido y el mismo para todos los objetos, entonces asigne al agente la tarea de preparar el script de prueba. Después de eso, la repetición se puede llevar a cabo utilizando técnicas de automatización estándar.

| Tarea | Buenos candidatos para tareas que requieren un tiempo prolongado de ejecución | ¿Cuándo pedirle al desarrollador que tome una decisión? |
| --- | --- | --- |
| Comprobando los formatos de documentos más antiguos | El script abre copias de los archivos. El agente agrupa los errores, abrevia los ejemplos y encuentra el primer paso incompatible. | No existe una descripción estándar para este formato. Esto conduce a dos posibles resultados: |
| Aumentar la cobertura de pruebas | Separa los ramos no cubiertos de un módulo. Añade comprobaciones independientes. Replica los defectos conocidos. | La prueba reveló discrepancias entre la implementación real y el comportamiento acordado. |
| Encontrar pruebas defectuosas | En un entorno aislado, es necesario comparar el orden de ejecución, el tiempo que se tarda en realizar las operaciones, el estado de la base de datos, y repetir el proceso para identificar cualquier condición de falla que pueda surgir. | Para continuar, es necesario deshabilitar la prueba obligatoria o cambiar el entorno de prueba en general. |
| Migrar una biblioteca de clientes | Actualiza las llamadas similares en grupos pequeños, de acuerdo con el plantel establecido. Verifica la compatibilidad. | En el antiguo desafío, no existía algo que pudiera considerarse como un equivalente claro de esto. Las garantías ofrecidas por el público han cambiado. |
| Reducir el tiempo de construcción | Compara las etapas de desarrollo del producto, mida las descargas repetidas y prueba los cambios en un entorno separado. | Era necesario cambiar la infraestructura de todo el equipo, o bien reducir el número de inspecciones que se requerían. |
| Revisar un gran código | Encuentra posibles duplicaciones, identifica a quienes las realizaron y muestra en qué se diferencia su comportamiento. | Las reglas de negocio son similares, pero no hay evidencia que sugiera que deban combinarse. |
| [Revisión de la interfaz gráfica de usuario (UI)](#agent-ui-audit) | Compara las pantallas con las plantillas aprobadas. Recopila las imágenes y agrupe las discrepancias según una causa común. | No está claro qué diferencias específicas se pretende lograr. Es necesario cambiar el componente en su conjunto o actualizar las imágenes de referencia. |

**Cuando es suficiente para la tarea habitual de CI.** Si necesitas repetir la prueba cien veces con diferentes archivos de entrada, guarda la lista de archivos, el comando, los resultados y los códigos de salida. Involucrar a un agente en el análisis de las diferencias. No hay necesidad de mantener un largo diálogo con el modelo solo para asegurar que cada ejecución sea exitosa.

**Cómo realizar una prueba de ejecución.** Para una colección de documentos, selecciona un archivo que sea definitivamente válido, y otro archivo en el que la última página haya sido perdida. Pídele al agente que le muestre los comandos necesarios, el contenido esperado, las diferencias reales y la ubicación donde se almacenan los resultados. Si el agente cree que basta con abrir el archivo, ajuste los criterios hasta que se complete todos los 58 controles.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que durante la comprobación nocturna, el editor abrió los 60 documentos. En dos de estos documentos, la máquina de prueba no tenía el tipo de letra deseado disponible. Por lo tanto, el editor utilizó otro tipo de letra en su lugar. La comparación del texto fue exitosa en todos los 60 documentos. Sin embargo, la inspección visual utilizando los tipos de letra originales solo fue exitosa en 58 documentos. Indica los resultados por separado. Cuando los tipos de letra deseados estén disponibles nuevamente, repite la inspección visual de esos dos documentos.

## Cómo pedir al agente que aumente la cobertura de pruebas hasta un porcentaje concreto {#agent-autonomy-coverage}

!!! principle "Principio de ingeniería"
    **Dale al agente un objetivo numérico, una lista de escenarios requeridos, límites claros sobre lo que puede cambiar y una condición de detención.** Si el porcentaje es el único objetivo, la forma más rápida de alcanzarlo puede ser ejercitar docenas de líneas simples sin probar el manejo de errores.

Tomemos como ejemplo el módulo [importado con una cobertura del 82 % de las líneas](#agent-coverage-target). Para el análisis, asumimos que, al inicio, el equipo ya ha verificado la ejecución de todo el conjunto de comandos. Las configuraciones de la aplicación y las mediciones no pueden cambiarse. El agente tiene su propia copia de trabajo separada, además de una base de datos de prueba. Se han seleccionado los tiempos y los tamaños de los grupos para este ejemplo.

**Ejemplo de instrucciones para una carrera autónoma:**

> El objetivo es aumentar el número de líneas cubiertas por el paquete `src/importer`, de 164 de 200 a al menos 180 de 200. Antes de realizar cualquier cambio en un entorno limpio, mide los resultados utilizando el proceso de integración continua para la revisión acordada. Si los resultados originales difieren, encuentra la razón de esa diferencia antes de agregar cualquier prueba.
>
> Asegúrate de verificar la preservación del documento original, en caso de errores en la última página. Además, asegúrate de que el orden de las páginas sea correcto, y de que el proceso de importación no genere duplicados. Los resultados esperados deben obtenerse de las especificaciones y los archivos de origen. Asegúrate de que los nuevas pruebas detecten cualquier sustitución de la segunda página por la primera en la copia duplicada, para así identificar posibles defectos.
>
> En la rama de desarrollo, puede agregar pruebas y ejemplos pequeños en el directorio `tests/importer/`. Mantén las pruebas existentes, los ajustes de cobertura, las listas de excepciones y el código de la aplicación tal como están. No cambies los parámetros de medición solo para que coincidan con el resultado actual. Si se encuentran defectos en la aplicación, preserve el proceso de reproducción y deténgase para analizarlos más a fondo.
>
> Después de cada escenario, ejecuta las pruebas asociadas. No combine más de dos escenarios en un mismo grupo. Después de que cada grupo haya sido probado, mide nuevamente utilizando el conjunto completo de escenarios originales, incluyendo las pruebas adicionales. Registra los comandos utilizados, cualquier cambio realizado en los parámetros, el tiempo empleado y cualquier caso no verificado. Trabaja durante un máximo de 90 minutos. Ahorra tiempo para la ejecución final y la elaboración del informe. Si no se encuentran nuevos casos verificados después de dos intentos, deténgase y explica el problema.
>
> Completa la tarea lo antes posible, siempre y cuando se cumplan todos los escenarios requeridos, se alcance el umbral establecido y se cumpla con todo el conjunto de requisitos. Si necesitas derechos adicionales o modificaciones que van más allá de lo que es necesario para la tarea, envíame los detalles. Deja cualquier cambio para revisión, sin fusionarlos ni expandirlos.

**Cómo leer un informe de progreso del agente.** La tabla muestra un ejemplo de varias mediciones consecutivas sobre una misma versión de la aplicación.

| Etapa | Líneas | Lo que las pruebas confirmaron es… | Decisión |
| --- | ---: | --- | --- |
| Referencia inicial | 164/200 = 82 % | Las pruebas confirman que el archivo se abre correctamente. | Reproduce el error en la última página. |
| Después del primer grupo… | 182/200 = 91 % | Se ha verificado que el documento se conserva después de que ocurra un fallo, y que puede volver a cargarse nuevamente. | Se ha alcanzado el umbral. Lo único que queda es verificar el orden y el contenido de las páginas. |
| Después del segundo grupo | 182/200 = 91 % | El nueva prueba detectó una sustitución de la página en la copia. En el código original, todas las comprobaciones se llevaron a cabo correctamente. | Presenta el resultado para que sea revisado. |

El último paso no aumentó la cobertura de código. Las nuevas pruebas aún aportan valor, ya que verifican los resultados del código que ya son ejecutados por otras pruebas. Ahora, consideremos un resultado diferente: supongamos que la cobertura se detiene en el 178 % de las 200 líneas, y que las dos líneas siguientes solo se ejecutan cuando falla una biblioteca externa. Pedimos al agente que describa cómo reproducir ese error. Si no hay un entorno de prueba adecuado disponible, registra el 89 % de cobertura y la razón por la cual se detuvo la prueba.

!!! result-check "Cómo comprobar el resultado"
    Repite la medición utilizando una copia limpia, utilizando las pruebas propuestas. Compara la lista de archivos, el denominador, las pruebas que se omitieron, y cualquier cambio en las configuraciones. En la copia única, reproduzca el proceso de reemplazo de páginas y verifica si la comparación del contenido ha sido afectada. Luego, ejecuta todo el conjunto de pruebas en la implementación original. El informe debe mostrar tanto los resultados de la verificación de defectos como el nivel de cobertura final.

## Cómo fijar límites de tiempo y reanudar una tarea interrumpida {#agent-autonomy-run}

!!! principle "Principio de ingeniería"
    **Antes del inicio, determina dónde se guardará la parte verificada del trabajo, cuáles son las limitaciones y qué evento hará que el agente deje de funcionar.** Para tareas a largo plazo, es útil tener un resultado intermedio que otro desarrollador pueda verificar sin ningún historial de diálogos.

**Prepara el entorno necesario.** Verifica si el cliente del agente seleccionado admite la ejecución en segundo plano, cuánto tiempo durará el proceso y qué sucederá cuando se cierre la terminal. Utiliza una copia de trabajo dedicada, datos de prueba y los permisos mínimos necesarios para que el proceso se ejecute sin supervisión. Si es posible, establece límites de tiempo, restricciones de costes y limitaciones en el número de tareas paralelas en el entorno de ejecución. El comando en sí no detendrá un proceso que esté bloqueado.

**Calcula el tiempo necesario para completar la tarea.** Si el plazo para terminar la tarea es de 90 minutos, entonces la ejecución completa de la tarea durará hasta 15 minutos. Para el informe, se requieren cinco revisiones. El último grupo de revisiones debe estar completado para el 70º minuto. Si no queda tiempo suficiente, guarda las partes aprobadas y asigna las tareas restantes a otro grupo. No cree un nuevo grupo solo para utilizar todo el presupuesto restante.

```{.text .ascii-diagram role="img" aria-label="Después de cada pequeña serie de cambios, el agente realiza comprobaciones y registra los resultados. Informa cuando alcanza el objetivo o un límite determinado, y solicita orientación si algún requisito no está claro."}
Tarea piloto --> Método de aceptación validado
                          |
                          v
                   Lote pequeño <--------------------------------+
                          |                                     |
                          v                                     |
                  Ejecutar pruebas y registrar el resultado     |
                          |                                     |
                          +--> Se necesita una decisión --> Pausa  |
                          +--> Objetivo o límite alcanzado --> Informe |
                          +--> Queda tiempo y se conoce el siguiente paso --+
```

**Lo que debe guardarse después de que el grupo haya completado su trabajo.** En el [registro de trabajo](#agent-work-journal), especifica la versión original del proyecto, los escenarios que se han ejecutado, los identificadores de las tareas realizadas, el enlace al informe y la siguiente pregunta. También, anota dónde se encuentran los archivos modificados y nuevos. Si la máquina virtual se elimina después de que se completa la tarea, guarda los cambios y el registro en un repositorio de proyectos compartido, antes de apagar la máquina.

**Recuperarse de una interrupción.** Primero, verifica la revisión y los cambios en el árbol de trabajo. Busca el último trabajo por su ID. Si todavía está en ejecución, espera el resultado o acuerde cómo detenerlo. Si el informe sobrevive, pero la revisión probada ya no está disponible, restaure esa revisión y vuelve a realizar la verificación. Después de [compactar el contexto](#agent-compact-check), verifica también las restricciones en comparación con las instrucciones originales.

**Característica de la continuación inútil.** Supongamos que el agente modifica las pruebas, pero los informes todavía contienen los mismos escenarios no verificados. Comprueba qué nuevas suposiciones se probaron durante la última ejecución. Si el agente simplemente repite la misma orden sin un entorno de preproducción adecuado, entonces guarde la razón del bloqueo. A continuación, necesitamos acceder al entorno de preproducción o una solución proporcionada por el desarrollador.

!!! result-check "Cómo comprobar el resultado"
    En un entorno aislado, interrumpe una ejecución de prueba tras el primer lote. Entrega a otro ingeniero o agente solo el encargo original y los resultados guardados. ¿Puede localizar los cambios, identificar el último escenario verificado y pasar al siguiente sin iniciar una tarea duplicada? Antes de integrar los cambios, pide a un compañero o a otro agente una [revisión independiente](#agent-cross-review) y decide a partir de resultados verificables.
