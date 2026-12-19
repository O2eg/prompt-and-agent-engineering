# Good enough - cuándo dejar de mejorar una funcionalidad {#agent-good-enough data-edition-fallback="agent-entropy-routine"}

Supongamos que le pedimos a un agente que mejore la exportación en formato CSV. Esto corrige un error que causaba la eliminación de filas y hace que la exportación sea más rápida. En la siguiente revisión, se sugiere el uso de la caché para guardar los informes. Una vez más, se añade una opción para configurar el tiempo de validez de la caché, así como una tarea en segundo plano para limpiar la caché. Ahora tienes que investigar por qué los usuarios a veces descargan informes obsoletos después de haber corregido los datos. ¿Cuándo deberías haber detenido el proceso?

**«Good enough» te da un criterio para dejar de iterar.** Los usuarios ya pueden completar la tarea en condiciones reales. Has comprobado que se cumplen los requisitos obligatorios. El beneficio esperado de otro cambio ya no compensa su coste y su riesgo. La decisión vale para esta versión. Conviene revisarla si cambia la carga, aparece otro grupo de usuarios o se descubre un fallo.

Haz dos preguntas separadas. **¿Podemos aceptar esta versión? ¿Vale la pena realizar otra ronda de cambios?** A veces, la respuesta a ambas preguntas es no. Supongamos que la exportación sigue fallando, pero el agente ya ha agotado su presupuesto y sigue intentando el mismo arreglo. Detén las ediciones automáticas. Deja el problema abierto.

## Por qué «mejóralo otra vez» puede convertirse en una tarea interminable {#agent-improvement-loop}

!!! principle "Principio de ingeniería"
    La instrucción «encontrar cinco mejoras más y implementarlas» indica la cantidad de oraciones que se necesitan. Deja abierta la cuestión de qué características del producto deben cambiarse. **Antes de realizar cualquier cambio nuevo, es necesario identificar una deficiencia específica en la versión actual y determinar cómo se puede solucionarla.**

Imagina que primero le pides a un agente que «haga más flexible la exportación». El agente permite elegir el separador de campos del CSV en la configuración. Luego le pides a otro que «simplifique el uso del informe». El segundo elimina la opción porque el único programa que lee el informe solo admite comas. Si vuelves a pedir más flexibilidad, puedes acabar donde empezaste.

```{.text .ascii-diagram role="img" aria-label="Una solicitud de flexibilidad añade una opción de configuración. Una solicitud para simplificar el formulario elimina esa opción. Sin un caso de uso real en el que se pueda decidir entre ambas opciones, el ciclo se repite."}
     +----> «Flexibiliza la exportación» ----> Añadir selector de separador
     |                                              |
     |                                              v
     +----- Quitar el selector <---- «Simplifica el formulario»
```

**¿Cómo surge la excesiva complejidad?** Si se acepta cada frase, entonces las capacidades previamente agregadas se convierten en una fuente de nuevos desafíos. Para configurar esto, es necesario tener una forma de almacenar los valores. Para los valores almacenados, es preciso elegir entre las configuraciones del usuario y las configuraciones del proyecto. Para los separadores incompatibles, es necesario implementar un sistema de manejo de errores. Todas estas tareas parecen razonables, hasta que alguien pregunta si realmente es necesario elegir un separador en absoluto.

