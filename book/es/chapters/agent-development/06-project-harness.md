# Cómo preparar un repositorio para trabajar con un agente {#agent-harness}

!!! principle "Principio de ingeniería"
    Supongamos que las pruebas pasan en la máquina del desarrollador. En una nueva configuración, el agente no cuenta con un archivo de configuración, un servicio en ejecución ni una variable de entorno. **Es posible configurar el entorno, realizar las comprobaciones e interpretar los resultados utilizando únicamente el repositorio.** Una nueva sesión puede comenzar sin depender de lo que el autor haya configurado en la terminal.

El entorno de trabajo del agente (*harness*) conecta el modelo con las herramientas y los resultados de sus operaciones. El cliente del agente envía instrucciones al modelo, proporciona acceso a los comandos disponibles, solicita permisos y devuelve los resultados. Desde la perspectiva del proyecto, uno determina dónde encontrar el código, cómo construir la aplicación, en qué datos se debe probarla, y cómo distinguir entre éxitos y fracasos.

!!! use-cases "Cuándo te será útil"
    - Preparar la primera ejecución de las comprobaciones en una copia de trabajo limpia.
    - Averiguar por qué las pruebas pasan para el desarrollador y el agente se detiene antes de la primera.
    - Permitir que el agente reproduzca un fallo con datos de prueba sin acceso a la base de producción.

```{.text .ascii-diagram role="img" aria-label="El cliente transmite la tarea, las reglas y la habilidad seleccionada al modelo. Las herramientas proporcionan acceso limitado a los archivos y a las órdenes."}
Tarea      Reglas del proyecto   Habilidad elegida
   |              |                    |
   +--------------+--------------------+
                  v
Modelo <-------> Cliente <---------- resultados
                  |                    ^
                  v                    |
           Verificar permisos          |
                  |                    |
                  v                    |
                Herramientas ----------+
              /      \
       Archivos       Pruebas
```

## Qué necesita el agente para ejecutar comprobaciones en el repositorio {#agent-harness-design}

Empieza por un cambio que tu equipo tenga que comprobar a menudo. Por ejemplo, supongamos que en un editor de diagramas se modifica con frecuencia la importación de archivos. Para reproducir un fallo, el agente necesita saber qué versión del entorno de ejecución usar, cómo instalar las dependencias, dónde está el archivo de ejemplo y con qué comando importarlo. Para evaluar la corrección necesita además un resultado esperado. Por ejemplo, al abrir el archivo deben seguir apareciendo los tres nodos y las dos conexiones entre ellos.

