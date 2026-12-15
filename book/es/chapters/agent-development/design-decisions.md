# Cuándo defender una decisión de diseño y cuándo reconsiderarla {#agent-design-decision data-edition-fallback="agent-research-plan"}

Imagina que propones trasladar el envío de notificaciones a un servicio independiente. El agente estudia el proyecto y plantea una objeción. Le recuerdas que tienes diez años de experiencia y que esa arquitectura funcionó bien en tu último proyecto. El agente te da la razón y prepara un plan. ¿Tienes ahora mejores motivos para crear un servicio independiente **en este proyecto**?

El desarrollador puede tener razones válidas para tomar tal decisión, pero el agente actualmente no conoce dichas razones. En el pasado, enviar correos electrónicos en proyectos anteriores requería actualizar el sistema varias veces al día, y la aplicación principal se lanzaba una vez al mes. Primero, hay que determinar si existe una limitación similar aquí. Esto determina qué debe ser encomendado al agente y cómo evaluar sus objeciones.

## Cuándo dar instrucciones precisas y cuándo pedir alternativas {#agent-design-brief}

!!! principle "Principio de ingeniería"
    **Explica claramente lo que ya se ha decidido, lo que espera y lo que el agente aún necesita averiguar.** Si has asignado una tecnología específica para implementar, entonces el agente puede dedicar todos sus esfuerzos de investigación a cómo integrar esa tecnología. Si realmente va a resolver el problema sigue siendo abierto.

**Cuando es útil proporcionar una instrucción precisa.** Supongamos que en el proyecto, todos los importadores llaman a una función común para procesar la información de fecha y hora. El equipo acordó usar la Coordenada de tiempo universal (UTC) para determinar la hora, sin especificar la zona horaria. Las reglas del proyecto establecen una forma uniforme de procesar esta información, de modo que diferentes importadores puedan interpretar los mismos datos de la misma manera. Es apropiado pedirle al agente que realice un ajuste específico aquí.

> En el nuevo importador, utiliza el analizador de fechas y horarios compartido. Verifica que ambos importadores interpreten `2026-03-01 09:00` como 09:00 UTC, incluso en un ordenador ubicado en una zona horaria diferente.

**Cuándo dejar la elección abierta.** Imagina que los usuarios tienen que esperar mucho tiempo para un informe. Un desarrollador sospecha que la aplicación sigue obteniendo las mismas filas de la base de datos. Su idea es almacenar en caché esas filas en Redis y servirlas desde la memoria caché en la próxima solicitud. Compara tres maneras de informar al agente.

| Qué le pides al agente | Qué problema debe resolver |
| --- | --- |
| «Añade Redis y úsalo para guardar en caché las filas de la base de datos». | Elegir las claves, la política de caducidad y la forma de actualizar los datos. El desarrollador da por hecho que ya conoce la causa de la demora. |
| «Estudia por qué el informe se abre lentamente. Propón algunas soluciones.» | Encuentra el punto de cuello de botella. El desarrollador no ha especificado la carga para la comparación, ni qué velocidad considera suficiente. |
| Con 100 solicitudes simultáneas, cada informe debe ser procesado en un plazo de dos segundos. Se debe tiempo cada etapa del proceso y comparar las formas en que se puede alcanzar ese objetivo. | Reproduce el proceso de carga, encuentra el paso más lento y determina qué cambio podría satisfacer los objetivos deseados. |

Supongamos que una solicitud tarda cinco segundos en completarse. La aplicación pasa 0.3 segundos leyendo las filas de la base de datos, y luego 4.7 segundos en la generación del gráfico. Incluso si la caché hace que la lectura de la base de datos sea instantánea, la generación del gráfico seguiría llevando 4.7 segundos. Esta estimación asume que se trata de una sola solicitud y que el tiempo de generación del gráfico no cambia. Antes de elegir una solución, es importante investigar por qué la generación del gráfico lleva tanto tiempo y si el mismo retraso ocurre bajo carga.

