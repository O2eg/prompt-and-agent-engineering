# Cómo crear un harness para el proyecto a partir de los scripts temporales del agente {#agent-harness-growth}

!!! principle "Principio de ingeniería"
    Supongamos que un agente corrige varios errores en tu aplicación. Por cada corrección que realiza, escribe otro script de inicio de sesión, crea datos de prueba y recopila registros de actividad. **Convierte estas acciones recurrentes en herramientas del proyecto. Mantén los criterios de éxito en cada escenario individual.** Cuando el formulario de inicio de sesión cambia, actualiza una sola acción compartida. Los escenarios que lo utilizan pueden seguir probando diferentes permisos de usuario.

El primer script para reproducir un error suele ser útil únicamente para su autor. Incluye la dirección del servidor local, asume que la aplicación ya está abierta, y el resultado debe ser encontrado entre cientos de líneas de salida. En una tarea similar, el desarrollador tiene dos opciones: puede pedirle al agente que configure nuevamente el entorno, o puede mantener la parte del trabajo que ya ha sido replicada y verificada.

En el [entorno de trabajo del agente](#agent-harness), el marco de aplicación para un proyecto específico se está desarrollando gradualmente. Por ejemplo, los desarrolladores de un sistema de edición colaborativa necesitan constantemente a dos usuarios, un documento con permisos específicos, y la capacidad de esperar a que se realice la sincronización. Si estas operaciones están disponibles a través de comandos listos para usar, el agente puede verificar de inmediato, por ejemplo, si el segundo usuario ha visto los cambios más recientes realizados por el autor.

```{.text .ascii-diagram role="img" aria-label="Extraiga las operaciones comunes de los scripts temporales. Cada escenario combina esas operaciones con sus propias expectativas. Una sola orden ejecuta las comprobaciones."}
Scripts de un solo uso
   |
   v
Pasos comunes        Crear documento e invitar a un colaborador
   |
   +--> Caso A       El autor guarda un cambio y el lector lo ve
   +--> Caso B       El autor retira el acceso y se deniega la lectura
   |
   v
Catálogo y ejecutor  Un caso o un conjunto de pruebas
   |
   v
Resumen y archivos generados en esta ejecución
```

!!! analogy "Analogía cotidiana"
    En un taller donde se crean agujeros idénticos, se utiliza un patrón. Esto permite ahorrar tiempo durante el proceso de marcado, pero el diámetro del agujero finalizado todavía debe ser verificado con el dibujo. Si los resultados solo se comparan con el patrón, es fácil pasar por alto cualquier error en el patrón.

## ¿Qué scripts temporales conviene conservar en el repositorio? {#agent-harness-reuse}

**Revisa los scripts después de la comprobación.** Pídele al agente que recopile los scripts temporales que utilizó para verificar el último cambio y que los agrupe según su propósito. Para cada uno de ellos, anota los datos de entrada, la acción a realizar, el resultado esperado y los procedimientos de limpieza. Una respuesta completa, impresa para fines de depuración, generalmente puede permanecer en el registro de investigación. La configuración del perfil de usuario repetida pertenece a un archivo compartido. Si un conjunto específico de datos ayudó a reproducir un error real, guárdalo junto con la prueba de regresión, incluso si descarta el resto de los scripts.

**Separa lo que hace la prueba de lo que se espera que haga.** Un ayudante compartido podría crear un documento y devolver su ID. Una prueba verifica que el autor vea el documento en la lista. Otra prueba verifica que un usuario no relacionado no pueda leerlo. Si el código de configuración calcula los permisos esperados utilizando la lógica del servicio, puede haber errores que afecten tanto la respuesta como los valores esperados. La prueba podría pasar incluso si el usuario no relacionado recibe el documento. En el [ejemplo de línea de comandos](#agent-script-parity), cada prueba especifica su propio resultado esperado y código de salida.

**Proporciona una interfaz clara e intuitiva para las herramientas de línea de comando.** En un proyecto de edición colaborativa de documentos, el equipo podría proporcionar al agente tres formas de manejar las comprobaciones: visualizar la lista, ejecutar uno de los scripts o ejecutar todo el grupo. Los siguientes comandos ilustran este ejemplo. No es necesario ejecutar estos comandos en la carpeta de ejercicios.

```text
python3 -m tools.check list
python3 -m tools.check run sharing.revoke --env local
python3 -m tools.check run --group sharing --env local
```

Para cada escenario del catálogo, indica el error que detecta, los roles y servicios que necesita, los datos que modifica y su tiempo de ejecución habitual. El agente puede seleccionar una comprobación antes de iniciar la aplicación. Se debe proporcionar una forma de ejecutar un escenario para investigar un fallo, así como un grupo de comprobaciones relacionadas para la aceptación. Si los nombres de las pruebas descriptivas y el ejecutor de pruebas estándar son suficientes, se puede omitir un archivo de configuración adicional.

Por ejemplo, para la opción `sharing.revoke`, se puede almacenar un registro similar en el directorio.

| Propiedad de la escena | Lo que necesitas saber antes de ejecutarlo |
| --- | --- |
| Finalidad | Verifica que, después de que se complete la revisión de acceso, el lector ya no pueda obtener el texto del documento. |
| Preparación | Crea un documento bajo el nombre del autor. Concede al segundo usuario permiso de solo lectura. Asegúrate de que puedan ver el texto. |
| Acción | El revisor comenta sobre la resolución del problema. El lector solicita nuevamente el documento. |
| Criterio | Según los términos de servicio del servicio en cuestión, una solicitud repetida conduce a un fracaso, y no se devuelve ningún documento de texto. El autor todavía está leyendo el documento. |
| Limpieza | Elimina el documento creado por el programa. Cierra ambas sesiones de prueba. |

El primer intento de lectura aquí es esencial. Si el agente olvida otorgar el acceso, el segundo pedido también dará como resultado un rechazo. Sin verificar el estado inicial, este escenario confirmará erróneamente que el mecanismo de revisión del acceso funciona correctamente.

**Comprueba qué cambia al pasar a la herramienta común.** Ejecuta las comprobaciones antiguas y las nuevas tanto en una versión que funcione como en otra con un fallo conocido. Verifica que se ejecuten todos los casos originales. [Cómo comparar los escenarios de los scripts antiguos con las pruebas nuevas](#agent-script-inventory)

!!! result-check "Cómo comprobar el resultado"
    Inicia una nueva conversación y pídele al agente que encuentre la prueba necesaria para revocar el acceso. Debe ser capaz de identificar los requisitos previos, seleccionar el escenario del catálogo, ejecutarlo y informar qué datos quedan después. Si el agente escribe otro script de inicio de sesión, verifica si alguien que busque esa tarea puede encontrar el comando correspondiente.

## Harness para API, harness para UI y otras formas de probar el sistema {#agent-harness-interfaces}

!!! principle "Principio de ingeniería"
    Supongamos que el usuario ha cambiado el nombre del proyecto. El servidor ha guardado el nuevo nombre, pero el nombre antiguo sigue apareciendo en la pantalla. **Para cada requisito, selecciona un punto en el que pueda ver el resultado deseado.** La respuesta de la API, los registros en la base de datos y la interfaz de la aplicación responden a preguntas diferentes.

Puede proporcionar a un agente dos conjuntos de herramientas complementarias para las verificaciones automatizadas. Una **API harness** envía solicitudes a través de la interfaz de programación de aplicaciones de un servicio y verifica las respuestas. En este ejemplo, un **UI harness** controla la interfaz gráfica del usuario y verifica lo que el usuario ve después de cada acción.

| Qué comprobar | Qué se debe poner a disposición del agente | Lo que puedes verificar |
| --- | --- | --- |
| Línea de comandos (CLI) | Se ejecuta el programa con los argumentos especificados, se lee la salida y las secuencias de error. | El código de salida y de salida coincide con los requisitos del comando. |
| API de servicio | Pruebas de cuenta, preparación de datos, envío de solicitudes, lectura de respuestas | Código de respuesta, campos obligatorios, rechazo para roles inapropiados |
| Interfaz web | Acciones del navegador, métodos estables para encontrar elementos, registros de las solicitudes y capturas de pantalla en caso de fallos. | El usuario ve los cambios y puede completar la acción correspondiente. |
| Apariencia del diálogo | Configuración del tema, el idioma, el tamaño de la ventana, los datos de prueba y [Comparación con la imagen aprobada](#agent-ui-golden) | En el estado seleccionado, se puede observar cualquier desplazamiento del botón o cualquier corte en la firma. Para verificar las acciones realizadas por el botón, es necesario realizar un paso separado. |
| Aplicación móvil | Gestión del emulador, simulación de fallas en la red, reinicio, registro de las aplicaciones | La versión preliminar sobrevivió al reinicio y se sincronizó cuando se restableció la conexión. |
| Almacenamiento de datos | Base de datos aislada, conjunto de datos reproducibles y comparación de estados. | La migración preservó las conexiones entre los elementos. La reimportación de los datos no generó duplicados. |
| Colas y tareas en segundo plano | Enviar un evento, supervisar su procesamiento, probar al destinatario de la notificación | Se entregó una carta al destinatario correspondiente, con motivo de un evento específico. |

**Dónde guardar el código compartido.** En `tools/api_harness/` puedes agrupar las funciones que preparan usuarios de prueba y gestionan documentos. En `tools/ui_harness/` puedes reunir las acciones de inicio de sesión e interacción con formularios. Supongamos que en cinco escenarios hay que seleccionar a un miembro del proyecto en la misma lista. Extrae esa acción a una función compartida del harness de interfaz. Si el formulario cambia, solo tendrás que actualizar la selección en un lugar. Cada escenario seguirá usando el formulario y comprobando su propio resultado, por ejemplo, si el miembro elegido puede leer o editar un documento.

**Cómo combinar las verificaciones de API y UI.** Supongamos que un usuario cambia el nombre de un proyecto en un editor de diagramas, pero el nombre antiguo vuelve a aparecer después de actualizar la página. El agente puede crear un proyecto de prueba a través de la API. Es necesario que el agente cambie el nombre del proyecto a través del formulario del navegador, ya que esa es la acción que se está probando. El agente debe comparar la solicitud enviada por el navegador, la respuesta del servicio, el valor leído desde el servicio y el nombre que se muestra en la pantalla.

Para [revisiones visuales](#agent-ui-review), mantén una acción separada llamada «harness». Esta acción abre un formulario con un nombre ya ocupado, y espera a que ocurra algún error. Así, diferentes agentes pueden obtener imágenes del estado deseado en ambos temas, sin tener que configurar los datos manualmente.

```{.text .ascii-diagram role="img" aria-label="Para un proyecto de cambio de nombre, compara el texto ingresado, el cuerpo de la solicitud, la respuesta del servicio y la lectura posterior. Descubra dónde desaparece el nuevo nombre."}
Campo            “Alpha” -> “Beta”
      |
Solicitud web    ¿Nombre anterior?    -> Revisar el formulario
      |
Respuesta        ¿Rechazo del servicio?  -> Revisar la causa
      |
Nueva lectura    ¿Se lee “Beta”?
      |
      +-- sí, se ve “Alpha”           -> Revisar el estado de la UI
      +-- no                          -> Revisar almacenamiento y caché
```

Si hay un retraso en el resultado, determina un límite de tiempo aceptable de antemano. En el caso de exportaciones de fondo, el script espera el estado final de la tarea, basándose en su identificador. Guarda la última respuesta disponible cuando se excede el límite. Un retraso fijo puede ralentizar las ejecuciones rápidas, y también puede interrumpir las ejecuciones lentas antes de la fecha límite.

**Atrapar notificaciones duplicadas.** Supongamos que se requiere que exactamente un mensaje llegue a un destinatario específico dentro de diez segundos después de un evento. El primer mensaje llega en dos segundos. Si la comprobación se detiene ahí, se pasa por alto un mensaje duplicado que llega cinco segundos después. Espera hasta que termine el intervalo completo, luego consulta el registro de entrega para los mensajes relacionados con ese evento durante esos diez segundos. Verifica el número de mensajes y el destinatario. Utiliza el ID del evento para excluir los mensajes provenientes de ejecuciones paralelas. Esta prueba no nos dice nada sobre las entregas que ocurrieron después de ese intervalo de diez segundos.

**Aislamiento de datos.** Asignar un identificador único a cada ejecución. Registrar qué objetos fueron creados por esa ejecución. Cuando el proceso se completa, solo deben eliminarse aquellos objetos que resultaron de comprobaciones fallidas. Si el servicio de pruebas no está disponible o si la función no puede ser preparada, indicar que la comprobación está bloqueada. Esto difiere tanto de las ejecuciones exitosas como de los defectos del programa confirmados.

!!! result-check "Cómo comprobar el resultado"
    En el caso de un cambio de nombre fallido, analiza la solicitud que envió el navegador. Si el nombre antiguo ya está presente en esa solicitud, empieza a investigar desde el cliente. Si tanto la solicitud como una lectura nueva muestran el nuevo nombre, pero la pantalla sigue mostrando el nombre antiguo, examina el estado de la interfaz del usuario y el orden en el que el cliente maneja las respuestas.

## Cómo medir el ahorro de tokens que aporta un harness {#agent-harness-cost}

!!! principle "Principio de ingeniería"
    Invocar un comando ya preparado puede consumir muy pocos tokens y, sin embargo, leer su salida puede costar más que volver a escribir el script. **Compara el coste de completar la tarea hasta su aceptación, incluido el de crear las herramientas, leer los registros y repetir los intentos.** Para saber si hay un ahorro real, las comprobaciones deben ofrecer una calidad comparable.

En vez de devolver el registro completo del navegador, el comando puede indicar el nombre del escenario, el primer paso en el que el resultado difiere del esperado y las rutas a los archivos con los detalles. Por ejemplo, si falla un cambio de nombre, el agente podría recibir este resumen.

```text
FAIL project.rename / run-42
Paso: volver a abrir el proyecto
API: «Beta»    Pantalla: «Alpha»
artifacts/run-42/  request.json  response.json  screen.png
```

El agente comienza con un breve resumen de los resultados, y solo abre los materiales que son necesarios. Si todos los registros completos todavía están incluidos en la solicitud dirigida al modelo, entonces el resumen abreviado no será de mucha utilidad.

Compara [las mismas tareas en sesiones iniciales, sin ningún registro de intentos anteriores](#agent-workflow-eval). Suma los tokens de entrada y salida para cada llamada, hasta que el equipo acepte el resultado o deje de trabajar. Incluye los intentos y los resultados enviados al modelo.

Supón que crear las operaciones reutilizables cuesta 2400 tokens. Con un script de un solo uso, cada tarea consume 1400 tokens. Con el escenario reutilizable, consume 600. Al completar tres tareas, los dos métodos han costado lo mismo. Para cuatro tareas, los scripts consumen 4 × 1400 = 5600 tokens. Con el escenario reutilizable, incluida la preparación, el consumo es de 2400 + 4 × 600 = 4800 tokens. Ahorras 800 tokens. En tu proyecto, suma al [coste total](#agent-context-cost) el mantenimiento, por ejemplo, actualizar el paso de inicio de sesión cuando cambia el formulario.

!!! result-check "Cómo comprobar el resultado"
    Proporciona al agente el mismo conjunto de tareas, pero bajo dos condiciones: con scripts simples, y con comandos de proyecto escritos de antemano. Compara el porcentaje de soluciones que pasaron el proceso de aceptación, así como el total de tokens consumidos en todos los intentos, incluyendo aquellos que no tuvieron éxito. Considera los costes incurridos en la creación y mantenimiento del «harness» una vez solamente. Asegúrate de que las comprobaciones sigan detectando los defectos conocidos.

Un equipo pequeño puede guardar los tokens, pero todavía se necesita media hora para reconstruir el entorno. A continuación, discutiremos [cómo acelerar el proceso desde la edición hasta la prueba en preproducción](#agent-feedback-cycle). Luego, analizaremos [qué diferencia existe entre una ejecución exitosa de una prueba y una prueba de aceptación exitosa](#agent-acceptance).
