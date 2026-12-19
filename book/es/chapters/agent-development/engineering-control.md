# Cómo conservar tus competencias de ingeniería al trabajar con agentes {#agent-engineering-control data-edition-fallback="agent-methods"}

Supongamos que le pedimos a un agente que agregue vistas previas de los fondos a un editor de diagramas. Mientras el usuario edita un documento, la aplicación genera una miniatura del mismo. La demostración se lleva a cabo sin problemas. Al día siguiente, los usuarios informan que, después de dos ediciones rápidas, a veces ven el diagrama original. ¿Dónde comenzar a buscar?

Al delegar la implementación, el desarrollador debe tomar varias decisiones importantes. ¿Qué debería poder ver el usuario en la pantalla? ¿Dónde el programa elige el resultado que mostrará? ¿Cómo se puede distinguir entre un error en el proceso de miniaturización y un error al elegir una de las dos imágenes existentes? **Una buena forma de probar su comprensión es predecir cómo se comportará el programa en casos que el agente aún no ha manejado.** Se pueden utilizar el código fuente, un depurador y la documentación para ayudar en este proceso.

**¿Qué significa entender el sistema en el que opera un agente?** En el desarrollo diario, existen tres tipos de conocimientos que son importantes. Cada tipo de conocimiento tiene su propio modo de ser verificado.

| Lo que entiende el desarrollador | Cómo verificarlo en el editor de ejemplo |
| --- | --- |
| ¿Qué hace esta función y cuáles son sus límites? | Decide si se debe mostrar la imagen anterior mientras la aplicación genera la nueva. |
| Cómo funciona | Muestra cómo las ediciones del usuario están relacionadas con una tarea en segundo plano específica y con la respuesta del usuario. |
| Consecuencias de un cambio | Predecir qué verá el usuario si las respuestas se presentan en orden inverso. |