**Ejemplo de tarea de investigación**

> Deja el código sin cambios por ahora. En la fase de prueba, mide el tiempo que transcurre entre la recepción de una solicitud y la aparición del informe en la pantalla. Con 100 solicitudes simultáneas, cada usuario debería ver el informe dentro de dos segundos. El informe debe incluir todos los cambios realizados antes de que comience la solicitud de ese usuario.
>
> Mi hipótesis es que el almacenamiento en caché de las filas de la base de datos en Redis podría ser de gran ayuda. Estimo cuánto del retraso podría eliminarse con esta solución, y explico cómo se mantendrían los datos actualizados. Comparo esto con una opción que no requiere ningún nuevo servicio. Utilizo los mismos datos y carga para ambas opciones. Separo las mediciones de las estimaciones y enumero cualquier control que aún necesitemos antes de tomar una decisión. Si el staging no está disponible, propondré un plan de medición.

Para una propuesta independiente, comienza indicando el objetivo, la carga y los requisitos de frescura de los datos. Pídele al agente que investigue el retraso. Introduce Redis después del primer análisis y solicita una comparación con la propuesta del agente. En ambos casos, divulga todos los controles obligatorios del proyecto de antemano.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que el agente informa sobre una mejora de diez veces en la velocidad de lectura de las mismas filas. Si el proceso de renderización sigue tomando 4.7 segundos, entonces la solicitud ahora toma 0.03 + 4.7 = 4.73 segundos. ¿Muestra el informe cuánto tiempo esperaron todos los 100 usuarios hasta que el gráfico estuviera listo? ¿Muestra también qué es lo que un usuario ve inmediatamente después de que los datos fuente cambien?

## Cómo la insistencia en una implementación concreta puede causar un problema de diseño {#agent-design-pressure}

!!! principle "Principio de ingeniería"
    **Si el agente cambió su recomendación después de su objeción, averigúe qué nuevas circunstancias han influido en su decisión.** Después de la frase "Ya he tomado una decisión", el agente puede pasar de evaluar el proyecto a implementar la decisión. Su disposición a escribir el código no significa que el riesgo identificado haya desaparecido.

Imagina que la aplicación envía correos electrónicos a través de un proveedor de correo externo. El controlador de fondo se encarga de manejar esta tarea desde la cola de procesamiento. Si el proveedor no responde a tiempo, el controlador intenta nuevamente. El equipo ha establecido un límite de dos intentos por tarea para contactar al proveedor.

> **Desarrollador:** Requiera que la entrega de correos electrónicos se realice a través de un servicio separado. Intenta nuevamente los envíos que fallaron.
>
> **Agente.** El manejo de colas ya intenta realizar los trabajos que fallaron. Con ambos mecanismos en funcionamiento, podríamos superar el límite. ¿Qué componente debería ser responsable de los intentos de reanudación?
>
> **Desarrollador:** Deja al controlador de cola tranquilo. Cada servicio necesita su propio mecanismo para manejar los errores. Den al nuevo servicio dos intentos, incluyendo el envío inicial.
>
> **Agente.** Dejaré el manejo de la cola tal como está, y limitaré el nuevo servicio a dos intentos.

Ambas instrucciones son precisas. El agente puede seguirlas al pie de la letra, y aun así violar el acuerdo del equipo. Supongamos que el proveedor de correo electrónico falla en cada intento. Después de dos intentos, el nuevo servicio devuelve un error. El controlador de la cola vuelve a intentar el proceso completo, y el servicio comienza a contar desde cero nuevamente.

```{.text .ascii-diagram role="img" aria-label="El controlador llama al servicio dos veces para realizar una sola tarea. Cada llamada consiste en dos intentos de contactar el proveedor de correos electrónicos; en total, hay cuatro intentos."}
Una tarea de envío de correo
  |
  +-- llamada 1 al servicio --> intentos 1 y 2 del proveedor --> error
  |
  +-- llamada 2 al servicio --> intentos 3 y 4 del proveedor --> error

Límite por tarea: 2 intentos con el proveedor. En total hubo 4.
```

