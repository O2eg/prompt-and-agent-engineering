# Desarrollo basado en especificaciones {#agent-spec}

!!! principle "Principio de ingeniería"
    Pide a dos desarrolladores que «importen los datos». Si el archivo contiene una sola fila incorrecta, uno podría rechazarlo entero y el otro importar todas las filas válidas. **Antes de implementar el cambio, acuerda con el equipo qué debe ver el usuario en los casos límite.** Así, el agente que implementa el cambio y quien lo revisa de forma independiente pueden contrastar el resultado con los mismos criterios.

En el *desarrollo basado en especificaciones* (SDD), el equipo mantiene una descripción escrita de los requisitos, junto con el código correspondiente. Un agente que inicia una nueva conversación puede leer lo que el equipo ha acordado, incluso si la discusión tuvo lugar en otro cliente. [GitHub Spec Kit](https://github.com/github/spec-kit) es una forma de organizar este flujo de trabajo.

**¿Qué se incluye en una especificación técnica?** Empieza indicando quién va a utilizar la función y qué podrían lograr. Especifica las entradas, los resultados esperados, los errores y las restricciones. Indica qué no está dentro del alcance del trabajo. Por ejemplo, se podría implementar la importación de archivos individuales antes de agregar la importación automática de todos los archivos en un directorio.

Un requisito funcional define lo que el sistema debe hacer. En el caso de una importación que valida todo el archivo, se podría especificar: «Si incluso una sola fila es inválida, la base de datos no debe contener ningún registro nuevo». Un requisito no funcional, por otro lado, define una propiedad medible. Para definir una importación rápida, se deben especificar el tamaño del archivo, el entorno, las medidas y los límites de tiempo. Por ejemplo, en un entorno de prueba acordado, la importación de un archivo con 50 000 filas debe tomar como máximo 30 segundos desde la primera lectura hasta la confirmación del proceso de commit de la base de datos. Estos números ilustran cómo hacer que el acuerdo sea testable.

## Una especificación breve para la búsqueda de pedidos {#agent-spec-example}

En el ejercicio [orders.py](#agent-order-example), el operador necesita consultar el estado de un pedido en la tienda seleccionada. Esto es lo que podrías escribir en `md_specs/order-status.md`. El operador tiene acceso a ambas tiendas. Dentro de cada tienda, el número de pedido normalizado es único.

| Regla | Ejemplo de aceptación |
| --- | --- |
| Buscar por tienda y número de pedido | Para A-17, el programa muestra «Listo para recoger» en Depot y «Enviado» en Passage. En ambos casos, el código de salida es 0. |
| Ignorar las diferencias entre mayúsculas y minúsculas y los espacios al principio y al final del número | La entrada `" a-17 "` coincide con A-17. La entrada `b-04` coincide con el número guardado `" B-04 "`. |
| Limitar la búsqueda a la tienda seleccionada | Solo Depot tiene el pedido B-04. Al buscarlo en Passage, el programa debe mostrar «Pedido no encontrado» y terminar con el código 1. |
| Dejar intactos los registros de pedidos | Tanto si se encuentra el pedido como si no, el contenido de la lista debe coincidir con la copia anterior a la consulta. |

**Lo que debe quedar a la discreción del autor.** La condición «considerando la tienda y el número» seguirá aplicándose cuando se cambie de una búsqueda basada en listas a una búsqueda basada en índices. Si no hay restricciones sobre cómo se almacenan los datos en las especificaciones, entonces la prueba de aceptación debería funcionar con ambas implementaciones.

Si se importan dos números a una sola «tienda», y estos dos números coinciden después de eliminar los espacios y convertir los caracteres a mayúsculas/minúsculas, entonces se violará la condición de unicidad original. Las reglas para resolver tales conflictos deben ser acordadas con el propietario de los datos. La elección del primer número en la lista será una decisión tomada por el desarrollador.

!!! analogy "Analogía cotidiana"
    Imagina que está ordenando un armario. El abrigo largo debe poder colgar libremente, sin tocar el suelo. Durante el proceso de aceptación, basta con colgar el abrigo y comprobar el espacio entre los abrigos. La forma de fijar la barra será decidida por el carpintero.

!!! result-check "Cómo comprobar el resultado"
    Pídele a un colega que prediga los resultados basándose en las especificaciones. Para asegurarse de que no haya cambios en los datos, no basta con recalcular los registros. Además, compara el contenido de los mismos. [Comprobación de integridad de los datos](#agent-acceptance-evidence) · [Dónde almacenar las especificaciones y los resultados](#agent-project-records)

## Cómo dividir una especificación en pasos verificables {#agent-spec-to-change}

!!! principle "Principio de ingeniería"
    Si todos los requisitos solo se verifican después de que la desarrollo esté completado, existe el riesgo de una comprensión incorrecta de los requisitos. Esto puede afectar el comportamiento del formulario de entrada, el código del servicio y los procesos de prueba. **Divide el trabajo en resultados, cada uno de los cuales puede ser evaluado por separado.** Para cada resultado, determina de antemano qué entradas son necesarias y cómo se pueden comprender las consecuencias de esas acciones.

Una pequeña unidad de funcionalidad que se puede comprobar por separado se llama **incremento funcional**. En un importador de CSV, el primer incremento podría ser una vista previa. El usuario elige un archivo y ve las columnas que ha reconocido el importador y algunas filas de datos. Antes de guardar nada en la base de datos, ya puede comprobar si el importador ha interpretado bien la codificación y los separadores.

El segundo incremento añade una acción de guardado a la vista de importación. Prueba tanto un archivo válido como uno con un error en la última línea. En cada caso, especifica el estado esperado de la base de datos y el mensaje que el usuario debe ver. Una vez que la función esté implementada, vincula las pruebas y los resultados de la revisión actual del código.

Veamos dos de las cuatro reglas de la [especificación de búsqueda de pedidos](#agent-spec-example). Ambas tiendas tienen un pedido con el número A-17. Primero, compara la respuesta del programa con el estado del pedido en la tienda seleccionada. Después, compara el contenido de todos los registros antes y después de la consulta. El programa podría devolver el estado correcto y aun así modificar un registro. Contar los registros no revelaría ese cambio.

**Si los requisitos cambian.** Supongamos que el equipo decide mantener las filas válidas, incluso cuando otras filas no pasen la validación. Utiliza el mismo archivo de entrada para ilustrar tanto el comportamiento antiguo como el nuevo. Acuerden cuándo cambiar y actualizar las especificaciones, las pruebas, las instrucciones del formulario de carga y la documentación de importación. Expliquen cómo reenviar las filas corregidas, sin crear duplicados. Hasta que el equipo decida, pidan al agente que registre las preguntas pendientes y trabajen únicamente en las tareas que no dependen de la respuesta.

!!! result-check "Cómo comprobar el resultado"
    Selecciona uno de los requisitos modificados. Sigue el camino desde el ejemplo que se encuentra en las especificaciones hasta el orden de prueba, y luego hasta el resultado que esa versión del código debe producir. Verifica si hay alguna prueba que aún esté esperando que se implemente el comportamiento anterior.

## Cuándo pedir un plan antes de modificar el código {#agent-research-plan}

!!! principle "Principio de ingeniería"
    Si la función deseada no está disponible en la ventana de la aplicación, verifica si el servidor la admite. Por ejemplo, averigua si el servidor puede informar sobre el progreso del proceso de importación. **Pídele al agente que investigue primero la ruta de datos actual y enumere todas las operaciones disponibles.** Esto ayuda a identificar las implementaciones disponibles antes de crear una copia de ellas.

Imagina que el editor debe mostrar el progreso de una importación. El agente propone crear una tabla de tareas y una API. El programador de tareas ya registra cuántas filas ha procesado. Antes de decidir, comprueba si puedes asociar ese registro a la importación en curso y si el contador se actualiza con suficiente frecuencia.

> Estudia el código sin realizar ningún cambio. Observa cómo se ejecuta la importación, desde la forma hasta la tarea en segundo plano. Determina quién almacena el progreso y quién ya lo ha leído. Proporciona referencias a las funciones, enumere los datos que faltan, y proponga un plan mínimo con verificaciones para cada paso. Indica por separado qué conclusiones se basan actualmente en suposiciones.

Guarda el plan acordado junto a los requisitos de la especificación. Si el plan cambia tras la primera revisión, indica qué observaciones permitieron descartar los pasos anteriores. Para [un error que puedas reproducir en local](#agent-first-run) puede bastar una sola prueba. Para tareas largas, resulta útil contar con una [guía del repositorio](#agent-session-warmup) y un [ejemplo de plan de ejecución](https://developers.openai.com/cookbook/articles/codex_exec_plans).

!!! result-check "Cómo comprobar el resultado"
    Abre el controlador especificado por el agente. Asegúrate de que este devuelva el progreso de una tarea específica, y no todo el orden de tareas. Si no es posible verificar esto en el entorno actual, agrega el método de inicio necesario en el [entorno de trabajo del proyecto](#agent-harness).

## Cómo revisar el planteamiento de una tarea antes de implementarla {#agent-spec-challenge data-edition-fallback="agent-research-plan"}

!!! principle "Principio de ingeniería"
    Al decirle al agente «Carga todos los registros en memoria y ordénalos», ya has elegido la implementación. **Explica por separado qué necesita el usuario y cómo propones conseguirlo. Pide al agente que compruebe el supuesto más dudoso con las restricciones reales del proyecto.** El agente puede seguir tu instrucción al pie de la letra y producir una función que el usuario no pueda utilizar.

**Cuándo solicitar objeciones.** Un análisis crítico es especialmente útil cuando la tarea requiere cambiar la estructura general de los datos, agregar nuevos servicios, procesar todos los datos de una sola vez, o copiar una función de un módulo vecino. En el caso de modificaciones locales por razones conocidas, es suficiente verificar si la solución elimina esas razones.

**Cómo responder a una objeción.** Por mucho que insistas en «ordenar en memoria» y el agente acabe dándote la razón, el proceso sigue teniendo la misma memoria disponible. Antes de incluir ese método en la especificación, [comprueba qué ha cambiado en los cálculos](#agent-design-decision). Tal vez sepas que ha aumentado el límite de memoria y el agente haya consultado la configuración del entorno anterior.

**Cómo evaluar el argumento de un agente**

1. Formula los resultados observados de manera independiente de los detalles de implementación. Mantén cualquier restricción necesaria, como la posibilidad de trabajar sin conexión a red. Pregunta al autor sobre los requisitos que llevaron a la elección del método de implementación.
2. Indica un caso específico en el que la solución viola una de las restricciones. Separa los hechos conocidos, las estimaciones y las cantidades desconocidas. Si el valor desconocido es crítico, empieza midiéndolo.
3. Compara las opciones propuestas basándose en el mismo conjunto de datos. Si la opción más sencilla logra el objetivo con menos costes, note en qué condiciones se vuelve inadecuada. Si los requisitos no son compatibles entre sí, entonces depende de la persona responsable del producto decidir qué opción debe cambiarse.

**Ejemplo de un servicio de exportación de datos.** El usuario quiere que los eventos más recientes aparezcan primero en el archivo de exportación. La propuesta original del desarrollador era ordenar los registros en la memoria del proceso de exportación. Supongamos que el conjunto de datos más grande requiere almacenar dos millones de registros, cada uno de 400 bytes, en la memoria al mismo tiempo. Eso equivale a 800 millones de bytes, aproximadamente 763 MiB (un MiB es 1,048,576 bytes). El límite de memoria es de 512 MiB. Los registros solos superan ese límite, sin contar el uso de la propia memoria de la aplicación.

Aquí hay un ejemplo de **qué preguntarle al agente antes de la primera edición del texto**.

> El objetivo es exportar todos los eventos para el período seleccionado, desde el más reciente hasta el más antiguo. Sugiero ordenar los datos durante el proceso de exportación. Verifica el código y la configuración para asegurarse de que los datos puedan almacenarse en la memoria. Muestra cómo se utiliza el mismo orden en la pantalla de historia. Compara mi enfoque con el enfoque que utiliza datos ya ordenados por partes. Indica la fuente de los números y cómo verificar el resultado del proceso. Si no se encuentran conflictos, anota esa información. No cambies el código aún.

Supongamos que la solicitud para mostrar el historial ya está ordenando los eventos en el lado de la base de datos. Sin embargo, solo devuelve las primeras 100 filas de eventos. Para la exportación, se puede reutilizar la regla de ordenación. Si copias la solicitud junto con las restricciones, solo los primeros 100 eventos se incluirán en el archivo. Además, especifica el orden en caso de que haya dos eventos con la misma hora. Por ejemplo, la ordenación puede basarse en el número único de cada evento dentro de un segundo.

**Ejemplo de una regla para el archivo `AGENTS.md`** (el archivo que contiene las instrucciones para el agente en el repositorio).

```markdown
Si el enfoque propuesto incumple una restricción del proyecto, señala el
conflicto antes de implementarlo. Identifica el requisito y el código o la
configuración afectados. Muestra un ejemplo que revele el problema. Propón
una alternativa más sencilla y una forma de probarla. Consulta al desarrollador
antes de cambiar los requisitos. Si no está claro que tengas permiso para
borrar o sobrescribir datos, detén esa operación y pide una aclaración.
```

!!! result-check "Cómo comprobar el resultado"
    Verifica los dos riesgos por separado. En el evento número 101, incluyendo aquellos que ocurrieron en la misma hora, compara la composición y el orden de las exportaciones con los resultados esperados. Para un conjunto más grande de mediciones, medie el uso máximo de memoria durante todo el proceso, dentro del límite de 512 MB. Incluso si la base de datos devuelve solo una fila a la vez, la biblioteca de exportación puede aun así almacenar todo el archivo antes de enviarlo.
