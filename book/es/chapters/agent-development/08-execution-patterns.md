# Cómo continuar si el agente deja de estar disponible {#agent-execution}

!!! principle "Principio de ingeniería"
    Imagina perder la conversación con un agente a mitad de una transacción. **Primero, determina qué acciones se completaron y qué procesos todavía están en ejecución**. Eso le ayudará a asignar la tarea a otro agente, sin que se pierdan los archivos o se repita la operación.

El cliente puede dejar de responder cuando se alcanza el límite, cuando el modelo deja de estar disponible o cuando la conexión se interrumpe. Si puedes esperar a que el servicio vuelva a funcionar, guarda una copia funcional de los datos y continúe en la misma ventana de diálogo. Si es necesario transferir el trabajo de inmediato, determina qué partes del sistema están indisponibles. Dos aplicaciones diferentes pueden utilizar el mismo proveedor de modelos o compartir el mismo límite de cuenta. En tales casos, cambiar a otra aplicación puede no resultar en ningún cambio.

Distingue el estado del diálogo del estado del proyecto en sí. Por ejemplo, si un agente comienza a generar la biblioteca de clientes basándose en la descripción de la API, pero luego la respuesta deja de llegar, el proceso de generación puede continuar escribiendo los archivos. Si otro agente comienza a modificar los mismos archivos al mismo tiempo, uno de los procesos puede interferir con el trabajo del otro.

## Qué guardar antes de interrumpir una sesión con un agente {#agent-handoff}

Para continuar con la tarea en solitario, con otro agente, generalmente es suficiente tener una copia funcional del código original, una comprensión de los cambios que deben realizarse, y un equipo de personas que ya hayan probado los cambios. En las tareas que pueden ser realizadas por otra persona, es útil dividir la información relacionada con el lugar donde se realizará el trabajo.