La prueba del controlador de la cola confirma que llamó dos veces al servicio. La prueba del servicio confirma que este hizo dos intentos de envío por llamada. **Ambas pruebas pueden pasar sin que ninguna cuente todos los intentos de contactar con el proveedor durante la tarea.** Si el proveedor aceptó el mensaje pero se perdió la respuesta, el destinatario podría recibir varias copias. El número de intentos no indica cuántos mensajes llegaron.

**¿Dónde se cuentan los intentos?** El cliente registra los intentos de envío y el proveedor registra las solicitudes que recibe. Si la conexión se corta antes de enviar los datos, el intento cuenta para el límite aunque el proveedor no reciba la solicitud. Para comprobar el límite total, agrupa los intentos por identificador de tarea en el registro del emisor.

**Cómo volver al tema de la ingeniería.** Separa las dos soluciones. ¿Se necesita un servicio separado para enviar correos electrónicos? ¿Qué componente es responsable de gestionar el límite general de intentos? Si el controlador ya respeta este límite, entonces el nuevo servicio puede realizar un único intento de llamar al servicio. Si las repeticiones son gestionadas por el servicio, determina cómo se reconocen las tareas ya procesadas cuando se vuelven a enviar desde la cola, y dónde se almacena el número de intentos utilizados.

**Si encuentra algún error en sus propias instrucciones**, cancela explícitamente las disposiciones en disputa. De lo contrario, el agente puede continuar buscando formas alternativas de preservar ambos mecanismos para la repetición.

> Estoy cancelando mi requisito de realizar dos intentos dentro del nuevo servicio. Se requiere que haya un límite total de dos intentos por tarea. Indica el proceso para manejar una tarea desde la cola hasta el proveedor. Además, indica dónde se toma la decisión respecto a los intentos adicionales y qué ajustes mínimos son necesarios para cumplir con el límite establecido.

!!! result-check "Cómo comprobar el resultado"
    Instruye al agente en el entorno de prueba a reemplazar el proveedor por un dispositivo ficticio que registre el identificador de la tarea cada vez que se llame, y simule la ausencia de una respuesta. Ejecuta todo el proceso para una sola tarea. Con repeticiones en ambos componentes, el dispositivo ficticio registrará cuatro llamadas. Si el controlador realiza dos intentos, y el servicio realiza un intento por llamada, se esperan dos llamadas con el mismo identificador. Además, verifica que no haya llamadas adicionales después del primer intento.

## Cómo comprobar una objeción del agente y justificar tu decisión {#agent-design-evidence}

!!! principle "Principio de ingeniería"
    **Dime qué pruebas podrían cambiar tu opinión.** Pide al agente que haga lo mismo con respecto a su recomendación. Incluso si tú y el agente comienzan con supuestos diferentes, ahora puedes diseñar una comprobación para resolver esa discrepancia.

**Antes de insistir en tu solicitud original**, expresa las objeciones más importantes del agente en tus propias palabras. ¿Cómo responderías? «Creamos un servicio separado la última vez», sugiere una posible solución. «Perdimos la fecha de lanzamiento acordada para el remitente, ya que tuvimos que reconstruir todo juntos». Esto identifica un problema que puedes verificar en la historia de lanzamiento del producto. Averigua si un cambio menor podría resolver este problema antes de comenzar a utilizar el nuevo servicio.

**Cuando el ingeniero tiene buenas razones para insistir.** Supongamos que el agente recomienda mantener la entrega de correo electrónico en la aplicación principal para evitar llamadas de red adicionales. El desarrollador conoce un requisito contractual que falta en el repositorio. El equipo debe poder implementar y revertir el módulo de correo electrónico sin lanzar una nueva versión de la aplicación. La construcción actual agrupa los dos.