**¿Cómo surgen las brechas?** Cuando se implementan cosas de forma independiente, los desarrolladores suelen tener que lidiar con soluciones intermedias (por ejemplo, cómo distinguir entre dos solicitudes provenientes del mismo ventana). Cuando se delegan tareas, los desarrolladores solo pueden ver el resultado final. La siguiente dificultad consiste en resolver un problema que no se discutió durante el proceso de desarrollo inicial. Después de varios cambios como este, se vuelve difícil incluso estimar la cantidad de trabajo que queda por hacer. Si las brechas se acumulan en múltiples subsistemas, [compare su comportamiento en un único escenario](#agent-system-understanding).

## ¿Qué decisiones puedes delegar en un agente? {#agent-delegation-scope}

!!! principle "Principio de ingeniería"
    Incluso un cambio menor puede tener consecuencias para todos los usuarios. **Antes de delegar los cambios, evalúa el coste de cometer errores, la posibilidad de deshacer los cambios y cómo verificar los resultados de forma independiente**. Revertir el código hará que el programa vuelva a su versión anterior, pero no restaurará los datos que fueron eliminados por la versión original del programa.

**Elegir cuánta autonomía darle a un agente**

Si la tarea probablemente llevará varias horas, primero verifique si el agente puede [evaluar los resultados intermedios por sí solo](#agent-autonomy-fit). Por ejemplo, puede comparar las thumbnails con los ejemplos aprobados. Sin una referencia, el equipo todavía necesita decidir qué grado de distorsión es aceptable.

- **Los resultados pueden ser verificados fácilmente.** Las consecuencias son de carácter local. Asigna la tarea al agente hasta que se obtengan los resultados. Por ejemplo, para cambiar la firma en el diálogo, es suficiente comparar la ventana antes y después de los cambios realizados en los idiomas deseados.
- **El diseño adecuado depende de datos que aún no tienes.** Pídele al agente que investigue hasta el punto en que sea necesario tomar una decisión. Si las vistas previas se vuelven lentas con documentos de gran tamaño, [pide un comparativo de los enfoques](#agent-design-brief). «Mover la generación de miniaturas a un hilo de proceso en segundo plano» deja una pregunta importante sin respuesta. ¿Cuánto tiempo la interfaz de usuario dedica a preparar los datos antes de que comience el trabajo en segundo plano?
- **El error afectará a los usuarios externos, o los datos serán difíciles de recuperar.** Separa los pasos de preparación y ejecución. Solicita una lista de los objetos afectados, realiza una prueba de ejecución y verifica el proceso de recuperación. Toma una decisión respecto a la ejecución, después de evaluar las consecuencias.
- **El desarrollador actualmente no sabe cómo verificar la solución propuesta.** Por favor, contrate a un especialista en esta área del sistema, o reduzca el alcance de la tarea a un nivel manejable para su verificación. La aprobación del segundo agente por sí sola no compensa la falta de un criterio de verificación.

Supongamos que los usuarios del editor de diagramas se quejan del lento proceso de previsualización. Así, un desarrollador puede distribuir la carga de trabajo entre él mismo y el agente.

| Tarea | ¿Qué se debe pedir al agente que haga? | Lo que el desarrollador decida aún… |
| --- | --- | --- |
| Mide la latencia. | Añade un registro del tiempo que se necesita para enviar la tarea, completar los cálculos y mostrar las imágenes en la versión de prueba. | Selecciona los documentos relevantes y determina en qué etapa el usuario tarda más tiempo en obtener la respuesta deseada. |
| Reutilizar las miniaturas existentes | Compara las imágenes en las copias de los documentos, tanto con y sin la caché, después de cambiar el tema. | Identifica qué cambios en el documento o en la configuración hacen que una miniatura almacenada en caché pierda su validez. |
| Libera espacio en el disco | Crear una lista de candidatos para la eliminación. Especificar el propósito de los archivos y estimar el tamaño de los mismos. | Determina si puedes restaurar cada tipo de archivo. También decide el destino de aquellas revisiones que no se guardaron. |

**Cómo detectar que empiezas a perder el hilo.** Antes de abordar una tarea, anota qué componentes crees que habrá que modificar y por qué. Compara tu pronóstico con el plan del agente. Supón que esperabas cambiar la función que procesa la imagen final, pero el agente propone modificar el formato en el que se guarda el documento en disco. Pídele que explique qué campos faltan y qué operaciones serían imposibles sin ellos. Puede que el agente haya detectado un requisito que pasaste por alto. O quizá baste con conservar el número de la solicitud en memoria mientras la ventana esté abierta.

Si los cambios en el área son inesperados varias veces seguidas, y las consecuencias solo pueden explicarse al reformular la respuesta del agente, entonces dedique tiempo para analizar una situación de trabajo. Empieza desde el punto en el que sus expectativas difieren del código. Por supuesto, la ignorancia sobre el nombre de una función puede resolverse fácilmente mediante una búsqueda.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que el agente ha encontrado un directorio donde todos los archivos tienen la extensión `.tmp`. ¿Qué acciones se pueden llevar a cabo en este punto? Realizar un inventario y verificar las copias proporcionará información sobre el contenido de esos archivos. Para eliminar los archivos originales, también es necesario determinar si hay alguna copia del documento no guardado entre esos archivos.

## Cómo distinguir entre delegar y perder autonomía {#agent-independence}

!!! principle "Principio de ingeniería"
    **Comprueba si puede comenzar a analizar un caso desconocido, elegir el siguiente paso e identificar las decisiones incorrectas tomadas.** La velocidad a la que se escribe el código, el hábito de abrir chats y la disposición a responder de inmediato durante las reuniones no dicen mucho sobre cómo un desarrollador toma decisiones.

Imagina que te informan de que la versión miniaturizada del documento a veces se vuelve obsoleta. El agente sugiere que limpies la caché. Recuerdas un error similar, pero aún no sabes si se relaciona con esta queja. Intenta realizar una investigación sin responder a las preguntas del agente. Puedes utilizar el código fuente, la documentación, los registros y un depurador para hacerlo.

**Antes de que aparezca la primera señal**, anota exactamente lo que vio el usuario, cuáles podrían ser las dos razones que podrían haber llevado a tal situación, y qué cambios causaría el resultado de la prueba en tu plan. Por ejemplo, es posible que la aplicación haya recibido una imagen antigua de la caché. También es posible que la imagen fuera nueva, pero posteriormente fuera reemplazada por una respuesta obsoleta proveniente de una tarea en segundo plano. En este caso, es útil comparar el número de ediciones con el orden en el que se mostraron las imágenes. Limpiar la caché antes de compilar el registro puede evitar que puedas reproducir el error bajo condiciones anteriores.

**Después de que el agente responda, indica en qué etapa del proceso necesitó ayuda.** La solicitud de «ayudarme a entender» puede significar cosas diferentes, dependiendo del nivel de dificultad involucrado.

| Lo que lograste por tu cuenta | Cómo identificar la fuente de los problemas |
| --- | --- |
| Has elegido realizar la comprobación, pero olvidaste especificar el comando para que se genere el registro de los eventos. | Encuentra el comando en las instrucciones del proyecto. Si puedes continuar con el experimento y leer los resultados más adelante, es suficiente mantener el enlace. |
| Sabes qué buscar, pero el número de la revisión no está indicado en el registro. | Añade la observación faltante a la construcción de la prueba. Verifica si el colega puede distinguir las razones basándose en el nuevo registro de eventos. |
| Necesitabas una pista para poder entender cualquiera de las dos versiones. | En la segunda queja, intenta proponer dos razones y una base de verificación que permita distinguir entre ellas. |
| Aceptaste dos propuestas del agente que se contradecían. | Anota los resultados del experimento en el cual rechazará cada una de las sugerencias. Si tal resultado no se produce, aclare sus supuestos. |

**Cómo volver al paso difícil.** Si una ventana de editor vacía te hace querer obtener de inmediato una solución ya preparada, comienza por describir en una sola línea lo que espera el usuario. Luego, encuentra el primer lugar donde esta expectativa pueda coincidir con los datos disponibles. Pide al agente que proporcione el consejo que falta. En la siguiente tarea similar, intenta dar un paso más antes de buscar ayuda nuevamente.

Compara varias tareas de similar complejidad en un proyecto familiar. Un intento fallido después de un turno nocturno o durante el inicio del conocimiento del subsistema no significa necesariamente que la habilidad se haya perdido. En caso de un fallo repentino, primero intenta restaurar el funcionamiento según los procedimientos establecidos. Para fines de entrenamiento, repite la situación en una copia de los datos.

!!! result-check "Cómo comprobar el resultado"
    Considera otra queja. Esta vez, el usuario ve una cantidad obsoleta en el informe. Puede sugerir que se verifique las operaciones originales y la hora en que se realizó el último cálculo. Pero por favor, pídele al agente que realice una consulta en la base de datos. ¿Qué ha hecho ya? Ha elegido un método para distinguir entre la falta de datos y los retrasos en los cálculos. Ahora, verifica si la consulta incluye el período correcto de información y si realmente le permite distinguir entre estas razones.

## Cómo entender código que no conoces {#agent-trace-behavior}

!!! principle "Principio de ingeniería"
    Vuelve al editor de diagramas. Puedes encontrar el código de previsualización en la estructura del directorio, pero eso no te dirá por qué una miniatura obsoleta a veces permanece en la pantalla. **Sigue una acción realizada por un usuario hasta el resultado visible. En cada paso, encuentra un valor que conecte los eventos.** Eso te permitirá distinguir dos operaciones que se superponen.

**Cómo restaurar las conexiones entre los módulos.** Comienza observando los efectos, y luego muévete en la dirección opuesta. ¿Quién fue la última persona que cambió la pantalla? ¿De dónde obtuvo este componente sus datos? ¿Quién se lo transmitió antes? Luego, sigue el mismo camino desde las acciones del usuario en la dirección hacia adelante. El camino inverso ayuda a identificar a los participantes involucrados, mientras que el camino hacia adelante ayuda a detectar cualquier desviación de la secuencia esperada de los eventos. Por ejemplo, una imagen ya preparada en la caché puede anular el orden de las tareas.

Al analizar la solución arquitectónica, es necesario separar las tres preguntas. El código actual muestra **cómo** se comporta el programa. La historia de las revisiones y los debates sobre la tarea pueden ayudar a explicar **por qué** se tomó esta decisión en particular. Los requisitos y datos de los usuarios de hoy pueden ayudar a determinar si es **necesario** mantenerlo hoy en día. Incluso un comentario detallado sobre el commit anterior solo responde parte de las preguntas.

Por favor, pídele al agente que examine la versión actual del editor en modo de lectura. Limita la investigación a solo una queja, y solicita detalles sobre cada uno de los hallazgos.

> Descubre dónde comienza el proceso de edición del documento, qué tareas se realizan en segundo plano y quién es responsable de cambiar las imágenes que se muestran en la pantalla. Para cada transición, indica el archivo, la función y los parámetros utilizados. Identifica una prueba para dos tareas simultáneas. Basándose en la historia de Git, determina por qué existe el mecanismo de validación actual. Si el autor no ha explicado el motivo, escribe su propia hipótesis.

Supongamos que el agente ha creado tal esquema basado en el código fuente del editor. Aquí, **«revisión»** se refiere al número del estado del documento que se está editando. En un documento abierto, cada cambio recibe el siguiente número.

```{.text .ascii-diagram role="img" aria-label="El controlador de edición envía el documento y sus revisiones a una tarea en segundo plano. El controlador de resultados decide si se mostrará la imagen o no."}
Edición en pantalla  -->  Tarea de renderizado  -->  Miniatura lista
editor.on_edit           queue.submit              worker.render
Documento A, rev. 7      Captura A, rev. 7         Imagen A, rev. 7
       |                                                 |
       v                                                 v
Documento actual    -->  Comparar en preview.on_ready <-- Respuesta
y revisión                           |
                                     v
                         ¿Actualizar la imagen en pantalla?
```

**Comprueba la parte más controvertida del diagrama.** Abre `preview.on_ready`. Supongamos que solo se compara el identificador del documento. En la historia de Git, existe una prueba para cambiar de documento `A` a `B`. Verifica si esta prueba verifica que, después de cambiar de pestaña, la respuesta retrasada para `A` no cambie la miniatura de `B`. No se menciona nada sobre dos cambios dentro de `A`.

**Compara el código con lo que realmente se ejecuta.** En una construcción de prueba, registra el número de revisión al enviar la solicitud, recibir el resultado y mostrar la imagen. Si la aplicación recibe dos imágenes correctas y muestra la más antigua por última, empieza a decidir si se debe mostrar esa imagen. Si la respuesta para la revisión 8 ya contiene la imagen de la revisión 7, verifica el contenido de la solicitud y la búsqueda en la caché.

!!! result-check "Cómo comprobar el resultado"
    Cierra el diagrama del agente y identifica en el código fuente los lugares donde el programa aún puede descartar resultados obsoletos. Denomina la observación en la que se lleva la investigación a una etapa anterior. Registra en la descripción del defecto la secuencia de eventos y cómo se puede reproducir ese defecto.

## Cómo predecir el comportamiento del sistema si cambia el orden de los eventos {#agent-prediction-lab}

!!! principle "Principio de ingeniería"
    Las dos tareas en segundo plano pueden completarse en un orden diferente al orden en que se iniciaron. **Es necesario aclarar qué evento determina la validez del resultado, y determinar dónde el programa toma una decisión respecto a su aplicación.** No es posible determinar, a partir del tiempo que se tarda en recibir una respuesta, si la versión deseada de los datos fue procesada correctamente.

**¿Por qué es importante esto al trabajar con un agente?** Si el agente verifica solo una solicitud, entonces la prueba pasará bajo dos reglas diferentes: «Mostrar la última imagen recibida» y «Mostrar la imagen correspondiente a la última modificación». La verificación solo tendrá sentido cuando se obtengan respuestas diferentes para estas dos reglas.

**Cómo crear tu propio caso de prueba**

1. Determina qué constituye el resultado correcto. Para fines de previsualización, debes tener en cuenta el estado actual del documento abierto. En el caso del registro, puede ser necesario llevar un registro de todos los eventos que hayan ocurrido.
2. Elige dos operaciones que puedan realizarse simultáneamente. Determina el orden en el que se ejecutarán estas operaciones, y indica cómo difieren los resultados entre ellas.
3. Mantén el orden de ejecución igual, pero cambia solo el orden de finalización. Anota los estados esperados después de cada evento. Si el estado intermedio es visible para el usuario, no es suficiente comprobar solo uno de los resultados.
4. Pídele al agente que fije el orden de las respuestas en la prueba. Por ejemplo, el entorno de pruebas (harness) puede retener la primera respuesta hasta que llegue la segunda. Con retardos aleatorios cuesta más reproducir el fallo.

**Repasa el caso en papel.** Supón que un usuario modifica dos veces el diagrama `A`. Quedan en cola dos tareas para generar las vistas previas de las revisiones 7 y 8. El usuario tiene abierta la revisión 8 y el área de vista previa está en blanco. La aplicación no debe mostrar imágenes de revisiones anteriores. El agente propone mostrar cada imagen en cuanto llegue. Antes de leer la tabla, predice qué verá el usuario en cada uno de los dos órdenes posibles de llegada.

| Orden de las respuestas | Implementación propuesta | Lo que la pantalla debería mostrar: |
| --- | --- | --- |
| 7 primero, luego 8 | Aparece `A7`, seguido de `A8`. | Al principio, en blanco. Luego, `A8`. |
| 8 primero, luego 7 | Aparece `A8`, seguido de `A7`. | `A8` aparece y permanece en la pantalla. |

En el primer caso, si solo compruebas la imagen final, no detectarás que se mostró `A7` durante un instante. En el segundo, la vista previa queda desactualizada. Si solo hay un documento abierto, compara el número de revisión de la respuesta con el de la revisión actual justo antes de mostrar la imagen. Si lo compruebas solo al enviar la tarea, no detectarás los cambios posteriores.

!!! result-check "Cómo comprobar el resultado"
    Supón que el código del agente solo comprueba el número de revisión. El usuario pasa del documento `A` al `B`, que también está abierto en la revisión 8. ¿Qué respuesta tardía pasará la comprobación? El número de revisión de `A8` coincide, pero la imagen pertenece a otro documento. Comprueba tanto el identificador del documento como la revisión. Si la imagen depende del tema visual, averigua también cómo gestiona la aplicación un cambio de tema.