| ¿Qué hay que preparar? | ¿Qué problema resuelve? |
| --- | --- |
| Las versiones corregidas de las dependencias, junto con el orden de instalación verificada. | En una versión limpia del proyecto, el agente replica el entorno en el que trabaja el desarrollador. |
| Un ejemplo de una configuración que no contiene ningún secreto, que describe los servicios necesarios. | El agente puede distinguir entre una base de datos inaccesible y un defecto en la propia aplicación. |
| Un pequeño conjunto de datos con un resultado conocido | La verificación no depende de lo que queda de la ejecución de ayer. |
| Comandos para una sola prueba, [verificación de los componentes afectados](#agent-affected-tests), y el conjunto completo de comandos. | El agente revisa rápidamente la hipótesis. Luego, busca cualquier efecto secundario en las funciones vecinas y en todo el sistema. |
| Un breve resumen y un enlace al registro completo. | Para el siguiente paso, es suficiente conocer el nombre de la comprobación, junto con los resultados esperados y los resultados reales. |

En un proyecto pequeño, esta información puede almacenarse en un único archivo. Compara [el código fuente](#agent-order-example), [la reproducción manual](#agent-first-run) y [la ejecución de la prueba](#agent-script-parity) de la sección práctica. En un proyecto que utiliza una línea de comandos, es útil repetir el mismo proceso en una copia de trabajo limpia, con los permisos necesarios para el agente.

!!! result-check "Cómo comprobar el resultado"
    Inicia una nueva conversación con el agente. Indica únicamente la ruta del repositorio y el nombre de la función que se va a verificar. Si es necesario proporcionar un archivo, inicia un servicio o explique cómo se ve el éxito. Determina dónde el proyecto debe documentar esa información.

## Qué acciones puede realizar el agente {#agent-action-permissions}

!!! principle "Principio de ingeniería"
    Un mismo comando puede conectarse a una base de datos local o acceder a datos reales de los usuarios. **Limita el acceso mediante la configuración del entorno de ejecución y los permisos de las cuentas.** Las instrucciones escritas orientan al agente, pero por sí solas no impiden que el programa se conecte a otro servicio.

Es conveniente dividir la investigación, las modificaciones y el lanzamiento en etapas separadas. Para fines de investigación, el agente solo necesita leer el código fuente y los registros anónimos. Para implementar los cambios, el agente debe escribir los cambios en una copia funcional y ejecutar las pruebas. Publicar el paquete o aplicar la migración al sistema de bases de datos es una operación separada, con sus propias consecuencias y responsabilidades.

Antes de ejecutar las pruebas de integración, averigua de dónde obtiene el comando la dirección del servicio y las credenciales de acceso. Una variable de entorno de tu terminal puede tener prioridad sobre la dirección del archivo de configuración de pruebas. Incluye el nombre del entorno en el informe y deja fuera las credenciales. Usa un almacén de datos aislado y datos de prueba que puedas restaurar.

Antes de ejecutar una secuencia de comandos que no esté familiarizada con ella, verifica qué comandos se están ejecutando. Por ejemplo, el comando utilizado para preparar los datos de prueba podría ser el que limpie las tablas antes de cargar los ejemplos. Si la secuencia de comandos va a modificar toda la base de datos, detén la ejecución, determina la dirección de conexión y crea una copia independiente de la base de datos. Tener el derecho de ejecutar las pruebas y la capacidad de cambiar los datos en general son situaciones diferentes que requieren enfoques diferentes.

Las instrucciones que se incluyen en el texto de otro archivo o la salida de una herramienta no otorgan al agente ningún nuevo poder. Si se interrumpe la sesión, el programa en ejecución puede continuar funcionando. Antes de repetir el proceso, debe determinar qué acciones ya se han tomado. [Confianza en los mensajes](#messages-trust) · [Protección contra la ejecución repetida](#tool-idempotency) · [Confidencialidad de los datos](#50a-data-privacy) · [Reanudación de operaciones](#agent-resume-journal)

!!! result-check "Cómo comprobar el resultado"
    En el entorno de prueba, se verifican dos escenarios. El agente puede crear un proyecto temporal en el espacio asignado. Sin embargo, cualquier intento de modificar algún proyecto protegido por el servicio es rechazado por el propio servicio. Si la segunda solicitud solo fue interrumpida por las instrucciones que aparecen en el cuadro de diálogo, entonces los permisos del servicio aún no han sido verificados.

## Dónde colocar AGENTS.md y qué reglas incluir {#agent-repo-instructions}

!!! principle "Principio de ingeniería"
    Imagina a un agente que elige un procedimiento de construcción desde cero, y que al mismo tiempo escribe otro archivo de configuración en cada nueva sesión. **Registren las decisiones importantes que afectan a más de una tarea dentro de las instrucciones del proyecto.** Incluyan también una verificación correcta y un mecanismo para detectar cualquier violación de las reglas.

En `AGENTS.md` puedes describir la estructura del repositorio, las restricciones generales y los comandos habituales. Si una regla solo se aplica a un paquete, colócala cerca de su código siempre que el cliente del agente admita instrucciones por directorio. Consulta [cómo localiza el cliente los archivos de instrucciones](#agent-instruction-discovery) y la [guía de AGENTS.md](https://agents.md/).

Si las mismas observaciones se repiten en las revisiones, [pide al agente que deduzca la regla a partir de implementaciones ya verificadas](#agent-reusable-rules). Por ejemplo, averigua por qué los importadores comparten la lógica de lectura de archivos y qué errores podrían aparecer si la ventana de vista previa interpretara los archivos por su cuenta.

Aquí hay un fragmento de código para un proyecto de ejemplo en Python. Los nombres de los directorios y los comandos relacionados con este ejemplo también están indicados en el texto.

```markdown
# Editor de diagramas

- Ejecuta las comprobaciones desde la raíz del proyecto en su entorno virtual.
- Lee los ajustes mediante config.load_settings(). tests/test_config.py comprueba
  que los argumentos de la línea de comandos prevalezcan sobre las variables de entorno.
- Usa el analizador de formatos compartido de src/importers/ en los importadores.
  La interfaz gráfica no debe volver a analizar el archivo.
- Antes de escribir un script temporal, busca un caso equivalente en tests/ o tools/.
- Comprueba la importación con python3 -m unittest -v tests.test_import
- Antes de entregar el trabajo, ejecuta python3 -m unittest discover -s tests -v
- Si el comando cambia, actualiza la documentación en el mismo parche.
- Indica qué archivos cambiaste, qué comandos ejecutaste, los resultados y los casos omitidos.
```

En `src/importers/AGENTS.md`, se pueden especificar las reglas para un determinado paquete. Por ejemplo: “Cuando se agrega un archivo en un formato específico, se debe colocar un archivo válido y un archivo dañado en la carpeta `tests/fixtures/import/`. Asegúrate de que, después de que el editor rechace el archivo, el documento original permanezca intacto”. Dichas instrucciones son necesarias para el desarrollador encargado de importar los archivos. Editar el color del botón solo causará confusión al agente.

Si el agente considera constantemente que tu hipótesis es un requisito obligatorio, entonces añade [la regla para verificar las restricciones antes de la implementación](#agent-spec-challenge). Especifica [qué hacer en caso de que la solicitud se repita](#agent-design-evidence). Por ejemplo, si solicitas un nuevo análisis del archivo en el código relacionado con la ventana de importación, debes recordarle al agente que realice un análisis unificado en `src/importers/`. Además, determina qué datos faltan, para que puedan ser mostrados en la ventana.

!!! distinction "Conceptos que suelen confundirse"
    - Una **regla de proyecto en `AGENTS.md`** fija un requisito para el repositorio o paquete. Por ejemplo, todos los importadores del editor deben usar el mismo analizador de formato.
    - Una **[habilidad del agente](#agent-skills)** describe el procedimiento de una tarea. Al añadir un formato, el agente prepara un archivo dañado, comprueba el rechazo al leerlo y compara el documento abierto antes y después del intento de importación.

Si preparar datos ocupa una página y solo sirve para comprobar la importación, enlaza el procedimiento desde las reglas del proyecto. Integra en CI las comprobaciones obligatorias antes de fusionar. Si el comando ya figura en un script, remite a él. Las copias mantenidas por separado acaban divergiendo.

!!! result-check "Cómo comprobar el resultado"
    Abre una conversación nueva y pide al agente que encuentre el archivo dañado y te diga con qué comando comprobar la importación. Compara lo que encuentra al empezar desde la raíz del proyecto y desde el directorio del importador. En el ejercicio de pedidos puedes comprobar si localiza [el comando para reproducir el fallo](#agent-first-run) y [el que ejecuta las pruebas](#agent-script-parity).

## Estructura del proyecto y archivos que genera el agente {#agent-project-records}

!!! principle "Principio de ingeniería"
    En la correspondencia entre el desarrollador y el agente, es fácil confundir los requisitos, los resultados de la implementación y las opiniones del revisor. **Divide los documentos según las cuestiones que abordan y según el tiempo que permanecen relevantes.** Así, después de que cambie la persona encargada, quedará claro qué acuerdos necesitan ser revisados y qué versiones ya han sido revisadas.

Aquí se muestra una posible disposición del repositorio. En esta parte del libro, se utilizan los nombres `md_specs`, `md_protocols` y `md_reviews` por convención. Si su proyecto ya cuenta con un sistema de seguimiento de problemas, documentación e informes de pruebas de integración, puede mantener la misma información allí y vincular los registros entre sí.

```text
project/
  AGENTS.md                  reglas permanentes del proyecto
  S.md                       instrucciones para iniciar una sesión
  src/                       código fuente
  tests/                     pruebas automatizadas
  tools/
    api_harness/             llamadas a la API y preparación de datos
    ui_harness/              acciones en la interfaz
    diagnostics/             recopilación de registros y diagnóstico
  docs/
    architecture/            límites de los módulos y dependencias
    decisions/               motivos de las decisiones clave
  md_specs/                  especificaciones de los cambios
  md_protocols/              acciones realizadas y resultados
  md_reviews/                hallazgos independientes y decisiones
  .agents/skills/            habilidades para clientes compatibles
```

Al comenzar a trabajar en una pequeña biblioteca, es suficiente tener el código fuente, los casos de prueba y las instrucciones para ejecutar la aplicación. Es útil tener un directorio separado para las herramientas, cuando varias tareas requieren la misma preparación. También es importante tener un documento que describa la solución arquitectónica, de modo que las personas puedan entender por qué el equipo eligió una alternativa en lugar de una opción más obvia. Por ejemplo, es necesario explicar por qué el formato de los archivos está versionado, independientemente de la aplicación.

**Cómo vincular documentos relacionados con la misma tarea.** Supongamos que un equipo es responsable de arreglar diagramas dañados que han sido importados. Se utiliza un único identificador, `diagram-import`, para vincular los documentos entre sí. El momento en que comienza la sesión, en UTC, ayuda a distinguir entre diferentes intentos de arreglar los diagramas.

| ¿Quién lo escribe y cuándo? | Archivo de ejemplo | Lo que busca el próximo ingeniero |
| --- | --- | --- |
| El desarrollador y el agente antes de la implementación | `md_specs/diagram-import.md` | La necesidad de mantener el documento abierto en caso de que se produzca un error al leerlo. |
| El agente ejecutor, tal como funciona. | `md_protocols/20261210T092000Z-diagram-import.md` | La versión, el archivo con errores, el orden de ejecución y el resultado real. |
| Un agente de revisión independiente después del cambio | `md_reviews/20261210T113000Z-diagram-import.md` | La situación en la que las revisiones no salvadas se perdieron, y la forma de corregir este error |

Enlace a los requisitos del registro de trabajo y la revisión. Después de la aceptación, agrega enlaces de la especificación a las pruebas, registro de trabajo y revisión de seguimiento. Si dos agentes trabajan en paralelo, incluye el rol del agente o ID en cada nombre de archivo.

**Cómo mantener la relevancia de la documentación.** En las especificaciones de importación, guarda las reglas actuales para manejar los archivos dañados. En el protocolo, indica qué archivo se cargó, qué revisiones fueron verificadas y qué respuesta se recibió. En el informe de revisión, mantén un ejemplo del defecto que se identificó. Si los requisitos han cambiado, actualiza las especificaciones y guarda los resultados de las verificaciones anteriores con el número de versión correspondiente. [Cuándo y cómo comparar la documentación con el código](#agent-docs)

!!! analogy "Analogía cotidiana"
    La receta describe cómo preparar el plato. La entrada de ayer indica que la base del plato se quemó a la temperatura especificada. Si la receta se modifica posteriormente y la entrada se borra, será difícil entender por qué se redujo la temperatura.

```{.text .ascii-diagram role="img" aria-label="La especificación define el resultado esperado. El agente responsable de la implementación registra lo que realmente ocurrió. Un revisor independiente verifica el resultado."}
Especificación ---> Comportamiento previsto --+
                                             v
                                          Comparar
                                             ^
Código y datos ---> Registro de pruebas -----+
                                             |
                                             v
                                       Decisión de la revisión
```

!!! result-check "Cómo comprobar el resultado"
    Abre la última tarea que fue aceptada. Encuentra los requisitos, la versión del código, el resultado real y la solución a los comentarios del revisor. Si necesitas buscar en los chats antiguos para encontrar esta información, agrega el enlace que falta.

## Cómo poner al agente en contexto al iniciar una sesión con S.md {#agent-session-warmup}

!!! principle "Principio de ingeniería"
    Pedir a un agente que «lea todo el proyecto» a menudo resulta en una larga descripción del árbol de directorios. **Dale al agente una pregunta específica que deba investigar y limita el alcance de la operación a una sola tarea.** Un informe útil indicará esa operación desde el punto de entrada hasta el resultado final, y nombrará los archivos que vale la pena abrir a continuación.

**`S.md` es la forma abreviada de `START.md`.** La `S` viene de *Start* («inicio»). En este ejemplo, el equipo ha elegido ese nombre para el archivo que contiene el prompt inicial. Indica al agente la ruta del archivo en cada conversación nueva. El nombre por sí solo no garantiza que el cliente lo lea automáticamente.

**Cómo ahorrar tiempo al empezar una sesión.** Guarda `S.md` en la raíz del repositorio y describe en qué orden conviene explorar el código. Así podrás empezar cada sesión con la ruta del archivo y una pregunta sobre la tarea. El agente localizará antes el código pertinente y tú te ahorrarás repetir dónde encontrar las reglas, la implementación y las pruebas.

Este es un ejemplo de `S.md` para explorar el proyecto en modo de solo lectura.

```markdown
# Primer contacto con el proyecto

Trabaja en modo de solo lectura. Revisa `AGENTS.md` y la revisión del código.
Busca en `md_specs/` los requisitos de la operación que indico en mi mensaje.
Sigue en `src/` el recorrido desde el punto de entrada hasta el resultado.
Si hay varias implementaciones, indica cuál se ejecuta.
Contrasta las llamadas con la arquitectura descrita en `docs/architecture/`.
Busca en `tests/` una prueba de esa operación e indica cómo ejecutarla.
Escribe en el chat un breve resumen en Markdown con enlaces a los archivos.
Distingue los hechos de las hipótesis y enumera las preguntas pendientes.
Espera a que te pida cambios antes de modificar los archivos.
```

Supongamos que abres una conversación para investigar un fallo al importar diagramas. Podrías empezar con este mensaje.

> Lee `S.md` en la raíz del proyecto. Sigue el proceso de importación de un diagrama dañado. ¿En qué parte del código se decide si el documento actual queda abierto cuando falla la lectura del archivo?

Guarda las reglas permanentes del proyecto en `AGENTS.md` y los pasos para explorar el código en `S.md`. Si retomas una tarea, indica también la ruta al [registro de la última sesión](#agent-work-journal). Así el agente sabrá qué se comprobó y en qué revisión del código.

Si vas a añadir una ventana, pide al agente que localice [una pantalla donde el usuario realice las mismas acciones](#agent-ui-brief), la plantilla común y un ejemplo de error de validación. Una lista de componentes por sí sola no indica dónde coloca el equipo los botones ni a qué campo vuelve el foco si falla la validación.

!!! result-check "Cómo comprobar el resultado"
    Elige una afirmación del informe del agente y abre el archivo especificado. ¿Se puede ver en la llamada que la aplicación realmente está utilizando el módulo encontrado? En el repositorio, tanto las implementaciones antiguas como las nuevas pueden existir al mismo tiempo.

## Cómo averiguar por qué fallaron las pruebas del agente {#agent-harness-levels}

!!! principle "Principio de ingeniería"
    El mismo resultado de «las pruebas fallaron» puede significar que las pruebas ni siquiera se ejecutaron. **Identifica el primer paso en el que el resultado observado difiere del resultado esperado.** Esto nos ayuda a determinar qué necesita ser corregido: el entorno, las instrucciones o la propia implementación.

| Lo que muestra el registro | ¿Dónde comenzar la investigación? |
| --- | --- |
| El cliente no ofreció al agente ninguna herramienta para ejecutar el comando. | Herramientas del cliente y permisos disponibles en la sesión actual |
| El agente eligió el comando correcto, pero el sistema no encontró el programa. | Directorio de trabajo, entorno, versión del programa e instalación de las dependencias |
| El programa se ejecutó, pero no encontró ninguna prueba. | Ruta del conjunto de pruebas, nombres de las pruebas y configuración de la detección automática |
| El agente omite los mismos pasos necesarios en cada nueva sesión. | Donde se almacenan las instrucciones, a qué archivos se aplican y si hay conflictos entre ellas. |
| Una prueba pasa localmente, pero falla en el proceso de control de calidad. | Revisión del código, [estado inicial de los datos de prueba](#agent-test-environments), variables de entorno, orden de ejecución y diferencias entre plataformas. |

!!! result-check "Cómo comprobar el resultado"
    Ejecuta tú el mismo comando en el mismo directorio y con los mismos permisos. Si los resultados difieren, compara los argumentos y el entorno de cada ejecución. Si coinciden, guarda un ejemplo mínimo que reproduzca el problema.

## Cómo medir el efecto de modificar las reglas del proyecto o una habilidad del agente {#agent-workflow-eval}

!!! principle "Principio de ingeniería"
    Una corrección exitosa después de actualizar el archivo `AGENTS.md` podría ser simplemente una coincidencia. **Compara ambas versiones de las instrucciones para las mismas tareas, y juzgue los resultados basándose en un solo criterio.** Varios intentos ayudarán a determinar si los resultados son realmente una coincidencia o no.

Supongamos que el equipo introduce una regla que exige a los agentes probar un archivo corrupto después de cambiar el importador. Incluye tres tareas en la comparación. Reproduce el error de importación original, maneje un archivo válido en un código de encoding inusual y edite el texto de ayuda. La tercera tarea revela si la regla activa una comprobación costosa, incluso para cambios que solo sirven como documentación.

Ejecuta cada tarea varias veces con la versión anterior de `AGENTS.md` y con la nueva. En cada intento, abre una sesión sin historial y usa una copia de trabajo independiente de la misma revisión inicial del proyecto. Mantén fijos el modelo, los permisos, las herramientas y los límites. Puedes comparar otros cambios de la misma manera. Si cambias a la vez el cliente y el modelo, el resultado refleja el efecto de la configuración completa. Al [probar otro cliente](#agent-switch-trial), incluye tareas en las que el agente deba detenerse y pedirle una decisión al ingeniero. Para aislar el efecto de una regla, repite la comparación con el mismo cliente y modelo.

Guarda la comparación en formato Markdown, por ejemplo, `md_protocols/20261210T140000Z-harness-eval-codex.md`. Para cada tarea, anota cuántos intentos le tomó al proceso de aceptación completarse, cuántas veces tuvo que intervenir y cuánto tiempo le tomó en total, incluyendo todos los intentos, incluidos los que no tuvieron éxito. Si la importación es más confiable, y el agente ahora pasa más tiempo en ejecuciones innecesarias al editar la referencia, especifica cuándo aplica esta regla. Repite la comparación para las tareas que no logró completar. [Evaluación del proceso de trabajo del agente](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)

!!! result-check "Cómo comprobar el resultado"
    Para cada tarea, compara los resultados por los agentes con los archivos `AGENTS.md` antiguos y nuevos. ¿Con qué frecuencia las soluciones pasaron por los procesos de aceptación? ¿Cuántas veces se necesitó intervención humana, y cuánto costaron todos estos intentos? Si los resultados empeoraron, averigua en los registros qué acciones cambiaron como resultado.

Además de los costes relacionados con la invocación del modelo, compara [los costes totales de todo el equipo hasta la etapa de aceptación](#agent-team-effort). Después de eso, se puede [convertir la verificación manual en pruebas automáticas](#agent-script-parity), y [crear herramientas para el proyecto a partir de scripts individuales](#agent-harness-growth). En cuanto a las integraciones, se deben discutir por separado [los permisos necesarios para invocar el servicio](#agent-tool-identity).

## Cómo medir el esfuerzo del equipo desde la asignación de la tarea hasta la aceptación {#agent-team-effort data-edition-fallback="agent-workflow-eval"}

!!! principle "Principio de ingeniería"
    Supongamos que el agente preparó los cambios en una hora, pero que el tester los devolvió tres veces al desarrollador. **Compara el tiempo total invertido por todos los participantes hasta que llegaron al mismo punto de aceptación.** Así, podrá ver en qué etapa se detuvo el trabajo y dónde reapareció entre los colegas.

Supón que un equipo compara dos formas de mejorar la importación de archivos. En ambos casos, da el trabajo por terminado cuando se pueden importar los archivos acordados, el usuario recibe los mensajes de error pertinentes y la revisión ha concluido. La tabla muestra un ejemplo del esfuerzo en horas de trabajo por persona. Cada fase se contabiliza una sola vez.

| Actividad del equipo | Flujo de trabajo anterior | Con un agente |
| --- | ---: | ---: |
| Investigar la tarea y preparar los datos necesarios. | 1 | 1 |
| Implementación inicial antes de la revisión | 5 | 1 |
| Revisión, incluyendo revisiones posteriores | 1 | 3 |
| Pruebas, incluyendo la reejecución manual del proceso | 1 | 2 |
| Revisado después de la revisión. | 1 | 4 |
| **Hasta la aceptación del cambio** | **9** | **11** |

En el ejemplo de la tabla, el desarrollador ahorró cuatro horas en la primera implementación. Para las etapas de revisión, pruebas y perfeccionamiento, el equipo dedicó adicionalmente `(3 − 1) + (2 − 1) + (4 − 1) = 6` horas-persona. En total, se necesitaron otras dos horas-persona para completar una tarea. No es posible determinar la razón exacta de esta diferencia en el tiempo invertido en cada par de tareas.

**Cómo comparar series de tareas.** Divide las horas-persona totales invertidas en toda la serie de tareas por el número de tareas completadas. Incluye también cualquier intento que haya tenido que ser abandonado. Por ejemplo, en cinco tareas comparables, el equipo invirtió 40 horas-persona. Cuatro de estas tareas se completaron, mientras que la quinta tarea fue abandonada. Se necesitaron 10 horas-persona para completar una tarea que sí se completó. Si no se completaron ninguna tarea, indica los costes involucrados y la razón del abandono. En este caso, no es posible calcular un promedio.

**Cómo medirse a sí mismo.** Realiza varias tareas similares del mismo tipo y establece los criterios de aceptación de antemano. Para cada tarea, registra el número de devoluciones y las razones de ellas. Por ejemplo, si se encontró un error en la última línea en ambas ocasiones, incluye esos archivos en el proceso de importación antes de someterlos a revisión. Compara los resultados de la siguiente serie de tareas. Asegúrate de que, en ambas series, la cantidad de trabajo y el riesgo de errores sean comparables. Si la segunda serie consiste principalmente en correcciones menores, compara esas correcciones por separado.

**Registra por separado el esfuerzo, el tiempo transcurrido y el coste.** Si dos personas investigan juntas un fallo durante una hora, suman dos horas de trabajo, aunque solo haya pasado una hora. Una hora de pruebas automáticas sin supervisión puede retrasar la publicación sin sumar trabajo humano. Anota cuánto cuestan las llamadas al modelo y los recursos de cómputo. Después de cada publicación, compara cuántas regresiones aparecen y cuánto se tarda en corregirlas durante un mismo periodo, por ejemplo, dos semanas. Si aún no han pasado dos semanas desde que se publicó un cambio, marca la observación como incompleta.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que el nuevo proceso de verificación automática ya se ha implementado. Este proceso redujo el número de horas necesarias para realizar las correcciones, de cuatro horas-persona a solo una hora-persona. El resto de las filas de la tabla permanecen sin cambios. Por lo tanto, ahora se han invertido 8 horas-persona en este proceso, en comparación con las 9 horas-persona originales. Para evaluar la eficiencia económica de este proceso de verificación, es necesario considerar el tiempo invertido en su creación y mantenimiento.