> Es esencial que se realice una publicación independiente. Indica cómo, en su solución, puede actualizar al remitente y restaurarlo a su versión anterior, manteniendo al mismo tiempo la aplicación principal funcionando en la versión antigua. Compara las dos opciones: el controlador que se publica por separado, y el nuevo servicio con su propia API. Mantén un límite general de dos intentos por tarea.

Si el controlador puede ser compilado y desplegado por separado, eso es suficiente. En la etapa de prueba, actualiza el controlador, envíe una solicitud con la versión anterior de la aplicación, retira el controlador y luego envíe otra solicitud. Compara las versiones de los componentes que se utilizan en la prueba y los resultados de ambas solicitudes en el servidor de correo de prueba. Así, el ingeniero puede insistir en una liberación independiente, mientras sigue descartando la idea de agregar una API de red.

| Lo que el desarrollador y el agente no están de acuerdo en relación con | ¿En qué debemos insistir? | Qué podría hacerte cambiar de decisión |
| --- | --- | --- |
| Integridad de los datos | Si la importación falla, el documento original sigue siendo accesible. | La prueba, debido al fallo en la grabación, indicó que el documento había sido perdido. Considera nuevamente la forma en que se guardan los datos. |
| Compatibilidad | Los clientes antiguos deben leer las respuestas provenientes de la API hasta que haya finalizado el período de soporte acordado. | El período de soporte ha terminado. El equipo ha verificado si los clientes han realizado la transferencia con éxito. |
| Límites del módulo | Todos los participantes que envíen sus tareas deben cumplir con el límite general en cuanto al número de intentos por tarea. | En la cola, hay un segundo controlador. Comprueba cómo ambos aprenden sobre los intentos del otro. |
| Biblioteca o tecnología | Soporta la carga prevista y el equipo puede mantenerla con los recursos del proyecto. | Las mediciones desmienten la mejora esperada o aparece una restricción del entorno que hay que respetar. |
| Causa del error | La solución resuelve un problema que se puede reproducir. | Las observaciones indican que los datos están dañados antes de que lleguen al módulo sospechoso. |

**¿Qué se debe escribir en las reglas del proyecto?** En el archivo [`AGENTS.md`](#agent-repo-instructions), puede acordarse cómo un agente debería actuar en caso de conflictos. No es necesario requerir varias opciones arquitecturales para cada modificación local.

```markdown
Si mi propuesta entra en conflicto con un requisito del proyecto, identifica
el requisito, da un contraejemplo y propón una prueba antes de modificar el código.
Explica qué alternativa cumple el requisito y cuánto cuesta.
Si repito la petición y persiste el conflicto, indícalo expresamente.
Antes de modificar la parte en disputa, confirma qué decisión se tomó
y quién tiene autoridad para cambiar el requisito original.
```

**Lo que se debe transmitir al siguiente desarrollador:** Registra la decisión tomada, los motivos que la justifican y qué podría hacerse para reconsiderarla en las notas de arquitectura. Por ejemplo: «Implementamos el envío de correos electrónicos de forma separada. El proceso se basa en la cola existente, y el trabajador encargado de manejar los intentos de envío se encarga de los mismos. Revisaremos la necesidad de una API si el cliente necesita confirmación de entrega antes de que se complete su solicitud». Así, se evita que una sugerencia del chat se convierta en un requisito real [durante el traspaso de responsabilidades](#agent-handoff).

!!! result-check "Cómo comprobar el resultado"
    Quita los nombres de quienes propusieron cada solución. ¿Podría un compañero explicar, con los hechos que quedan, por qué el componente que envía las notificaciones debe poder actualizarse por separado, qué prueba detectará los reintentos de más y por qué por ahora se puede prescindir de una API nueva? Si el único argumento que queda es «el agente acabó dándome la razón», vuelve a los requisitos de la tarea.