Durante las [tareas autónomas de larga duración](#agent-autonomy-run), guarda los resultados después de cada lote de cambios. Si el cliente del agente se desconecta, aquel que tome el control de la tarea todavía tendrá los editores, el informe y la identificación del último trabajo enviado.

| ¿Qué se debe entregar? | ¿Por qué la conversación por sí sola no es suficiente? |
| --- | --- |
| Propósito, criterios de aceptación y el estado de la solución propuesta | Si el desarrollador solicita la adición de caché varias veces durante el proceso de comunicación, el siguiente agente podría considerar la [hipótesis relacionada con la razón del retraso](#agent-design-brief) como una decisión acordada. Indica qué ha sido medido hasta ahora, y qué aún necesita ser verificado. |
| Revisiónes, cambios locales, nuevos archivos y datos para verificación. | El nombre de una rama no indica ningún cambio o archivo que aún esté disponible en Git. |
| Entorno y comando exacto | En el otro terminal, donde se encuentra el directorio de trabajo, la versión del programa y los servicios disponibles pueden ser diferentes. |
| Los resultados finales y las preguntas abiertas | La frase «Comenzaré las pruebas ahora» indica una cierta intención. No demuestra que las comprobaciones se hayan realizado con éxito. |
| Ejecución de procesos y operaciones externas pendientes | Un nuevo intento podría causar que los archivos se sobreescriban, o que las acciones externas se repitan. |

En un repositorio Git, comprueba la revisión actual (`git rev-parse HEAD`), el estado del árbol de trabajo (`git status --short --branch`) y los cambios en los archivos rastreados en relación con la confirmación actual (`git diff HEAD`). El diff omite archivos nuevos sin seguimiento. Si el trabajo se mueve a otro entorno, transferir todos los archivos y cambios necesarios y verificar que la misma revisión de origen está disponible allí. Mantén los secretos fuera del registro de trabajo.

**Si el cliente agente trunca automáticamente el historial de conversaciones.** Después de la compactación, el agente puede recordar el comando para ejecutar el generador, pero puede haber perdido la última salida de ese comando. En primer lugar, [Compara el estado de la tarea con el protocolo](#agent-compact-check) y comprobar si el proceso sigue funcionando. Si no hay ningún resultado del comando en el resumen, aún no es el momento de volver a ejecutar el comando.

Si el proceso de generación todavía está en ejecución, verifica si se están creando archivos. Espera a que el proceso se complete, o deténgalo de manera coordinada. Solo entonces debería transferir los derechos de escritura a esos mismos archivos. Mientras tanto, otro agente puede investigar la documentación o tomar una copia del código fuente.

!!! result-check "Cómo comprobar el resultado"
    Imagina que se ha perdido el acceso a la correspondencia de correos electrónicos. ¿Puede otro desarrollador obtener la misma versión del código, encontrar nuevas pruebas y distinguir entre una biblioteca completamente generada y una que está parcialmente actualizada? Para un repositorio sin Git, prepárate con una instantánea del directorio de trabajo, con el código fuente y los nuevas pruebas. Un ejemplo de un directorio mínimo puede encontrarse en los ejemplos de práctica: [archivo fuente](#agent-order-example) y [conjunto de pruebas](#agent-script-parity).

## Un registro en Markdown por sesión del agente {#agent-work-journal}

!!! principle "Principio de ingeniería"
    Es fácil leer en el registro que el agente «comprobará la compatibilidad en una hora» y dar la comprobación por hecha. **Distingue lo que ya se hizo de lo que se piensa hacer y las observaciones de las hipótesis.** Si se interrumpe la sesión, podrás retomar la tarea desde el último paso confirmado.

Una de las opciones para el equipo es guardar los [protocolos de trabajo](#agent-project-records) en el directorio `md_protocols/`. En el nombre del archivo, se debe indicar la hora de inicio de la sesión en UTC, la tarea a realizar y el nombre del cliente del agente. Por ejemplo: `20261210T101500Z-api-client-codex.md`. Se deben agregar nuevas entradas después de reproducir errores, realizar cambios significativos, completar las comprobaciones, y antes de llevar a cabo acciones cuyas consecuencias sean difíciles de recuperar.

```markdown
# Actualización de la biblioteca cliente

- Objetivo - admitir respuestas del servidor sin un campo opcional.
- Punto de partida - commit 829af17. Cambios locales en api/schema.json.
- El archivo nuevo tests/test_optional.py aún no está bajo control de versiones.
- A las 10:15 UTC, python3 -m unittest -v tests.test_optional
  terminó con código 1. El cliente exige el campo description.
- El generador se inició a las 10:20 UTC. No se ha confirmado que haya terminado.
- Siguiente paso - consultar el estado del generador y repetir la prueba.
```

El registro completo de la construcción puede almacenarse por separado. En el protocolo, es suficiente incluir enlaces, comandos y una descripción detallada de cualquier error que ocurra. Si el comando activa comprobaciones en el proceso de integración, se debe guardar el enlace a la ejecución específica, en lugar del URL de la última construcción de esa rama.

!!! result-check "Cómo comprobar el resultado"
    Encuentra una afirmación en la última entrada que describa el resultado y las bases para él. Si el protocolo termina con las palabras «ejecutar el generador», no se puede concluir que todos los archivos de salida estén ya listos.

## Cómo reanudar el trabajo a partir del registro de una sesión anterior {#agent-resume-journal}

!!! principle "Principio de ingeniería"
    Después de que la última entrada se registre en el registro, el agente aún puede modificar los archivos del proyecto. **Compara el registro con el estado real de la copia de trabajo antes de realizar cualquier cambio nuevo.** Cualquier discrepancia podría indicar que parte del trabajo ya ha sido completado, o que el nuevo agente ha abierto una versión diferente del proyecto.

Comienza con una [revisión breve en modo de lectura](#agent-session-warmup). Primero, realiza una comprobación local segura. Si la versión, los datos y el entorno son consistentes, y el error ya no existe, entonces verifica qué archivos han cambiado entre dos ejecuciones. En otro escenario de versionamiento, determina primero qué versión debe ser comprometida.

> Lee el registro de actualizaciones del cliente. Verifica el código fuente, los archivos nuevos y el estado del generador. No realice ningún cambio por ahora. Si la generación está completada, repite la prueba para el campo opcional. Informa sobre lo que ha sido confirmado, dónde está desactualizado el registro y cuáles son los próximos pasos.

Supongamos que el registro del generador contiene el código de salida. El siguiente agente ha localizado la clase de respuesta actualizada y ha vuelto a ejecutar la prueba. A continuación, se muestra lo que el agente podría registrar en su registro de sesión.

```markdown
# 11:00 UTC. Verificación tras el traspaso

El registro del generador muestra el código de salida 0.
La clase de respuesta cambió en la copia de trabajo.
Al repetir python3 -m unittest -v tests.test_optional, el código de salida fue 0.
Falta aceptar los cambios del esquema.
Comprueba las respuestas de la versión anterior del servidor y ejecuta todas las pruebas.
```

En el caso de [operaciones que involucran respuestas a problemas de servicio perdido](#agent-recovery), primero es necesario determinar su resultado real. Realizar una nueva prueba y enviar el correo electrónico de nuevo tiene consecuencias diferentes. Si se espera que la tarea dure varios días, por favor [selecciona los pasos que se van a probar de antemano](#agent-multi-session).

!!! result-check "Cómo comprobar el resultado"
    El siguiente agente debería informar sobre los resultados ya confirmados y sobre las comprobaciones que aún no han sido completadas. Si no se encuentran nuevas pruebas, es necesario verificar si el archivo en sí fue transferido correctamente. Crear una segunda prueba basada en un resumen podría ocultar el error original.

## Cómo continuar por tu cuenta sin el agente ni el historial del chat {#agent-human-handoff data-edition-fallback="agent-resume-journal"}

!!! principle "Principio de ingeniería"
    Si el trabajo se detiene después de desactivar al agente, la causa puede estar relacionada con la infraestructura, datos inaccesibles, o simplemente porque nadie comprende los cambios más recientes. **Determina el primer paso que un desarrollador no puede realizar de forma independiente.** Cada tipo de dependencia requiere tu propia solución.

La disponibilidad del agente y la capacidad de mantener el código creado por él son dos aspectos diferentes del proyecto. [Cambiar a otro proveedor de modelos](#agent-portability) puede ser útil en casos en que el primer proveedor no esté disponible. Esta opción permite que el equipo conserve sus herramientas y materiales. Sin embargo, esta opción no restaura los archivos de prueba, que solo existían en la carpeta temporal del agente anterior.

**Cómo verificar la independencia del equipo.** Elige una tarea importante para el proyecto (por ejemplo, lanzar una biblioteca para clientes). Sugiere que el desarrollador que no participó en el diálogo con el agente siga los siguientes pasos, basándose en los materiales disponibles en el repositorio.

1. Determina qué revisiones están siendo verificadas y qué acciones ya han sido completadas. Si el generador de código todavía está funcionando, espera la confirmación de que ha completado sus tareas antes de realizar cualquier cambio adicional.
2. En una versión limpia del código fuente, prepárate el entorno y los datos necesarios para la documentación del proyecto. Para reproducir los resultados, utiliza un ejemplo local seguro.
3. Formula el resultado esperado, basándose en la descripción de la función. Ejecuta el comando estándar, y explica la primera discrepancia que ocurrió.
4. Indica la parte del código desde la cual se debe comenzar el diagnóstico. Además, nombre la prueba que ayudará a distinguir la causa sospechosa de las demás posibles causas.
5. Guarda las instrucciones faltantes, los datos anónimos y las pruebas que todavía están presentes en el proyecto. Repite los pasos problemáticos en una copia limpia del proyecto.

**Ejemplo de un proyecto de biblioteca de clientes.** La versión antigua del servidor a veces devuelve documentos sin el campo opcional `description`. Según el contrato, el cliente debe mostrar una descripción vacía. El agente actualizó la biblioteca, pero no estuvo disponible antes de que se pudiera completar el proceso de aceptación. ¿Cómo podemos averiguar qué es exactamente lo que falta en la línea de comando?

| Primer obstáculo | ¿Dónde buscar la causa? | ¿Qué se debe cambiar en el proyecto? |
| --- | --- | --- |
| La prueba solo se puede ejecutar con un botón del cliente del agente. | Al equipo le faltan instrucciones para ejecutarla fuera del cliente o acceso al entorno necesario. | Documenta las dependencias y añade al harness un comando que se pueda ejecutar desde la terminal. |
| El comando está disponible, pero falta el archivo con la respuesta anterior. | Los datos de ejemplo se quedaron en el directorio de trabajo del agente. | Guarda una respuesta mínima anonimizada e indica cómo cargarla. |
| La prueba indica que falta un campo y el desarrollador no sabe si es obligatorio. | No se ha encontrado el requisito que se aplica a la versión anterior del servidor. | Consulta el contrato de la API y documenta junto a la prueba un ejemplo del comportamiento esperado. |
| El comportamiento esperado es conocido, pero la ubicación del problema no está clara. | No está claro en qué etapa del proceso se convierte este campo en algo obligatorio. | [Siga la ruta de los datos](#agent-trace-behavior) desde la lectura de la respuesta hasta la salida de la descripción. |

Si la biblioteca del cliente interrumpe el proceso de análisis de la respuesta del servidor cuando no existe el campo `description`, entonces cambiar la descripción en la ventana no resolverá el problema. Si la biblioteca devuelve una descripción vacía, y la aplicación falla al abrir el documento, entonces es necesario verificar el código que muestra la descripción en la pantalla. Una queja de un usuario puede causar ambos problemas.

!!! result-check "Cómo comprobar el resultado"
    Dale a un colega dos respuestas del servidor. La primera omite el campo correspondiente, y la segunda contiene el texto «May». Sin leer el historial de chat, tu colega debería poder ejecutar la comprobación, ver dónde aparece un campo que falta y verificar que «May» sigue apareciendo en la respuesta. El segundo caso descarta la posibilidad de que se muestre una cadena vacía siempre.
