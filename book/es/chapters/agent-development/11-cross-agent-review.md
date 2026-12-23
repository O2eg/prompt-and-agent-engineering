# Cómo organizar una revisión de código independiente en función del riesgo {#agent-cross-review}

!!! principle "Principio de ingeniería"
    El autor de los cambios y las pruebas que escribió pueden tener la misma suposición errónea. **Dale al agente de revisión una descripción detallada de los requisitos, la versión exacta del código y las instrucciones para ejecutar el programa. Pide que se proporcione una entrada que permita que el programa cumpla con esos requisitos.** Un revisor independiente agrega valor cuando puede determinar el resultado esperado de forma independiente.

Imagina que, a petición suya, el agente agregó una visualización de las construcciones página por página en la API. La prueba genera diez construcciones, solicitando cinco entradas por página. Se muestran dos páginas completas. Para extraer datos de la siguiente página, el agente utiliza el tiempo de la última construcción de la página anterior. El servicio almacena este tiempo con precisión hasta el segundo. Si dos construcciones se completan en un segundo, y los límites de las páginas se cruzan entre sí, ¿se incluirán ambas páginas en el historial? Con datos que tienen etiquetas de tiempo únicas, este error puede ser fácilmente pasado por alto.

Dale al segundo agente los requisitos originales: «Cuando se itera a través de la historia sin cambios, cada construcción completada debe ser encontrada exactamente una vez». Deja que el agente de revisión elija los datos que se utilizarán en el proceso de verificación. Esto se puede hacer abriendo una nueva sesión en el cliente habitual, o utilizando otra herramienta como [Kimi Code CLI](https://github.com/MoonshotAI/kimi-code). La independencia de los resultados depende de si el segundo agente puede verificar los resultados sin ninguna indicación del autor sobre qué casos deben considerarse suficientes.

!!! distinction "Conceptos que suelen confundirse"
    - **Repetir la prueba del autor** verifica si se reproduce el resultado. Si solo cuenta filas en dos páginas de cinco compilaciones cada una, contará diez aunque falte una y otra se repita.
    - **Comprobar el requisito de forma independiente** puede revelar omisiones. El revisor puede cotejar los ID de ambas páginas con la lista original y contar cuántas veces aparece cada compilación.

Si insistes en ordenar las versiones de software según el tiempo, entonces la solicitud «Confirmar que el ordenamiento según el tiempo es suficiente» indica el resultado deseado para el revisor. [Deja abierta la decisión controvertida para verificación](#agent-design-evidence). Pide una explicación sobre cuándo una versión podría desaparecer entre las páginas, y compara este escenario con las limitaciones de la base de datos.

## Qué información dar al agente revisor {#agent-review-input}

Indica qué versión sirve de referencia y qué commits hay que revisar. Si hay cambios sin confirmar en la copia de trabajo, adjunta el parche y los archivos nuevos. Proporciona al agente los criterios de aceptación, los comandos que debe ejecutar y las instrucciones para preparar los datos de prueba. Aclara qué operaciones están permitidas, dónde registrar los resultados y qué archivos no puede modificar. Por defecto, `git diff` no muestra los archivos sin seguimiento ni los cambios ya añadidos al índice. Asegúrate de que el revisor vea la misma versión que vas a aceptar.

**Elige preguntas relacionadas con las posibles consecuencias de posibles errores.** Para la edición local, a un revisor se le pueden asignar varias preguntas. Al cambiar la API general, es útil dividir las comprobaciones de almacenamiento, clientes y pruebas entre diferentes agentes. Cada agente debe registrar sus hallazgos antes de compararlos con los de sus colegas.

| Perspectiva de revisión | ¿Qué se puede preguntar sobre la función de historia de compilación? |
| --- | --- |
| Arquitectura | Seguir la solicitud proveniente de la página del proyecto hacia la base de datos. Verificar si las configuraciones disponibles en el servicio todavía son válidas, o si el nuevo manejador está leyendo la tabla ignorando las reglas del proyecto. |
| Duplicación parcial | Descubre cómo la lista que se muestra en el navegador y su exportación a un archivo determinan el orden de los resultados. Compara el comportamiento cuando las fechas son iguales, incluso si las funciones tienen nombres diferentes. |
| Corrección funcional | Utiliza tres configuraciones con el mismo tiempo de registro y un tamaño de página de dos. Verifica los IDs en ambas páginas, busca duplicados y asegúrate de que la paginación se termine correctamente. |
| La capacidad de las pruebas para detectar errores | En una copia separada del código corregido, elimina la condición que requiere pasar a la página siguiente para comparar el número de versiones con el mismo tiempo. Asegúrate de que la prueba detecte cualquier pérdida de una versión específica. La prueba, que calcula la lista de temas esperados utilizando la misma consulta, podría no detectar los errores. |
| Rendimiento | Compara el número de solicitudes enviadas a la base de datos y el tiempo que se tarda en responder a estas solicitudes para historias idénticas, tanto antes como después de la edición. Comprueba si cada detalle se carga como una solicitud separada para cada línea. |
| Compatibilidad | Ejecuta al antiguo cliente con la nueva API. Se determina si es posible distinguir entre la última página y un error. Además, se verifica si es posible continuar procesando las páginas utilizando el antiguo puntero, si tal soporte se promete. |
| Mantenibilidad | Simula la adición de un nuevo campo de ordenación. Enumera los lugares en los que es necesario modificar la solicitud, el formato del puntero de página y las reglas de comparación al mismo tiempo. |

Para corregir los errores en la descripción de la columna, es suficiente verificar la visualización y las traducciones. Para reemplazar el método de evitación del historial, es útil verificar los datos y ejecutar nuevamente al antiguo cliente. Es justificado contar con otro agente cuando se verifican los riesgos significativos, para los cuales el equipo aún no tiene una respuesta confiable. Siete filas en la tabla no requieren siete ejecuciones separadas.

Al revisar un nuevo cuadro de diálogo, pregunta al agente a [compararlo con un diálogo aprobado que sirva para el mismo propósito](#agent-ui-review). "No me gusta el diseño del botón" le da al autor poco con qué trabajar. Un hallazgo útil identifica dónde cambió el orden de acción, muestra la diferencia en dos capturas de pantalla y explica qué sucederá cuando los usuarios presionen Enter por costumbre.

!!! result-check "Cómo comprobar el resultado"
    Abre la revisión y intenta reproducir el problema más grave. Necesitará la versión del código, los datos de entrada, las solicitudes, los resultados esperados y la respuesta real. Si el agente se basa únicamente en la inspección del código, encuentra la condición que identificó y decide qué ejecutar para verificar su conclusión.

## Cómo conciliar los hallazgos de la revisión y decidir si el cambio está listo {#agent-review-decision}

!!! principle "Principio de ingeniería"
    Varios agentes podrían notar diferentes manifestaciones del mismo error. **Agrupa las observaciones según las causas confirmadas, manteniendo todos los modos en los que se puede reproducir el error.** Verifica cada uno de ellos después de corregir el problema. Uno de los clientes podría seguir utilizando la implementación antigua.

Averigua qué casos comprobó cada agente por su cuenta. Por ejemplo, puedes encargar al revisor esta comprobación de la paginación en un entorno de pruebas.

```text
Comprueba si se puede recorrer todo el historial de compilaciones sin omisiones ni duplicados.
Mantén el historial fijo durante la prueba. Elige un caso en el límite entre páginas.
Para cada problema indica la revisión, el archivo, la función, las entradas, los pasos
para reproducirlo y el efecto en el cliente. Distingue los resultados de la ejecución
de las conclusiones de leer el código. Señala los casos que no hayas podido verificar.
Guarda el informe en md_reviews/build-history-pages.md sin modificar la implementación.
```

!!! misconception "Error frecuente"
    «Si dos agentes aprobaron la paginación, seguro que no falta ningún elemento».

    Ambos agentes pudieron usar compilaciones con horas de finalización distintas. Pide a uno que recorra tres con idéntica marca de tiempo, de dos en dos. Compara los tres ID con la lista original y verifica que cada uno aparezca una sola vez.

Este es un ejemplo de informe. La API ordena las compilaciones de más reciente a más antigua por hora de finalización. En caso de empate, aparece primero el número mayor. El cliente envía el cursor recibido en la respuesta para pedir la página siguiente.

```markdown
# Revisión del historial de compilaciones

Revisión 82bd913, copia de trabajo limpia. El problema R1 sigue abierto.
La [especificación](../md_specs/build-history.md) exige que cada compilación aparezca una vez.
El proyecto 7 solo tiene las compilaciones 43, 42 y 41, todas del mismo día a las 10:00:00 UTC.
GET /projects/7/builds?limit=2 devolvió [43, 42] y un cursor.
Repetí la solicitud con el mismo límite y el cursor de la primera respuesta.
Esperaba [41] y recibí []. La compilación 41 no aparece en la lista de la interfaz gráfica.
En history.py, list_builds descartó las tres filas al aplicar finished_at < cursor_time.
Lo comprobé mediante la API. No ejecuté la exportación del informe.
```

Si otro agente avisa de que falta una fila en la exportación, comprueba si esta también usa `list_builds`. Si la causa es la misma, añade a R1 la segunda forma de reproducir el fallo. Si la fila se pierde al escribir el archivo, registra otro problema.

!!! analogy "Analogía cotidiana"
    Imagina que se apagan las luces de dos habitaciones a la vez. Aunque haya saltado un solo interruptor automático, comprueba ambas habitaciones tras resolver la avería. Puede que también se haya fundido una bombilla en la segunda.

| Situación | Decisión antes de fusionar |
| --- | --- |
| El revisor detecta una omisión y el autor obtiene la lista completa. | Compara commits, cambios locales, precisión de las marcas de tiempo, datos, comandos y entorno. Repite las solicitudes con los mismos datos. |
| Los agentes discrepan sobre qué hacer si aparece otra compilación durante la consulta. | Busca el requisito para historiales que cambian durante la paginación. Si falta, acuerda el comportamiento con el responsable de la funcionalidad y documenta el alcance de esta versión. |
| Se incumple un criterio obligatorio. | Entrega al autor un ejemplo que reproduzca el fallo. Tras la corrección, pide al revisor que lo repita en la nueva revisión y compruebe un caso relacionado. |
| La simplificación propuesta puede esperar. | Anota las consecuencias de aplazarla, quién se encargará y cuándo retomarla. Si rechazas una observación, explica el motivo. |

Si el historial no cambia, guarda en el cursor la hora de finalización y el número único de la última compilación de la página. Después de la 42 queda la 41 con la misma hora. La página siguiente incluye las compilaciones anteriores y las que tienen la misma hora y un número menor. Prueba con tres horas iguales, añade una compilación anterior y repite el recorrido para comprobar ambas partes de la condición.

Bajo las [reglas de registro del proyecto](#agent-project-records), el agente responsable guarda los comandos y los resultados en el directorio `md_protocols/`. El agente encargado de la revisión registra las comprobaciones en un archivo nuevo, ubicado en el directorio `md_reviews/`. En la especificación se indican los hallazgos originales y las revisiones que incluyen las correcciones. Los enlaces a esos archivos son suficientes para que se entienda el contenido de las especificaciones.

```markdown
[Aceptación del historial de compilaciones](../md_protocols/build-history.md)
[Nueva comprobación de R1](../md_reviews/build-history-recheck.md)
```

**Cuándo se debe completar la revisión.** Según los criterios requeridos, es necesario que los resultados sean reproducibles; los comentarios deben ser bloqueados mediante una nueva verificación. Los riesgos restantes son comprendidos por la persona responsable de la liberación del producto. Si los agentes repiten el mismo hallazgo, es mejor verificarlo en comparación con la versión completa del código. Se necesita una nueva ronda de pruebas cuando las correcciones afecten a otro contrato o cuando existan dudas específicas que puedan ser verificadas. La decisión de liberar el producto está tomada por el ingeniero responsable. Si solo quedan nuevas solicitudes, [evalúelas por separado de los comentarios relacionados con la tarea actual](#agent-improvement-triage).

!!! result-check "Cómo comprobar el resultado"
    En el informe sobre la reverificación, busca la versión con las correcciones marcadas como R1. Indica también las versiones utilizadas en ambas páginas, así como los resultados de la verificación del exportado. Si se encontraron algos problemas durante el proceso de verificación, esto debe estar claramente indicado en el informe. También debe quedar claro qué riesgos aún no han sido resueltos y quién tomó las decisiones relacionadas con estos problemas.

## ¿Hay que leer cada línea de código que escribe el agente? {#agent-review-depth data-edition-fallback="agent-review-decision"}

!!! principle "Principio de ingeniería"
    **Comienza identificando el alcance completo del cambio.** Decide qué tan detalladamente se debe revisar cada parte, en función del coste que implica cometer errores, de cuán fácil es revertir las acciones y de la calidad de las verificaciones independientes. Una sola línea en una condición de eliminación puede requerir más atención que mil líneas de código generado de forma reproducible.

Antes de la revisión, crea una lista de todos los archivos que han sido modificados, agregados o eliminados. Compara esta lista con los requisitos que se le dieron al agente. Indica individualmente qué ha cambiado en las configuraciones, las dependencias, las pruebas y el proceso de construcción. Si esperabas ver cambios en el formulario, pero en lugar de eso aparece una migración de base de datos en la lista, determina primero por qué es necesario hacerlo. Para verificar una solución específica, a veces es necesario leer el código original que llama a la función modificada.

| ¿Qué cambió el agente? | ¿Por dónde empezar a revisar? | ¿Cuándo es necesario investigar más a fondo? |
| --- | --- | --- |
| Texto de ayuda | Revisa el significado, la traducción y cómo se muestra en pantalla. | El texto explica las consecuencias de una operación irreversible. Comprueba que describa lo que hace el programa. |
| Formulario estándar del kit de interfaz | Revisa cómo se usa la plantilla común. Introduce datos incorrectos y corrígelos. | El agente ha implementado su propia lógica de guardado o ha cambiado el comportamiento de la plantilla. |
| Cambios repetitivos hechos por un generador | Lee el esquema de origen y los cambios en el generador. Vuelve a generar los archivos, compara los resultados y comprueba casos representativos. | No puedes reproducir el resultado, hay cambios manuales o algunos campos siguen reglas especiales. |
| Reglas de negocio, permisos o límites de una transacción | Lee en detalle todas las rutas de decisión afectadas, incluidas las salidas anticipadas y la gestión de errores. | No sabes qué clientes se saltan la ruta común. Identifícalos antes de aceptar el cambio o pide ayuda a la persona responsable del subsistema. |
| Script de migración o eliminación de datos para un solo uso | Prueba en una copia de los datos qué registros se eligen y en qué orden se escriben. Simula una interrupción, repite la operación y comprueba la recuperación. | No puedes restaurar los datos originales o el ensayo ha afectado a registros ajenos a la operación. Detén la ejecución hasta eliminar el riesgo. |

**¿Cuándo conviene leer el código de forma selectiva?** Supón que un agente añade un campo de fecha opcional a la especificación de una API. El diff ocupa 1800 líneas. Un generador de código produjo 1760 y un desarrollador escribió las otras 40. Son cifras ilustrativas. ¿En qué centrarías la revisión?

1. Lee los cambios en el esquema y todas las ediciones manuales. Aclara las diferencias entre una fecha faltante, un valor claramente vacío y una fecha específica. Verifica cómo el cliente anterior manejará la nueva respuesta.
2. Determina si la versión del generador, sus plantillas y sus parámetros han cambiado. Realiza el proceso de generación nuevamente sobre una copia limpia, con el nuevo esquema. Compara **todos** los archivos resultantes con la versión propuesta. Así, podrás detectar cualquier inserción manual dentro del código idéntico.
3. Verifica el comportamiento del cliente utilizando ejemplos independientes de respuestas. Si hay coincidencias, significa que estos archivos pueden obtenerse según el esquema especificado, bajo las condiciones dadas. El mismo error en la plantilla también se reproducirá. Para cada forma diferente de representar la fecha, verifica un ejemplo por separado.
4. Si el resultado coincide con las expectativas, y las plantillas son conocidas y han sido probadas, además de que se abarcan todos los casos relevantes, entonces el equipo puede simplemente revisar las partes características del código generado. Si has habido cambios en la propia plantilla, es necesario identificar a todos sus usuarios y reevaluar el alcance de las pruebas.

**¿Qué hacer cuando los cambios son demasiado importantes para tomar una decisión segura?** Pídele al agente que separe los cambios mecánicos de los cambios de comportamiento. Requerir que cada parte pueda ser probada en su propia versión, y luego repetir el proceso de aceptación para la versión combinada al final. Muchas líneas idénticas, escritas por un modelo sin un generador reproducible, no proporcionan ninguna base para la lectura selectiva.

> Separa los cambios según el método utilizado para obtener los archivos. Para los archivos generados, especifica el esquema original, la versión del generador y el comando necesario para reproducirlos. Indica cualquier modificación manual, incluyendo la configuración y las pruebas. Para cada modificación, describe el comportamiento que afecta y muestra los datos de entrada en los que esto se ve claramente. Por ahora, deja la copia de trabajo sin cambios.

En el informe de revisión, indica qué secciones se leyeron detenidamente, qué fue verificado mediante la generación y ejecución del código, y cualquier duda que aún persiste. Si el proyecto requiere una revisión exhaustiva de ciertos archivos, entonces cumpla con este requisito.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que has vuelto a generar los archivos y los has comparado con la versión editada del agente. Solo hay una línea que difiere. En la versión del agente, esta línea contiene la fecha actual, si no hay un campo para la fecha disponible. ¿Podemos aceptar los demás cambios basándonos en esta comparación? Primero, determina la fuente de la discrepancia y las razones por las cuales falta la fecha. Verifica el cliente con la respuesta antigua, sin el campo para la fecha. Incluso si todas las demás líneas son idénticas, esta única línea cambia el significado del documento.

## Cómo comprobar que entiendes la corrección del agente {#agent-review-prediction data-edition-fallback="agent-review-decision"}

!!! principle "Principio de ingeniería"
    Un ejemplo extraído de un informe de un agente sigue siendo válido, incluso cuando los criterios de selección de datos sean incorrectos. **En el nuevo ejemplo, primero se determina el resultado esperado basándose en los requisitos. Luego, se predice de forma independiente el resultado basándose en el código.** Cualquier discrepancia indica que existe un defecto o una condición que no se tuvo en cuenta en los requisitos.

**Reglas de autoevaluación**

1. Define una propiedad que deba conservarse para todos los datos válidos. Por ejemplo, cuando se itera a través de una lista inmutable, cada elemento se encuentra exactamente una vez.
2. Encuentra en el código la condición que determina si un registro aparece en los resultados. Elige los datos de prueba tanto a ambos lados de esa línea de demarcación, como justo en ella.
3. Deriva el resultado esperado a partir de los requisitos establecidos. Luego, analiza el código manualmente, teniendo en cuenta el orden de las clases y el tamaño de la página.
4. Compara su predicción con la ejecución real del programa. Si su predicción fue incorrecta, encuentra el primer paso en el que se produjo la divergencia. Si el programa también estaba equivocado, proporcione al agente la entrada y los requisitos que no se cumplieron.
5. Cambien una de las condiciones y repitan el ejercicio. ¿Pueden explicar en qué se basa la solución que propusieron?

**Pruébalo por tu cuenta.** Una API devuelve cuatro compilaciones del mismo día. Las compilaciones 43, 42 y 41 terminaron a las 10:00:00. La 40 terminó a las 09:59:59. El servidor las ordena de la más reciente a la más antigua y, en caso de empate, coloca primero la de número más alto. En cada página caben dos registros. En la primera aparecen 43 y 42. El historial permanece fijo mientras pasas de una página a otra.

El agente propone seleccionar todas las filas cuyo tiempo de finalización sea **menor o igual** al del último registro de la página anterior. El cursor solo muestra la hora, 10:00:00. Anota los números de compilación que espera en la página dos antes de continuar leyendo.

| Regla de selección | Registros que coinciden en el orden de los resultados | Segunda página |
| --- | --- | --- |
| Antes de las 10:00:00, sin incluir esa hora | 40 | 40 |
| Hasta las 10:00:00 inclusive | 43, 42, 41, 40 | 43, 42 |
| Antes de las 10:00:00, o a las 10:00:00 si el número de compilación es menor que 42 | 41, 40 | 41, 40 |

Bajo la regla propuesta por el agente, la construcción 41 cumple con los requisitos, pero aun así no aparece en la página dos. Las construcciones 43 y 42 ocupan ambos espacios. Para la última regla de la tabla, el servidor necesita tanto el timestamp como el número de la construcción del último registro mostrado. Una prueba que solo verifique el número de filas en la página dos omitirá los duplicados.

!!! result-check "Cómo comprobar el resultado"
    Ahora cambia la regla para que, en caso de empate, aparezca primero la compilación con el número más bajo. La primera página mostrará la 41 y la 42. Para continuar después de la 42 con la misma marca de tiempo, selecciona las compilaciones con un número **mayor que** 42. Las de fechas anteriores siguen yendo después. En la segunda página deberías ver la 43 y la 40. Invertir el sentido de las dos comparaciones sería un error.

## Cuándo recurrir a un solo agente revisor y cuándo dividir el trabajo {#agent-work-patterns}

!!! principle "Principio de ingeniería"
    Los implementadores pueden crear partes del sistema que no sean compatibles entre sí. **Antes de trabajar en paralelo, es necesario coordinar los términos del contrato, los ejemplos de control y los límites de las modificaciones.** Después de completar la integración, se debe verificar la interacción entre los componentes en la versión común.

Por ahora, la razón para saltar el proceso de construcción es desconocida. Un agente puede comparar secuencialmente la respuesta de la API, los datos en la memoria del cliente y las filas de la tabla. Si es necesario verificar la solución corregida, asigna a un agente independiente para comparar los resultados con las especificaciones. Si tanto el cliente como el servicio necesitan ser desarrollados al mismo tiempo, primero describa el formato de intercambio de datos (*enfoque contract-first*).

Por ejemplo, estén de acuerdo en que la última página debe contener `next_cursor: null`. Una historia vacía devolverá un array vacío, junto con el mismo indicador de finalización. Proporcionen ejemplos de las primeras, últimas y páginas vacías. De lo contrario, el servidor puede devolver `null`, y el cliente tendrá que esperar una cadena vacía y volver a cargar la primera página.

Separa los cambios realizados por el cliente y por el servicio, según las categorías correspondientes. Asigna a una persona que sea responsable del esquema general de la API, y acuerden quién será el encargado de actualizar el código generado por el cliente. [Git working trees](https://git-scm.com/docs/git-worktree) ayuda a aislar los archivos. Asegúrate de que los agentes no sobrescriban los datos de prueba del otro en la base de datos compartida. [Opciones para organizar las operaciones de los agentes](https://www.anthropic.com/research/building-effective-agents)

!!! result-check "Cómo comprobar el resultado"
    Conecta a un cliente real al servicio modificado. Verifica que el cliente muestre los tres resultados en dos solicitudes, y que se detenga después de la segunda página. Repite la verificación en el proyecto, sin mostrar ningún resultado.

## Cómo delegar una pregunta de investigación en un subagente {#agent-delegate-research}

!!! principle "Principio de ingeniería"
    La identificación de las dependencias puede ocupar una parte importante del contexto del agente principal. **Dale al subagente un número limitado de preguntas, un rango de áreas de búsqueda y un formato para las respuestas verificadas.** El agente principal puede verificar las dependencias identificadas utilizando el código original.

Un **subagente** se encarga de una tarea separada y reporta sus resultados al agente principal. Supongamos que `build-status` imprime una sola palabra: `passed`. Los desarrolladores quieren que este script devuelva JSON que contenga el número de construcción y el tiempo de finalización. Antes de cambiar el resultado por defecto, averigua qué se lee en la salida estándar (`stdout`). Si sabe que solo hay un script, abre ese script. Si los llamadores están distribuidos por todo el proyecto, puede delegar esa investigación separadamente de la implementación.

> En esta revisión, revisa la configuración de CI, los scripts de lanzamiento y los ejemplos de documentación. Encuentra a los consumidores de la salida de build-status. Para cada uno de ellos, identifica el archivo y la línea que analiza la salida, y explica qué sucedería si el comando se cambiara a JSON. Proporciona un ejemplo reproducible. Deja los archivos sin cambios y indica lo que ha buscado.

Si el script de ejecución compara toda la línea con `passed`, entonces la respuesta `{"status":"passed"}` violará la comparación, incluso cuando el código de salida sea 0. El agente principal abre el script encontrado, verifica la condición y registra la dependencia en el protocolo. Ahora, se puede implementar un modo separado `--json`, donde el formato original se mantiene por defecto. Los consumidores de comandos externos pueden permanecer fuera del repositorio. [Ejemplo de análisis de script](#agent-script-inventory) · [Delegar las investigaciones](https://www.anthropic.com/research/building-effective-agents)

!!! result-check "Cómo comprobar el resultado"
    Toma la condición del script encontrado y pruébela tanto en el formato antiguo como en el nuevo formato JSON. Indica qué consumidores han sido confirmados, y cuáles no tienen información disponible en este momento.

## Ejercicio. Cómo pueden ocultarse mutuamente dos fallos en la búsqueda de pedidos {#agent-review-example}

!!! principle "Principio de ingeniería"
    La respuesta esperada a veces ocurre por razones incorrectas. **Verifica cómo cambia la respuesta del programa cuando cada defecto se corrige por separado.** Compara los nombres de las pruebas que fallan. El número total de errores puede permanecer igual, aunque ahora un escenario diferente está causando el fallo.

En este ejercicio, una sola función debe restringir la búsqueda únicamente a la tienda seleccionada y manejar el espacio en blanco de manera consistente, según el orden en que se reciben los números y se leen desde el almacenamiento. Resuelve tú mismo las tres preguntas del diagrama, o asígnalas a agentes que revisen la misma versión. Luego, [compare las conclusiones obtenidas](#agent-review-decision).

```{.text .ascii-diagram role="img" aria-label="Revisar el comportamiento, las interfaces y la duplicación en una sola revisión. Reproducir los hallazgos y verificar las correcciones realizadas."}
Una especificación y una revisión del código
  |
  +--> Comportamiento: ¿de qué pedido se ve el estado? --+
  +--> Interfaz: ¿a dónde llega store? -----------------+
  +--> Duplicación: ¿dónde se comparan los números? ----+
                                                        |
  +-----------------------------------------------------+
  v
Comparar los informes de los agentes y reproducir los fallos
  |
  v
Decidir cómo abordar cada hallazgo
```

Para cada solicitud, obtener el resultado esperado a partir de los datos originales. [Ejemplo de aceptación independiente](#agent-independent-verification)

**Para esta práctica**, necesitas Python 3 y un terminal. Guarda el archivo [working_service](#agent-order-example) y los [cinco pruebas de la práctica de aceptación](#agent-regression-suite) en un directorio separado. Verifica que el comando `python3 -m unittest -v test_orders` funcione correctamente. A continuación, se presenta una simplificación que un agente podría proponer. Para ver qué cambios se realizan, reemplaza solo la definición de `find_status` en tu copia del código.

```python
def find_status(orders, store, number):
    key = number.strip().casefold()
    for order_store, order_number, status in orders:
        if order_number.casefold() == key:
            return status
    return None
```

Antes de leer el análisis, examina `find_status` desde tres perspectivas diferentes. ¿Qué estado tendrá el operador en Passage para A-17? ¿Dónde se utiliza el código proporcionado por tienda? ¿Trata igualmente los espacios en el número de entrada y el número almacenado?

| Revisor | Observación | Implicación |
| --- | --- | --- |
| Agente que revisa el comportamiento de la búsqueda | `python3 orders.py --store passage --number A-17` muestra «Listo para recoger». Se esperaba «Enviado». | La consulta del operador reproduce el fallo. El estado que aparece corresponde a otra tienda. |
| Agente que revisa la interfaz de la función | El comando pasa `store`. La función lee `order_store` de cada pedido, pero nunca lo compara con `store`. Devuelve el estado del primer pedido cuyo número coincide. | Ya sabemos qué causa el primer fallo. Para corregirlo no hace falta cambiar los argumentos del comando. |
| El agente verifica si hay código duplicado. | Al número de la consulta se le aplica `strip().casefold()`. Al de la fila guardada solo se le aplica `casefold()`. Para `depot / b-04`, el programa devuelve «Pedido no encontrado». | Se ha identificado una discrepancia separada. La regla existente `number_key` funciona tanto en el lado derecho como en el izquierdo de la comparación. |

**¿Por qué pasó una de las pruebas por casualidad?** En estos datos solo Depot tiene un pedido con el número `" B-04 "`. Los espacios en el registro ocultan otro fallo de la función. La búsqueda no comprueba si el pedido pertenece a la tienda seleccionada. Fíjate en cómo cambian los dos resultados a medida que corriges los fallos.

| Versión de búsqueda | `depot / b-04` | `passage / B-04` |
| --- | --- | --- |
| Código del ejemplo anterior | Pedido no encontrado (incorrecto) | «Pedido no encontrado» es lo esperado, pero la búsqueda falló por los espacios. |
| Solo se ha corregido la comparación del número de pedido | En preparación (correcto) | En preparación (pedido de otra tienda) |
| Se ha restablecido también la comparación de la tienda | En preparación (correcto) | Pedido no encontrado (correcto) |

**Compara los nombres de las pruebas que fallaron.** Con la función errónea del código anterior, ejecuta `python3 -m unittest -v test_orders`. Luego, muestra los nombres de las pruebas marcadas como `FAIL`. Para obtener el número promedio de líneas de la tabla, sustituye solo la condición en el bucle: `if order_number.casefold() == key:`, por `if number_key(order_number) == key:`. Ejecuta nuevamente la prueba.

En las dos ejecuciones fallaron tres de las cinco pruebas, pero no fueron las mismas tres. Ahora pasa `test_spaces_in_source` y falla `test_missing_in_selected_store`. La búsqueda ya encuentra B-04 aunque haya espacios en el registro original. Al mismo tiempo, ha quedado al descubierto otro fallo. El programa devuelve ese pedido al buscarlo en Passage porque no filtra por tienda.

Al terminar la comprobación, restaura la función correcta y ejecuta las cinco pruebas. Si al revisar distintas tareas vuelves a encontrar copias de la misma regla, [evalúa si conviene cambiar los límites de los módulos](#agent-codebase-growth). Repasa los resultados con la [lista de comprobaciones para el desarrollo con agentes](#agent-practice-checklist). En el ejemplo de las traducciones de una aplicación web veremos cómo [convertir una comprobación recurrente en una habilidad del agente](#agent-skills).

!!! result-check "Cómo comprobar el resultado"
    Para cada riesgo identificado por el agente de revisión, se debe buscar el resultado de la comprobación correspondiente a la revisión especificada. Por ejemplo, el orden de búsqueda A-17 y la respuesta del programa pueden indicar si el programa devolvió un pedido de otro tienda. Si una comprobación no pudo realizarse, se debe indicar exactamente qué sigue sin saberse y por qué.