Si has solicitado cambiar la configuración del separador varias veces, [dé al agente la oportunidad de revisar la idea original](#agent-design-pressure). Pídele que encuentre un programa que requiera un separador diferente, y un ejemplo de archivo que no pueda leer. Asegúrate de indicar que, si no hay ningún usuario que solicite esto, entonces las configuraciones pueden permanecer sin cambios para esta versión.

**Cómo salir de un bucle.** Separa la identificación de los defectos de la decisión de modificar el código. Pídele al agente que nos muestre primero quién está enfrentando el problema, en qué condiciones ocurre y qué pasará si el programa se mantiene sin cambios. Permítele al agente completar la revisión sin ninguna objeción. Si dos recomendaciones entran en conflicto, indica qué propiedad es más importante para el usuario y por qué.

Si deseas **comparar varias opciones**, pídele al agente que las considere en una sola versión original. Por ejemplo, compara tres formas de acelerar el proceso de exportación, utilizando los mismos archivos. Basándose en los resultados, podrás elegir una opción o mantener la versión original. Al aplicar las tres modificaciones en secuencia, será difícil determinar cuál de ellas fue más efectiva.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que el agente ofrece la posibilidad de revertir la elección del separador, de modo que el usuario pueda abrir el informe en otro programa. Determina si este programa está entre los que son compatibles con esta configuración, y qué archivos no puede leer. Si por ahora no hay necesidad de hacerlo, guarda la opción para revertir a la elección anterior y concluya la discusión sobre la configuración.

## Cómo derivar los requisitos de las condiciones reales de uso {#agent-real-constraints}

!!! principle "Principio de ingeniería"
    La función puede tener muchas aplicaciones técnicas posibles. **Selecciona los escenarios en los que el equipo es responsable, y describe las consecuencias de no cumplir con esas responsabilidades en cada uno de ellos.** La frecuencia de uso ayuda a evaluar los beneficios que se pueden obtener, mientras que la gravedad de las consecuencias ayuda a identificar situaciones raras que no se pueden ignorar.

Para evaluar la tarea, es necesario observar el comportamiento del usuario, utilizar archivos de muestreo anónimamente generados, datos sobre la carga y contactar al soporte técnico para obtener ayuda. Es importante indicar durante qué período se recopilarán los datos. Una muestra semanal puede no proporcionar información útil para la preparación del informe anual.

| ¿Qué es lo que se debe descubrir antes de optimizar? | Cómo la respuesta afecta la decisión |
| --- | --- |
| ¿Quién recibe el resultado y qué hace después? | Si se utiliza un programa para leer automáticamente archivos CSV, entonces el formato está limitado por los requisitos de ese programa. |
| ¿Con qué frecuencia se realiza esta operación, y quiénes están esperando en ese momento? | En un informe interactivo, es necesario que haya un retraso antes de que la persona realice la próxima acción. Para el procesamiento durante la noche, es crucial asegurarse de que todo esté listo para el inicio de la siguiente etapa. |
| ¿Cuál es el volumen habitual, y ¿qué volumen máximo se promete que sea soportado? | Verifica tanto el conjunto de datos característicos como el límite superior. Anota la previsión de crecimiento por separado de los volúmenes medidos. |
| ¿Qué sucederá en caso de un error, y ¿es posible solucionarlo? | Descargar el archivo nuevamente y restaurar los datos perdidos requiere medidas diferentes. |
| ¿Quién será el responsable de dar soporte a este mecanismo adicional? | Para un nuevo lote de tareas, alguien tendrá que superar las pausas, las repeticiones y las operaciones que aún no han terminado. |

**Proyecto de ejemplo.** Cinco analistas exportan un informe una vez por semana. Generalmente, el informe contiene alrededor de 200 filas; puede llegar hasta 500 filas al final del trimestre. Cada analista carga el archivo CSV en una herramienta de reconciliación. El equipo ha acordado soportar informes que contengan hasta 500 filas. Hasta ahora, la única mención de un millón de filas se encuentra en la propuesta del agente.

Ahora, consideremos otro proyecto. Su informe diario contiene un millón de filas, y no cabe en la memoria del proceso. Leer y escribir por bloques permite solucionar este tipo de problemas. El primer equipo necesitaría una razón propia para realizar el mismo cambio. Por ejemplo, las mediciones podrían indicar que incluso 500 filas exceden la memoria disponible cuando los campos de texto son muy largos.

!!! result-check "Cómo comprobar el resultado"
    Pregúntense por qué el equipo eligió un límite de 500 filas. Esto refleja tanto los volúmenes al final del trimestre como un acuerdo con los clientes. Si lo único que saben es el tamaño promedio de los archivos, pregúntense sobre los volúmenes máximos. Acuerden qué se debe mostrar a los usuarios cuando exceden ese límite.

## Cómo definir los criterios de finalización antes de tocar el código {#agent-done-criteria}

!!! principle "Principio de ingeniería"
    Si el equipo aclara el objetivo después de cada informe del agente, el trabajo puede continuar incluso después de que se complete la tarea inicial. **Escribe de antemano los resultados requeridos, las condiciones de prueba y los límites para la versión actual**. Considera los nuevos requisitos por separado, incluso si es posible implementarlos fácilmente junto con la revisión principal.

Al trabajar con agentes, es conveniente combinar varias reglas de ingeniería en uno solo.

- **Definición de lo que está listo (criterios para la preparación del equipo).** Se discute qué se debe hacer con respecto a los cambios que han sido aceptados (por ejemplo, superar las pruebas obligatorias, obtener revisiones y actualizar la documentación relevante). Se agregan estos criterios a la lista de criterios de aceptación para una función específica.
- **KISS - Manténlo simple.** Entre las opciones que cumplen con los requisitos, elige aquella que sea la más fácil de explicar, verificar y mantener. Una función corta que pierde parte de sus datos en silencio no se considera una buena opción.
- **YAGNI (Posponer lo que no es necesario por ahora).** Documenta los eventos que requerirán una expansión en el futuro. Por ejemplo, puede volver a elegir el formato adecuado cuando haya un segundo usuario con requisitos diferentes para el archivo.

**Ejemplo de un criterio de aceptación para la exportación.** Supongamos que los analistas aceptan esperar hasta cinco segundos para que el archivo esté listo. Han comprobado que así pueden continuar la revisión sin interrupciones importantes. Este límite sirve para su forma de trabajar. Otro equipo podría necesitar un tiempo distinto.

| Requisitos para esta versión | Cómo demostrar el cumplimiento |
| --- | --- |
| El archivo CSV contiene cada fila seleccionada exactamente una vez, hasta y incluyendo 500 filas. | Carga los ejemplos de exportación en la herramienta de reconciliación. Compara las identificaciones y los valores de los campos con los datos originales, incluyendo comas, signos de interrogación y saltos de línea. |
| Un informe de tamaño excesivo no puede considerarse como un informe completo. | Seleccionar 501 filas. Este proyecto requiere que se presente un mensaje claro que explique los límites. No se debe publicar ningún archivo truncado. |
| El archivo completo está disponible para descargar en tan solo 5 segundos. | Realiza cinco pruebas en el entorno de producción acordado, utilizando las mismas 500 filas de datos, y sin utilizar informes generados previamente. En cada prueba, medie el tiempo que transcurre desde que se realiza la solicitud hasta que el archivo completo está disponible. |
| Los destinatarios no pueden descargar un archivo que está parcialmente escrito. | Interrumpe la escritura a mitad de camino en un entorno de prueba. Verifica que la exportación incompleta nunca aparezca en la lista de archivos disponibles. |

**¿Qué está fuera del alcance?** Esta versión soporta un solo formato CSV. La entrega programada y los formatos definidos por el usuario son tareas separadas. Cinco ejecuciones exitosas solo establecen el tiempo necesario bajo las condiciones que se probaron. Si varios analistas exportan informes al mismo tiempo, se debe realizar una prueba de carga para ese escenario.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que las primeras cuatro ejecuciones del proceso de exportación duraron 4.1 segundos, 4.3 segundos, 4.2 segundos y 4.4 segundos, respectivamente. La quinta ejecución duró 5.5 segundos. El tiempo promedio es de 4.5 segundos. ¿Podemos aceptar esta velocidad de exportación? El equipo ha limitado la duración de cada prueba. Por lo tanto, es necesario analizar aún más el resultado final. No podemos simplemente cambiar el criterio para calcular el promedio de las últimas ejecuciones.

## Rendimientos decrecientes - ¿qué aportaría otra iteración? {#agent-diminishing-returns}

!!! principle "Principio de ingeniería"
    Los primeros ajustes pueden eliminar la parte más costosa de la operación. **Para decidir si continuar con la siguiente iteración, compara los beneficios esperados con los de la última versión verificada.** Los ahorros obtenidos mediante los ajustes anteriores seguirán estando disponibles, incluso si decida detener la operación en este momento.

**La disminución de los beneficios** ocurre cuando, para costes comparables, cada cambio posterior aporta un beneficio adicional menor. La mejora general puede seguir pareciendo significativa. Pregúntale al agente lo siguiente: «Si mantenemos la versión verificada anteriormente, ¿qué exactamente se perderá para el usuario?»

Imagina que intentas acelerar la exportación de un informe que tarda 20 segundos. El eje horizontal representa las sucesivas modificaciones del código. El vertical indica cuánto tiempo ahorra el usuario en cada exportación con respecto a la versión original. Los puntos posteriores a la cuarta iteración ilustran qué pasaría si siguieras optimizando.

```{.text .ascii-diagram role="img" aria-label="El tiempo ahorrado en comparación con los 20 segundos iniciales aumenta rápidamente a 15 segundos en la cuarta iteración, y luego apenas cambia."}
Tiempo ahorrado por exportación (s)
   ^
16 |
15 |                               *-------*-------*-------*
14 |                       *------/
   |                   ___/
12 |               *--/
   |             /
10 |           /
   |         /
 8 |       *
   |      /
 6 |     /
   |    /
 4 |   /
   |  /
 2 | /
   |/
 0 *-------+-------+-------+-------+-------+-------+-------+--> Iteración
   0       1       2       3       4       5       6       7
                                   |
                         Tiempo de exportación: 20 - 15 = 5 s
```

| Iteración | Hora de exportar | Tiempo total ahorrado | Tiempo ahorrado con la última modificación. |
| --- | ---: | ---: | ---: |
| 0. Referencia inicial | 20 s | 0 s | - |
| 1 | 12 s | 8 s | 8 s |
| 2 | 8 s | 12 s | 4 s |
| 3 | 6 s | 14 s | 2 s |
| 4 | 5 s | 15 s | 1 s |
| 5 | 4.8 s | 15.2 s | 0.2 s |
| 6 | 4.7 s | 15.3 s | 0.1 s |
| 7 | 4.7 s | 15.3 s | 0 s |

Para cada versión, el tiempo necesario para la prueba más lenta de las cinco se indica en la tabla. En el gráfico, los valores se redondean a segundos enteros. En la cuarta iteración, el tiempo necesario para la prueba más lenta se encuentra dentro del rango aceptable. Si todos los demás requisitos también se cumplen, entonces se puede detener aquí. En un experimento real, se deben repetir las mediciones bajo condiciones comparables. Si la variación en el tiempo es similar a lo que se espera de la mejora propuesta, entonces aún no es demasiado pronto para afirmar que se ha logrado alguna mejora.

**Cómo evaluar la quinta iteración.** En nuestro ejemplo, cada uno de los cinco analistas exporta un informe por semana. Utilizaremos 50 semanas laborales para el cálculo. A lo largo del año, esto equivale a 250 exportaciones. Según la tabla, el tiempo de ejecución más lento ha mejorado en 0.2 segundos. Para evaluar el ahorro anual, necesitamos calcular el promedio de mejora en los datos característicos. Supongamos que una serie de mediciones muestra que la mejora también es de 0.2 segundos por tiempo de ejecución.

```{.text .ascii-diagram role="img" aria-label="Ahorrar 0.2 segundos por ejecución significa ahorrar 50 segundos en un año, con 250 ejecuciones al año. Con más de 90,000 ejecuciones, se puede ahorrar cinco horas de trabajo."}
                Ahorro por ejecución: 0,2 s
                         |
             +-----------+-----------+
             |                       |
       250 al año             90 000 al año
             |                       |
        250 x 0.2 s            90,000 x 0.2 s
             |                       |
             v                       v
      50 segundos al año       5 horas al año
```

En la rama derecha, se considera otro proyecto. Este proyecto tiene una mayor frecuencia de exportaciones. Los ahorros en un año son de 18 000 segundos, o cinco horas de tiempo total de espera. Para evaluar los ahorros en tiempo de trabajo, es necesario determinar si el tiempo de espera interrumpe el trabajo de la persona. Si las exportaciones se realizan en segundo plano, también es importante ver si la siguiente etapa comienza antes y si los costes computacionales disminuyen.

**Se debe comparar los beneficios con el coste.** Supongamos que un desarrollador invierte una hora en implementar y mantener esta optimización durante el primer año. Si se ahorran 0.2 segundos por cada ejecución, se necesitan `3,600 / 0.2 = 18,000` ejecuciones para ahorrar una hora de espera. Pero esto solo se refiere al tiempo empleado. Para estimar el beneficio financiero, hay que tener en cuenta los costes laborales, los costes de infraestructura y cuánto del tiempo ahorrado realmente puede ser utilizado por las personas.

**¿Por qué el valor total puede disminuir?** Supongamos que un agente ofrece ahorrar otros 0.2 segundos utilizando la caché de los informes ya generados. Si, después de actualizar los datos originales, la caché sigue devolviendo los mismos valores, los analistas tendrán que volver a verificar los datos. Pero si los valores actuales son obligatorios, entonces esta opción ni siquiera se considerará para su aceptación. El gráfico muestra solo uno de los posibles escenarios. A veces, una corrección posterior puede corregir un error grave y traer más beneficios que todas las correcciones anteriores juntas.

!!! result-check "Cómo comprobar el resultado"
    En nuestro ejemplo, el proceso de exportación se aceleró en 14 segundos durante las primeras tres iteraciones. Sin embargo, todavía se necesita un segundo más para alcanzar el umbral deseado. La cuarta mejora está justificada por los requisitos acordados. En la quinta iteración, con 250 exportaciones al año, se necesita una mejora adicional. Si la gestión de la caché requiere comprobaciones mensuales, explica qué problemas reales se resolverán, además de ahorrar 50 segundos en el tiempo de espera anual.

## ¿Qué sugerencias del agente conviene llevar a la práctica? {#agent-improvement-triage}

!!! principle "Principio de ingeniería"
    El informe del revisor puede contener incumplimientos del contrato, ideas para el futuro y comentarios relacionados con el estilo. **Para cada frase, determinar qué sucedería si no se realizaran correcciones en esta edición.** Basándose en los comentarios, es más fácil decidir si se deben realizar correcciones, realizar revisiones adicionales o completar el trabajo.

| Lo que informó el agente | Lo que el desarrollador debe verificar: | ¿Qué hacer? |
| --- | --- | --- |
| Bug confirmado | ¿En qué datos se reproduce esto, y cuáles son las consecuencias para el usuario? | Arregla el defecto de bloqueo antes de la aceptación. En cuanto al resto, toma una decisión clara respecto a su prioridad. |
| Violación de una obligación imperativa | ¿Qué condición no se cumplió durante el proceso de aceptación, hasta un valor específico? | Deja el trabajo abierto y vuelve a comprobarlo después de realizar cualquier corrección. |
| Un fracaso plausible que tuvo consecuencias graves | ¿Bajo qué condiciones puede ocurrir un fracaso, y qué medidas ya existen para enfrentar tales situaciones? | Realiza una comprobación específica antes de decidir lanzar el producto. |
| Mejora medible | ¿Cuánto ayuda el cambio bajo una carga de trabajo típica y cuánto costará mantener? | Acepta el cambio si los beneficios justifican el coste y si se cumplen todos los demás requisitos. |
| Una función para un posible usuario en el futuro | Si existe una necesidad confirmada y un plazo límite | Si no es necesario especificar la condición para regresar a la idea original, entonces… |
| Diferente estructura o estilo de código | ¿Hay alguna violación de las reglas del proyecto, o existe algún problema específico en términos de soporte? | En los casos en que las opciones son equivalentes, es mejor mantener la configuración actual, para evitar comprobaciones innecesarias que no aportarían ningún beneficio real. |

**Ejemplo de una aplicación móvil.** El equipo está trabajando en mejorar la funcionalidad de búsqueda de la libreta de direcciones. El agente sugiere que se realice una búsqueda por parte del número telefónico, teniendo en cuenta cualquier espacio presente en el número, y que se cree un servicio de búsqueda separado. Se sabe, a partir de las solicitudes de soporte, que los usuarios a menudo copian el número con espacios, lo que hace que no puedan encontrar la información del contacto. Este problema puede resolverse corrigiendo el manejo de los espacios en los resultados de búsqueda. Para solucionar el problema con un servicio separado, es necesario determinar qué falta en la funcionalidad de búsqueda existente (por ejemplo, en qué punto el número de contactos se vuelve demasiado grande para que el sistema actual pueda manejarlo).

**Cómo tener en cuenta los beneficios de los esfuerzos del equipo.** Si eliminar las duplicaciones permite realizar cambios en la regla en un solo lugar la próxima vez, entonces el usuario puede no darse cuenta de cualquier diferencia hoy en día. La base para tales ajustes se basa en el historial de discrepancias y correcciones repetidas. Evalúa [cuántos cambios futuros serán necesarios para que el refactoring sea valioso](#agent-growth-lab).

!!! result-check "Cómo comprobar el resultado"
    Supongamos que el agente encontró una violación de las reglas obligatorias del proyecto en el código, y sugirió que la biblioteca que se utiliza actualmente debía ser reemplazada. Explica por qué no es posible seguir esas reglas utilizando la biblioteca actual. Un problema confirmado no justifica necesariamente toda la solución propuesta.

## ¿Qué requisitos de publicación hay que cumplir aunque se agote el plazo? {#agent-quality-gates}

!!! principle "Principio de ingeniería"
    El tiempo promedio de respuesta, o el porcentaje de operaciones exitosas, puede parecer bueno cuando solo hay una violación grave. **Se deben verificar por separado las restricciones obligatorias. Ganar en un criterio no compensa la violación de otra condición obligatoria.**

Para un proyecto específico, enumere las violaciones que impiden que se produzca su liberación. Indica quién toma las decisiones cuando los riesgos relacionados con los datos son insuficientes. La lista puede incluir aspectos como la integridad de los datos, el control de acceso, la confidencialidad, la exactitud de los cálculos, los requisitos de seguridad obligatorios y la compatibilidad con los clientes existentes.

**El servicio genera informes de cálculo para varios departamentos.** Cada destinatario solo debe ver el informe de su propio departamento, y el archivo completado debe ser entregado en no más de cinco segundos. Después de la optimización, el informe puede generarse en solo un segundo. Sin embargo, hay una fila proveniente de otro departamento en el archivo exportado. Aunque todos los demás archivos estén correctos, esto viola las condiciones de acceso requeridas. La distribución de este archivo defectuoso debe detenerse. Además, verifica cómo el servicio selecciona las filas durante una nueva consulta y cuando se entrega un archivo generado anteriormente.

```{.text .ascii-diagram role="img" aria-label="Informar sobre la aceptación. A muestra las filas de otro departamento en una sola segundo. B muestra el departamento correcto en siete segundos. C muestra solo las filas correctas en cuatro segundos y pasa ambas comprobaciones."}
                   ¿Todas las filas son del departamento correcto?
                                Sí                    No
                       +---------------------+---------------------+
 Hasta 5 s             | C. 4 s              | A. 1 s              |
 inclusive             | Cumple ambos        | Filas ajenas        |
                       +---------------------+---------------------+
 Más de 5 s            | B. 7 s              | No cumple           |
                       | Supera el límite    | ninguno             |
                       +---------------------+---------------------+
```

**Si aún no se han comprobado las condiciones necesarias.** Identifica qué pruebas faltan. Por ejemplo, el conjunto de prueba contiene solo un subgrupo. Con tales datos, es imposible distinguir entre una muestra válida y un resultado propenso a errores. Agrega un segundo subgrupo y determina de antemano qué filas deben incluirse en el archivo. Esto se puede hacer utilizando datos ficticios.

!!! result-check "Cómo comprobar el resultado"
    La versión `C` cumple ambas condiciones en el diagrama. ¿Eso demuestra que cada cantidad se calculó correctamente? Para comprobar la aritmética se necesita un ejemplo independiente con un resultado conocido. Si los cálculos precisos son un requisito de liberación, la aceptación permanece abierta hasta que tenga esa evidencia.

## Cómo limitar el número de iteraciones y detener al agente a tiempo {#agent-iteration-budget}

!!! principle "Principio de ingeniería"
    **Especifica el número máximo de intentos y condiciones separadas para la terminación anticipada del proceso.** En la instrucción "hasta N iteraciones", el número N define el límite superior del número de intentos. Se requieren pruebas de que la tarea ha sido resuelta para su aceptación. Si se cumplen las condiciones desde el primer intento, se pueden omitir los intentos restantes.

**¿Qué cuenta como una iteración?** Cuando mejoras una función, puedes contar una iteración por cada hipótesis que pongas a prueba. El agente propone una causa, hace un cambio acotado, repite las comprobaciones acordadas y compara el resultado con el de la versión anterior. Si ejecuta cinco pruebas sobre ese mismo cambio, las cinco forman parte de una sola iteración. Si el trabajo resulta caro, pon límites también al tiempo y al [coste total de las llamadas al modelo](#agent-context-cost).

**Cómo tomar una decisión después de otra revisión.** Primero, se debe evaluar la versión actual según los criterios acordados, incluyendo la revisión obligatoria. Si no se ha realizado una revisión importante, la preparación del producto sigue sin estar confirmada. En el caso en que solo existen suposiciones sobre los defectos, el siguiente paso podría ser recopilar datos, sin cambiar el código.

```{.text .ascii-diagram role="img" aria-label="Verifica primero las condiciones obligatorias. Cuando estas se cumplan, cierra la tarea original y evalúa cualquier mejora adicional por separado."}
           ¿Se cumplen todos los requisitos obligatorios?
                    /                    \
                  sí                      no
                  |                        |
                  v                        v
        Cerrar la tarea           ¿Queda presupuesto y
        Anotar otras ideas aparte  otro paso verificable?
                                      /         \
                                    sí           no
                                    |             |
                                    v             v
                            Probar el paso   Detener intentos
                            Reevaluar        Dejar la tarea abierta
```

**Cuándo detenerse antes de alcanzar los límites.** Si el agente repite las mismas acciones una y otra vez, o alterna entre opciones que ya han sido probadas, o sugiere debilitar la prueba para asegurar la ejecución exitosa, pide una nueva razón para el próximo intento. Si no existe tal razón, mantén los resultados y decide qué datos o ayuda son necesarios para continuar. Ir más allá de los límites acordados requiere una decisión separada por parte del desarrollador.

**Ejemplo con un límite de cinco iteraciones.** El importador pierde la última línea del archivo. En la primera iteración, el agente corrigió el procesamiento de los archivos que contenían saltos de línea dentro de las comillas. Todavía había errores en el archivo durante las comprobaciones posteriores, sin que se realizara ninguna traducción final de las líneas. En la segunda iteración, el agente solucionó este problema. Tanto las comprobaciones anteriores como las nuevas han sido superadas, y los resultados han sido confirmados durante la revisión. Para reemplazar la biblioteca de importación, se requiere una justificación separada. Los tres intentos restantes pueden ser omitidos.

Si, después de la segunda revisión, el error aún persiste, y el agente sugiere volver a la primera versión con los mismos datos, entonces detenga el ciclo. Guarda el archivo original, las hipótesis probadas, los resultados de cada ejecución, y la última versión, sin más regresiones. Además, indica que el defecto original sigue existiendo.

!!! result-check "Cómo comprobar el resultado"
    Lee el informe final. ¿Puede distinguir entre la función que se adoptó y la operación que se interrumpió debido al defecto conocido? También existe un tercer resultado posible. Su disponibilidad actualmente es desconocida, ya que los controles necesarios no están disponibles. El número de intentos realizados no determina ninguno de estos resultados.

## Cómo definir el criterio de suficiencia en AGENTS.md y en la tarea del agente {#agent-good-enough-rules}

!!! principle "Principio de ingeniería"
    **En las reglas del repositorio, establece el orden en el que se toman las decisiones.** En una tarea específica, especifica los datos, los umbrales y el presupuesto involucrado. Así, la regla de detención se aplicará tanto a las exportaciones como a las búsquedas, así como a las tareas en segundo plano que tengan requisitos diferentes.

Este ejemplo muestra un archivo `AGENTS.md` para un equipo que acepta cambios después de las revisiones independientes.

```markdown
## Cuándo dejar de perfeccionar una funcionalidad

- Antes de editar, identifica el problema, el escenario afectado y cómo probarlo.
- Compara cada intento con la última versión verificada.
  Informa también de las regresiones y las comprobaciones omitidas.
- Cuando se cumplan los criterios, deja de editar y envía el resultado a revisión.
- Si no hay una hipótesis nueva que se pueda comprobar o se agota el presupuesto,
  detente. Indica qué queda sin resolver y qué necesitas para continuar.
- No debilites las comprobaciones para que las pruebas pasen. Si cambian los requisitos,
  acuerda los nuevos criterios con el desarrollador antes de modificar las pruebas.
- Anota las ideas ajenas a la tarea por separado. Indica a quién beneficiarían,
  qué aportarían y cuándo convendría reconsiderarlas.
- La revisión puede acabar sin incidencias. Enumera lo que verificaste.
```

**Ejemplo de instrucciones para un agente:** Cuando se le pide a un agente que acelere la exportación de informes en formato CSV, es necesario incluir los criterios de aceptación y las restricciones en la solicitud.

> Acelera la exportación de 500 filas en el entorno de prueba acordado. Mide primero el nivel de rendimiento base. Ejecuta cinco pruebas antes y después de cada cambio, sin utilizar un informe generado previamente. En cada prueba, la carpeta completa debe estar disponible en cinco segundos después de la solicitud. Repite los controles relacionados con el contenido, los informes de tamaño excesivo y las escrituras interrumpidas. Intenta hasta cuatro iteraciones, una hipótesis a la vez. Después de cada iteración, informa el resultado y el problema no resuelto. Si se agotan las hipótesis o intentos, deja de editar y enumere los requisitos que no se han cumplido. Si todos los requisitos son satisfechos, deténgase y envíe la revisión para su revisión. Excluye otros formatos y procesamiento de fondo de esta tarea.

**Ejemplo de asignación de un revisor agente.** Por favor, especifica la versión que será revisada, y solicita que cualquier obstáculo relacionado con la aceptación se separe de cualquier otro requisito adicional.

> Verifica la función de exportación enviada con respecto a las especificaciones acordadas. Para cada infracción, indica el requisito, la entrada, el resultado esperado y el resultado real. Explica cualquier comprobación que no se pudo ejecutar. Deja el código sin cambios. Si no encuentra ninguna infracción, liste las comprobaciones que se ejecutaron y cierra la revisión.

**Cuándo reabrir la tarea.** Deja por escrito una condición que el equipo pueda observar. Por ejemplo, «Vuelve a estudiar la exportación por lotes si acordamos exportar más de 500 filas o si las mediciones indican que se agota la memoria con un volumen de datos que ya deberíamos admitir». Cuando ocurra, comprueba primero si el problema se sigue reproduciendo. Tanto la carga como la implementación pueden haber cambiado.

!!! result-check "Cómo comprobar el resultado"
    Lee las instrucciones desde la perspectiva del nuevo agente. ¿Es claro cuándo el trabajo puede completarse sin más revisiones? ¿Qué se debe considerar como un intento fallido, y cuándo la decisión debe ser transferida a una persona humana? Si la única instrucción es «hacerlo mejor», empieza teniendo en cuenta los objetivos del usuario. Si el agente sugiere componentes nuevos, [verifique si la complejidad es justificada](#agent-complexity).
