# Cómo gestionar con un agente el crecimiento de una base de código de 10 000 líneas a un millón {#agent-codebase-growth data-edition-fallback="agent-entropy-refactor"}

Imagina una aplicación de escritorio que exporta informes a Excel. El equipo quiere enviar el mismo informe de forma programada. Después de leer el código, un agente sugiere que se abra una ventana de la aplicación, se seleccione una pestaña y se simule un clic en un botón. ¿Cómo se vinculó la generación de archivos con la pantalla? ¿Es este el momento adecuado para separarlos?

**Uno de los signos de un problema estructural es la necesidad de modificar varias partes externas del programa para implementar una función.** Si se acepta la propuesta del agente, la tarea en segundo plano dependerá de las capacidades del dispositivo. El diseñador tendrá que mover el botón a otra pestaña, y es posible que la función de informes nocturnos ya no funcione.

Consideren tres ejemplos de cómo cambian las tareas a medida que aumenta el tamaño de la base de código. Este es un punto importante que hay que tener en cuenta al asignar tareas a los agentes.

- **Decenas de miles de líneas de código.** En una herramienta de compilación, un desarrollador podría conocer todo el proceso, desde la lectura de la configuración hasta la ejecución del compilador. Pídele al agente que trace ese proceso de principio a fin. Por ejemplo, que averigüe por qué una compilación local y una compilación en el servidor interpretan diferente los mismos parámetros de configuración.
- **Cientos de miles de líneas de texto.** En la aplicación, que cuenta con capacidades de edición, sincronización y búsqueda, un documento es procesado por varios subsistemas. Antes de cambiar el formato del documento, el agente necesita encontrar a todas las personas que leen y escriben datos. Esto incluye la restauración de datos desde copias de respaldo y la realización de indexaciones en segundo plano.
- **Un millón de líneas o más.** En una plataforma que cuenta con bibliotecas de clientes y extensiones provenientes de diversos equipos, algunos usuarios pueden encontrarse fuera del repositorio. El agente puede preparar un mapa de dependencias y un plan de transición, pero no es posible determinar qué versiones de la rama principal están actualmente en uso por los usuarios.

Los límites aquí son arbitrarios. Para la biblioteca, puede haber miles de consumidores independientes para cada diez mil líneas de código. En un gran monorepositorio, donde varias aplicaciones almacenan sus datos juntos, las correcciones a veces permanecen dentro de una sola función. Para determinar la escala del refactoring, es necesario averiguar **cuántas partes determinan un comportamiento, quiénes dependen de él, y si estas partes del sistema pueden actualizarse simultáneamente**.

## Cuándo refactorizar y cuándo seguir desarrollando funcionalidades {#agent-growth-timing}

!!! principle "Principio de ingeniería"
    Supongamos que el agente ha encontrado un módulo grande, y proponen dividirlo en varios archivos. **En primer lugar, identifica el cambio específico que se está viendo dificultad debido a la forma en que está organizado el módulo actualmente.** Basándose en este cambio, podemos determinar si dividir el módulo en archivos más pequeños realmente ayuda o no.

La **refactorización** se refiere a los cambios realizados en la estructura interna de un programa, manteniendo al mismo tiempo su comportamiento habitual. En el caso de las bibliotecas, esto puede implicar el retorno de valores y tipos de excepciones. En cuanto a las tareas en segundo plano, también es importante considerar los registros almacenados en la base de datos y el número de notificaciones enviadas. Si, después de mover el código, se envía una notificación dos veces, entonces simplemente tener valores devueltos que coincidan no es suficiente.

Considera tres solicitudes que deben ser presentadas al equipo responsable del desarrollo del editor de videos.

**"Cambiar el nombre del elemento de menú"** La definición del menú abarca dos mil líneas, pero la etiqueta se define en un solo lugar. Un cambio local es suficiente. Dividir el archivo agregaría trabajo de revisión y conflictos de riesgo con cambios simultáneos. Si ya le dijiste a un agente que lo dividiera, [Aclarar si es un requisito](#agent-design-brief). "Averigua qué cambios de menú requieren actualmente ediciones en varios lugares. Dividir el código en módulos es una opción a considerar

**«Añade la opción de exportar vídeo desde la línea de comandos».** Supón que el controlador del botón de exportación lee los campos de la ventana, elige los ajustes del códec e inicia la codificación. El agente propone copiar los dos últimos pasos en el comando de la terminal. A partir de entonces, cada ajuste nuevo del códec tendría que implementarse dos veces. Extrae la operación de codificación en una función con parámetros explícitos, comprueba que la exportación desde la ventana siga funcionando y después añade el comando.

**«Corrige la pérdida de audio al exportar».** En este caso tienes un fallo que corregir. Necesitas un vídeo corto que lo reproduzca y una prueba que compruebe si el archivo exportado conserva el audio. Si antes tienes que extraer una función para poder probarla, confirma que el fallo sigue siendo reproducible después de mover el código. Corrígelo en un cambio aparte. Así, quien revise el código podrá identificar qué modificación devolvió el audio al vídeo.

**Cómo elegir el momento adecuado.** Antes de desarrollar una nueva función, pídele al agente que le muestre qué soluciones deben repetirse. Durante el proceso de revisión, compara las predicciones con los cambios reales realizados. Si el trabajo implica frecuentemente los mismos módulos, vuelve a sus límites al planificar la próxima tarea. Cuando la transición afecta a múltiples aplicaciones desarrolladas de forma independiente, designe esa transición como un [plan de migración](#agent-growth-migration) separado.

!!! result-check "Cómo comprobar el resultado"
    Formula una predicción que puedas comprobar. Por ejemplo, «Bastará con modificar en un solo sitio la regla que elige el códec. Tanto el cuadro de diálogo como el comando de la terminal se limitarán a pasar los parámetros de exportación». Si lo único que propone el agente es reducir los archivos a cierto tamaño, pídele que busque en los últimos cambios un ejemplo de trabajo innecesario.

## Cómo usar el historial de Git para localizar código costoso de modificar {#agent-growth-history}

!!! principle "Principio de ingeniería"
    En un gran repositorio, incluso un módulo bien diseñado puede cambiar cada semana. **Observa con qué frecuencia cambia, por qué lo hace y qué ocurre como resultado de ese cambio.** Presta especial atención a los lugares donde el equipo sigue haciendo las mismas ediciones, donde se pasan por alto algunos problemas o donde se corrigen regresiones recurrentes.

Como ejemplo, tomemos un servicio para la edición colaborativa de documentos, que cuenta con un índice separado para la búsqueda de texto completo. Cuando un usuario edita un documento, el programa de fondo (el indexador) actualiza el texto del documento en el índice, así como la información sobre quién tiene permiso para acceder al documento.

En el mes en cuestión, el equipo completó 20 tareas. En 12 casos, el código de los documentos relacionados con la API se modificó. En 5 casos, el código del indexador también se modificó. En 4 de estos casos, ambos componentes se modificaron. Considera, desde qué perspectiva, el punto de vista del desarrollador al realizar su investigación.

- Si necesitas cambiar el **indexador**, entonces, en el pasado, cambiamos la API en 4 de cada 5 casos, lo que significa que en el 80 % de los casos.
- Si es necesario realizar cambios en la **API**, eso significa que es preciso modificar el índice en 4 de las 12 tareas. En otras palabras, esto representa aproximadamente el 33 % de las tareas que requieren modificaciones.

La **frecuencia de las modificaciones simultáneas** indica qué segundo módulo debe abrirse en la siguiente tarea. Con solo cuatro modificaciones simultáneas, todavía no es posible determinar qué componentes deben combinarse.

Supongamos que el agente ha realizado cambios en cada una de las cuatro tareas. En un caso, los desarrolladores cambiaron el nombre del paquete. En los otros tres casos, cambiaron las reglas relativas a la visibilidad del documento. La API determina quién puede abrir el documento, y el indexador decide quién tiene permiso para ver el título del documento en los resultados de búsqueda. Ahora, surge una pregunta específica: ¿Puede un usuario ver el título del documento que no está autorizado a abrir? La respuesta determinará qué partes de las reglas son realmente comunes.

**Cómo asignar tal análisis a un agente.** Limita la investigación a una sola operación y a un período durante el cual el equipo ha podido completar varias tareas similares. Pídele al agente que combine los commits relacionados con estas tareas o solicitudes de fusión. De lo contrario, diez correcciones para un defecto se convertirán en diez razones aparentemente independientes para realizar refactorizaciones. Separa el formateo, el renombrado y la actualización de los archivos generados del proceso principal.

> Analiza los cambios en los derechos de acceso a los documentos durante los últimos tres meses. Para cada tarea, indica dónde han cambiado los cálculos relacionados con la visibilidad en las funciones API y de búsqueda. Proporciona ejemplos de situaciones en las que alguna componente no se ha actualizado adecuadamente. Compara estos hallazgos con la versión actual del código. Incluye enlaces a los cambios realizados, e identifique a los usuarios que aún no han sido verificados. Deja el código original sin cambios.

En el informe, es útil ver también una explicación alternativa. Por ejemplo, el código relacionado con la API y el indexador se cambió simultáneamente, ya que los desarrolladores agregaron nuevos campos al formato de eventos común. Si ambos componentes utilizan la misma biblioteca de control de acceso, combinarlos podría complicar su proceso de desarrollo independiente.

!!! result-check "Cómo comprobar el resultado"
    Para un candidato que es responsable de la refactorización, encuentra las tareas anteriores que implicaban la repetición de acciones por parte del desarrollador. Identifica los lugares en el código actual donde esta misma acción debe repetirse. Si el equipo ya ha trasladado esta regla a una biblioteca durante este tiempo, las estadísticas históricas describirán el estado anterior del sistema.

## Cómo detectar código redundante sin fusionar reglas distintas {#agent-growth-duplicates}

!!! principle "Principio de ingeniería"
    La búsqueda de líneas similares permite identificar fragmentos copiados. Sin embargo, puede pasar por alto dos formas diferentes de llevar a cabo la misma operación. **Presta atención al lugar donde se toma la misma decisión y a cómo estas implementaciones interactúan entre sí**. Luego, encuentra una situación en la que las diferencias entre ellas estén justificadas.

Consideremos tres casos en los que es necesario que el agente determine por qué diferentes partes del programa realizan acciones similares.

**Una misma operación se repite varias veces.** Supongamos que una tarea en segundo plano sube un archivo a un servicio de almacenamiento en la nube. La cola permite hasta tres ejecuciones de la misma tarea, incluida la primera. En cada ejecución, la biblioteca cliente puede hacer hasta tres intentos de envío, incluido el primero. Si el error da lugar a reintentos en ambos niveles, la biblioteca puede hacer hasta `3 × 3 = 9` intentos de subir un solo archivo. Esa cifra no indica cuántas solicitudes recibió el servicio. Por ejemplo, la conexión podría cortarse antes de enviar la solicitud.

**¿Cómo puede el agente detectar los dos mecanismos de reintento?** El código de la cola y el de la biblioteca pueden ser muy distintos. Pide al agente que contraste la configuración de los reintentos con los registros de actividad. Busca en el registro de la cola todas las ejecuciones de una misma tarea por su identificador. Para cada ejecución, cuenta los intentos de envío en el registro de la biblioteca cliente. Varias ejecuciones de la misma tarea indican que la cola la volvió a lanzar. Varios intentos en una misma ejecución indican que la biblioteca repitió el envío.

Ambos mecanismos pueden ser útiles. La biblioteca se encarga de los cortes de conexión breves y la cola permite reanudar la tarea tras una interrupción prolongada. Acuerda con tu equipo un límite de tiempo y otro de intentos para la tarea completa. Comprueba qué ocurre si el servicio acepta el archivo, se pierde la confirmación y el cliente vuelve a enviarlo.

**La misma condición puede tener diferentes propósitos.** El editor verifica el tamaño del archivo antes de enviarlo, y explica de inmediato al usuario por qué el archivo es demasiado grande. El servidor también verifica los límites al aceptar archivos, incluso aquellos provenientes de otros clientes. Eliminar uno de estos controles podría empeorar la retroalimentación o dejar algunas solicitudes sin un control adecuado. Se puede acordar la fuente de los valores límite y mantener ambos controles activos.

**La función común se ha convertido en una fuente de dependencias innecesarias.** Supongamos que existe una función común para formatear las fechas en una aplicación. Inicialmente, esta función se utilizaba en dos pantallas. Más tarde, se añadieron modos como `for_csv`, `for_log` y `for_filename`. El formato de la fecha en la pantalla debe tener en cuenta el idioma del usuario. El registro debe almacenar un único marcador temporal, mientras que el nombre del archivo debe ser válido en el sistema de archivos. Cuando se cambian los ajustes regionales, los desarrolladores ahora tienen que verificar todas las combinaciones de flags. A menudo es más sencillo dividir el formato según el propósito, y mantener la función común únicamente para manejar la situación actual.

**¿Qué más debería asignarse al agente?** Al analizar una larga cadena de llamadas, se debe pedir a cada nodo que especifique qué datos procesa, qué garantías ofrece y a quién se refiere. La función interna que simplemente redirecciona la llamada a un único cliente puede, en algunos casos, eliminarse. Dicha función de una sola línea, bajo su antiguo nombre público, todavía puede mantener la compatibilidad con las extensiones externas.

!!! result-check "Cómo comprobar el resultado"
    Describe qué debería cambiar al eliminar la posible duplicación y qué comportamiento debe conservarse. Por ejemplo, simula el mismo corte prolongado antes y después de cambiar la política de reintentos. Comprueba en el registro del cliente si se redujo el número de intentos de envío y verifica que el archivo se suba correctamente al restablecerse la conexión. Si el agente no ha probado qué ocurre cuando se pierde la confirmación, ese riesgo sigue pendiente.

## Cómo dividir un módulo y gestionar sus dependencias {#agent-growth-boundaries}

!!! principle "Principio de ingeniería"
    Supongamos que, después de dividir el archivo grande, el desarrollador todavía tiene que modificar cinco módulos para realizar un solo ajuste. **Agrupa el código según las razones de los cambios, y determina qué detalles de implementación pueden ser ocultos del resto del sistema.** Esto ayuda a mantener las operaciones que necesitan ser modificadas sincronizadas.

La **coherencia interna del módulo** indica cuán estrechamente relacionadas están las diversas funciones que lo componen, en términos de su propósito. Por ejemplo, el cálculo de las sumas totales y el redondeo de los valores individuales deben realizarse de acuerdo con los estándares de información financiera. Cambiar el color del botón de descarga no tiene ningún impacto en estos estándares.

**Para estimar el acoplamiento entre dos módulos, pregúntate cuántos detalles de uno necesita conocer el otro para utilizarlo.** Si el generador de informes recibe el objeto que representa toda la ventana de la aplicación, puede consultar la pestaña activa, los elementos seleccionados y la configuración de la tabla. Aunque solo haya una llamada entre ambos módulos, esa dependencia dificulta reutilizar el generador de informes.

**Ejemplo de exportación de informes.** En una aplicación de escritorio, el controlador del botón lee el rango de fechas del formulario, exporta los datos, calcula los resultados y guarda el archivo en un archivo Excel. Para exportar informes de acuerdo con un cronograma, se requieren casi las mismas acciones. El proceso en segundo plano no tiene el formulario abierto. Este requisito ayuda a determinar dónde establecer los límites para el proceso.

```{.text .ascii-diagram role="img" aria-label="Inicialmente, la ventana de la aplicación se encarga de todo el proceso de exportación. Después de la separación, la ventana y el planificador llaman a una operación que recupera los datos, calcula los totales y escribe el archivo."}
Antes de separar el módulo
Botón -> Leer campos -> Leer datos -> Calcular -> Archivo
Tarea en segundo plano  ¿De dónde obtiene el formulario?

Tras la separación
Diálogo de la app ---+
                     +--> Parámetros ---------> Generar informe
Planificador --------+                            |
                                                  v
                                     Datos -> Cálculo -> Archivo
```

La ventana recopila los parámetros del formulario, mientras que el programador los lee de la tarea guardada. En ambos casos, la preparación del informe implica la selección de un período, departamentos y moneda. Este proceso genera un archivo listo para su uso. La aplicación ofrece la opción de guardar este archivo en el disco, y la tarea en segundo plano envía el archivo al servicio de correo electrónico. El acceso a los datos se verifica para el usuario bajo cuyo cuenta se realiza la operación de exportación, incluso durante las ejecuciones programadas.

**Cómo elegir los límites para la transferencia de código.** Pídele al agente que describa los datos de entrada, los resultados de salida y las acciones externas relacionadas con cada operación. Por ejemplo, la redacción de documentos o el envío de correos electrónicos. Luego, verifica la división propuesta en varios cambios independientes.

| Tarea futura | Dónde esperas hacer el cambio | Cómo identificar los límites de un módulo deficiente |
| --- | --- | --- |
| Sustituye el selector de rango de fecha por dos campos de fecha. | En el diálogo de rango de fechas | Esto también requiere un cambio en la forma en que se calculan los totales. |
| Cambia la forma en que el informe redondea los valores. | En el cálculo de los totales | El código de la ventana y el planificador, por separado, redondean las mismas cantidades. |
| Añadir la exportación a CSV | En la generación de archivos y la selección del formato | En el segundo formato, es necesario copiar las solicitudes relacionadas con los datos y las fórmulas. |

**Cómo separar el código por etapas.** Primero, pídele al agente que aísle el cálculo de los totales dentro del módulo actual y lo compruebe con informes cuyos importes ya conoces. Después, que traslade el cálculo a un módulo aparte sin cambiar la forma de invocarlo desde la ventana. Cuando se pueda generar el archivo sin abrir la ventana, conecta el programador de tareas. Este orden facilita localizar los fallos. Si los totales cambian en el primer paso, ya sabes que el problema es anterior a la integración con el programador.

**Cómo leer el gráfico de dependencias.** En este gráfico, los vértices representan los módulos, y la flecha que va de A a B indica que A utiliza B. Si el resultado final depende de veinte módulos, es necesario pedirle al agente que encuentre todos los lugares en los que esta función se llama, antes de cambiar los parámetros o los resultados del cálculo. Si el propio cálculo depende de estos veinte módulos, es necesario entender por qué cada uno de ellos es necesario para el cálculo. La dependencia con las reglas de redondeo es sencilla. Sin embargo, la dependencia con el cliente de correo requiere una explicación más detallada.

**Cómo surgen las dependencias.** El módulo de ventana llama al generador de informes, y el generador de informes importa el módulo de ventana para leer la moneda actual. Ahora, para verificar los cálculos, es necesario cargar el módulo de interfaz gráfica de la aplicación. Si la moneda se pasa como un parámetro explícito, entonces la dependencia inversa desaparece. Sin embargo, si ambas partes intercambian casi todos sus estados internos durante cada modificación, entonces vale la pena verificar la hipótesis opuesta. Es posible que una de las responsabilidades haya sido dividida entre ellos demasiado pronto.

**¿Qué relaciones puede omitir el agente?** Consideremos tres ejemplos de dependencias entre módulos que no importan entre sí. La exportación de datos de fondo lee una columna directamente desde la tabla del módulo vecino. El controlador de eventos «El archivo está listo» asume que el archivo ya está disponible para su descarga. La nueva versión de la aplicación espera un campo que no existe en la antigua API. En estos casos, son necesarias diferentes comprobaciones: consultar la tabla, reproducir los eventos en un orden diferente y comparar las versiones funcionales del cliente y del servidor.

Separar un servicio dedicado implica llamadas de red adicionales, versiones separadas y escenarios de disponibilidad distintos. Si el equipo simplemente necesita ejecutar una operación desde la ventana de trabajo, en un momento programado, entonces un módulo regular es suficiente. Vale la pena discutir la posibilidad de crear un servicio separado para la generación de informes, ya que esto requiere recursos significativos, necesita ser escalado y debe estar disponible de forma independiente de la aplicación.

!!! result-check "Cómo comprobar el resultado"
    Pídele al agente que le indique qué módulos deben cambiarse al reemplazar la forma en que se seleccionan las fechas. Si el período aún puede especificarse utilizando dos fechas, entonces reemplazar el calendario por dos campos de entrada debería mantener el mismo funcionamiento del planificador y el cálculo de los resultados, como antes. Además, verifica la situación opuesta: cualquier cambio en la fórmula debe reflejarse en ambos informes de manera igual.

## Cómo saber si ha merecido la pena refactorizar {#agent-growth-lab}

!!! principle "Principio de ingeniería"
    La eliminación de miles de líneas de código aún no indica si el proceso de desarrollo se ha vuelto más simple. **Es necesario evaluar por separado la preservación del comportamiento del sistema, el coste del proceso de migración real y la complejidad de los cambios posteriores**. Cada evaluación requiere sus propias pruebas o datos para su realización.

**¿El comportamiento del programa sigue siendo el mismo?** Supongamos que un equipo mueve el análisis de configuración de dos aplicaciones a una biblioteca compartida. Uno lee un archivo y el otro lee variables de entorno. Ambos interpretan `30s` como 30 segundos. Cuando faltaba la configuración, uno usaba 30 segundos y el otro desactivaba el tiempo de espera. Si ambos usan ahora el mismo tiempo de espera predeterminado, la refactorización cambió su comportamiento.

Para detectar este problema, proporcione ejemplos de agentes para cada persona que llama. Además de un valor ordinario como `30s`, prueba una configuración faltante, una cadena vacía, cero y una unidad de tiempo desconocida. Establece lo que cada aplicación promete a sus usuarios en cada caso. Si la prueba calcula el valor esperado con la misma biblioteca nueva, el mismo error puede afectar tanto al resultado real como al valor esperado.

**¿Se ha vuelto más barato cambiar las reglas?** Supongamos que el siguiente requisito es permitir que el tiempo se represente en minutos, por ejemplo, `2m`. Anteriormente, era necesario modificar el código para procesar cada línea de texto en cada aplicación. Después de la migración, es suficiente modificar solo una función de la biblioteca, y luego probar ambas aplicaciones. Así, cada aplicación sigue eligiendo su propio valor predeterminado. Lo único que permanece igual es la interpretación del valor pasado.

**¿Cuándo se recupera la inversión?** Usemos cifras hipotéticas para una primera estimación. El equipo invirtió 12 horas en la migración, las pruebas y la revisión. Un cambio que antes llevaba 5 horas ahora lleva 3, incluido el tiempo necesario para actualizar las dos aplicaciones. Al ahorrar dos horas por cambio, se recupera lo invertido en `12 / (5 − 3) = 6` cambios de este tipo.

Si solo se espera que se realice una tarea similar durante el resto de la vida útil del producto, es difícil justificar el ahorro de tiempo en este caso. Sin embargo, si existen discrepancias en los ajustes, lo cual ya ha causado la interrupción del procesamiento de datos, entonces reducir el riesgo de futuras fallas podría ser una razón suficiente para trasladar el proyecto a otro lugar. Este riesgo debe ser tomado en consideración por separado. Reevalúa el tiempo necesario para realizar esta tarea, basándose en varias tareas ya completadas, teniendo en cuenta los costes involucrados en la coordinación y liberación de toda la biblioteca.

**¿Ha cambiado la velocidad de entrega?** Supongamos que, después de mover las reglas a la biblioteca, el equipo dedica cinco horas-persona a realizar los cambios, en lugar de ocho. Ahora, la entrega necesita ser aprobada por otros dos equipos, y el cliente espera tres días en lugar de uno. Para estimar la cantidad de trabajo involucrado, suma las horas de trabajo de todos los participantes. Para determinar cuándo recibirá el cliente los resultados, compara el tiempo en el calendario desde el inicio de las tareas hasta que se complete la entrega, incluyendo el tiempo de espera para la aprobación.

**Instrucciones para el agente revisor**

> Compara las versiones antes y después de que la configuración de la biblioteca fuera marcada. Determina qué soluciones ahora se manejan en un solo lugar, y cuáles permanecen bajo las aplicaciones. Verifica los valores por defecto a través de los puntos de entrada de ambas aplicaciones. Para agregar una nueva unidad de tiempo, indica los cambios en el código fuente, las pruebas y las dependencias. Separa los resultados reales de los costes proyectados.

!!! result-check "Cómo comprobar el resultado"
    Después de que se realicen los próximos cambios, compara las predicciones con los resultados reales. Si una sola corrección en la biblioteca requiere una coordinación extensiva y el lanzamiento simultáneo de varias aplicaciones, incluye esos costes en los cálculos. Un menor número de correcciones en el código fuente puede estar relacionado con un lanzamiento más costoso.

## Cómo distinguir los requisitos de compatibilidad con versiones anteriores de los restos de un prototipo {#agent-growth-legacy}

!!! principle "Principio de ingeniería"
    En el prototipo, podían existir tres formas de abrir el documento. Durante el proceso de refactorización, el agente puede conservar todas las tres métodos y transferir sus limitaciones a la nueva arquitectura. **Para cada uno de los métodos antiguos, se debe determinar quién los utiliza, qué datos dependen de ellos y qué parte del sistema el equipo se ha comprometido a mantener.** Estos tres criterios de compatibilidad se verifican por separado.

La compatibilidad con versiones anteriores es necesaria cuando una nueva versión debe seguir funcionando con los clientes o datos existentes. Esta obligación puede mantenerse incluso sin que se realicen llamadas actuales. Por ejemplo, un usuario abre el informe archivado una vez al año, y el registro de las solicitudes se mantiene durante un mes. En este caso, la clase interna que anteriormente leía el informe puede ser reemplazada, siempre y cuando la nueva implementación lea correctamente todas las versiones del archivo que son compatibles.

**Pasar de un prototipo a un sistema que pueda ser mantenido**

1. **Enumera los comportamientos que son visibles fuera del sistema.** Pídele al agente que encuentre los puntos de entrada (APIs, comandos y importaciones de archivos), los formatos de datos almacenados y las tareas en segundo plano. Solicita un ejemplo de entrada o solicite uno por cada elemento.
2. **Compara las fuentes de información.** Verifica los lugares en los que se realizaron llamadas en el código, las versiones lanzadas de los clientes, la documentación, los registros durante un período específico de tiempo, y los acuerdos con los propietarios de las integraciones. Indica qué solicitudes no están cubiertas por los registros.
3. **Decisiones separadas con respecto a la lectura, escritura y almacenamiento de datos.** Puede dejar de crear archivos en el formato anterior y continuar abriendo archivos. Abandonar el antiguo API no significa necesariamente que los datos deban eliminarse.
4. **Selecciona una ubicación para el resto de los datos que necesitan compatibilidad.** Si el formato antiguo puede convertirse al nuevo formato sin pérdidas, entonces marque ese punto de conversión como la ubicación de entrada. En este caso, el módulo principal seguirá teniendo una única representación del documento. Si los datos antiguos carecen de ciertos valores necesarios, entonces coordine el comportamiento en tales casos.
5. **Determina las condiciones necesarias para la eliminación.** Anota quiénes deben aprobar esta decisión, qué pruebas deben realizarse y cómo se puede restaurar la funcionalidad en el caso de que se descubra un usuario olvidado. Si no hay suficiente información, deja el asunto abierto y limita los cambios a las partes del proyecto que ya han sido aprobadas.

**Se trata de una revisión del prototipo del editor.** El equipo se está preparando para el primer lanzamiento comercial, después de varias implementaciones piloto.

| Lo que encontró el agente | Lo que el equipo confirmó: | Decisión del equipo |
| --- | --- | --- |
| Antiguo punto de acceso de la API para abrir un documento | Una instalación piloto se actualiza solo una vez por trimestre. | Mantén la misma dirección de la API para esta instalación. Acuerden una fecha para la transición. |
| `pageWidth` en archivos más antiguos | El acuerdo asegura que los archivos sean abiertos. El ancho de estos archivos se especifica en milímetros. | Léela cuando la importe, y verifica el tamaño de la página después de la conversión. |
| Cambio al modo de demostración | Se utilizó únicamente en el entorno de prueba interno. El entorno de prueba está desactivado, y este modo no se incluyó en el proceso de entrega. Además, no generó datos propios. | Suprime el código después de verificar la construcción y ejecutar el modo regular. |
| Una importación programada cada noche utiliza el comando anterior. | No hay llamadas en el repositorio. El equipo de ejecución aún no ha verificado los horarios externos. | Guarda el comando hasta que verifique los horarios. |

> Antes de transferir el código, enumere los comportamientos que los usuarios de las versiones anteriores verán. Para cada restricción, especifica a qué consumidores o datos se les debe preservar, así como cualquier confirmación y espacio necesario en la información. Propón una manera de preservar los comportamientos necesarios más allá del módulo principal. No elimines nada por ahora.

!!! result-check "Cómo comprobar el resultado"
    Abre una copia no idéntica del documento de archivo en la versión compatible. Compara los tamaños de las páginas antes y después de la transformación. Verifica el nuevo documento por separado. Si fue necesario agregar una verificación de la versión del archivo en todas las operaciones de dibujo para poder leer los datos antiguos, entonces reconsidere dónde se debe realizar la transformación.

## Cómo coordinar la migración de un formato de datos entre varios equipos {#agent-growth-migration}

!!! principle "Principio de ingeniería"
    Supongamos que el equipo de servicio ya ha adoptado el nuevo formato de datos, mientras que algunos usuarios todavía utilizan una versión antigua de la aplicación. **Divide la migración en etapas compatibles, para que puedan ser lanzadas y probadas de forma independiente.** Un error en un cliente no debería obligar a que todas las aplicaciones se desconecten al mismo tiempo.

En un sistema grande, la complejidad de la migración a menudo implica límites en la responsabilidad. Los desarrolladores de la plataforma cambian el formato de los eventos, mientras que el equipo de análisis los procesa en segundo plano. Los autores de las extensiones externas actualizan su código según su propio cronograma. Incluso una búsqueda completa en el repositorio no revelará todas las extensiones instaladas.

**Ejemplo de cambio de formato.** El servicio de colaboración publica un evento relacionado con la edición de documentos. Anteriormente, el campo `author` contenía el nombre mostrado. Ahora, se requiere un identificador estable para el autor para crear un historial de cambios. Dos personas diferentes pueden tener el mismo nombre, y una persona puede cambiar su nombre. No es posible restaurar el identificador solo desde la cadena de nombres.

Si reemplazamos el campo `author` con un objeto, aquellos clientes que esperan este campo se verán afectados. Si los clientes antiguos aceptan campos desconocidos, se puede mantener el campo `author` activo durante el período de transición, y agregar un campo separado llamado `author_id`. Si algún cliente se niega a aceptar campos desconocidos, será necesario actualizar su manejo de datos o ofrecer una nueva versión del formulario a través de un canal separado.

```{.text .ascii-diagram role="img" aria-label="Los eventos antiguos contienen únicamente un nombre. Durante la migración, los eventos incluyen tanto un nombre como un ID. Se debe actualizar a los lectores gradualmente. Es necesario verificar la compatibilidad y realizar un rollback antes de eliminar el campo antiguo."}
Evento anterior         author
                          |
Formato de transición   author + author_id
                          |
           +--------------+---------------+
           v              v               v
      Cliente web     Analítica      Extensiones
           |              |               |
           +--------------+---------------+
                          v
          ¿Se probaron los datos históricos y la reversión?
          ¿Alguien sigue usando author?
                          |
                          v
           Decidir hasta cuándo admitir author
```

**Cómo asignar tareas entre los agentes.** Indica la versión del esquema del evento, las revisiones de los repositorios, y varios métodos reales para procesar datos. Asigna a un agente para encontrar a todos los editores de eventos, a otro agente para verificar la lectura en las aplicaciones, y a un tercer agente para investigar las tareas en segundo plano y procesar nuevamente los datos históricos. Para un equipo pequeño, estas tareas pueden ser manejadas secuencialmente por un solo agente. Los resultados pueden ser fácilmente resumidos para los consumidores.

| Consumidor de eventos | Lo que comprueba el agente | ¿Qué es necesario establecer antes de cambiar? |
| --- | --- | --- |
| Cliente web | Mostrar el nombre, con o sin el parámetro `author_id`. | ¿Qué versiones del cliente todavía están disponibles para los usuarios? |
| Análisis | Leer sobre eventos pasados mientras se vuelven a calcular las estadísticas de forma completamente nueva. | Cómo manejar las entradas en las que el identificador es desconocido |
| Extensión externa | El comportamiento de la versión publicada cuando aparece un nuevo campo | ¿Qué versiones se han instalado realmente, y cuál es el período de soporte para esas versiones? |

**Cómo activar la transición.** Primero, verifica cómo los lectores existentes manejan el nuevo formato, y cómo los nuevos lectores manejan los datos antiguos. Luego, actualiza a un usuario. Compara los resultados con los resultados esperados para el mismo conjunto de eventos. Por ejemplo, para fines de análisis, verifica a dos usuarios con el mismo nombre, y los registros que no tienen un identificador. Para comparar los procesos de envío de notificaciones, separa el proceso de envío; de lo contrario, un usuario podría recibir dos mensajes.

**Cómo detener la transición.** Si, después de actualizar los datos de análisis, todos los eventos antiguos que no tienen un identificador terminan en el perfil de un autor ficticio, entonces se debe detener la traducción de los datos de los demás usuarios. Se guarda el ejemplo y se verifica si la versión anterior de los datos de análisis aún puede leer los eventos ya registrados. Simplemente, revertir la aplicación no corregirá los agregados incorrectos que se han guardado. Puede ser necesario calcular nuevamente los eventos originales por separado.

**¿Cuándo se puede retirar el formato anterior?** Una semana sin incidencias de soporte dice poco sobre una tarea que se ejecuta una vez al mes. Revisa el calendario de ejecución, los registros de un ciclo completo, las versiones compatibles y los compromisos con desarrolladores externos. Dejar de escribir el campo `author` en eventos nuevos y dejar de leerlo en los registros históricos son dos decisiones distintas. Puede que dentro de un año aún necesites el formato antiguo para restaurar una copia de seguridad.

!!! result-check "Cómo comprobar el resultado"
    Para cada usuario, busca en el plan de migración una versión funcional, un resultado de la comprobación de compatibilidad, condiciones para detener el uso y métodos para restaurar el sistema. Si el agente solo ha examinado el código fuente actual, ten en cuenta que las versiones del software para los usuarios todavía son desconocidas. Antes de desactivar el formato antiguo, determina quién puede confirmar que su soporte ya ha terminado.

## Cómo verificar las decisiones de arquitectura en las comprobaciones del proyecto {#agent-growth-checks}

!!! principle "Principio de ingeniería"
    Supongamos que el agente se dio cuenta de que se utilizaba el acceso directo a las variables de entorno en varios scripts antiguos. El agente replicó este enfoque en el nuevo módulo. **Muéstrale al agente cómo obtener los ajustes de configuración a través de la función de configuración general del módulo. Además, agrega una comprobación automática que detecte cualquier nueva forma de manejar este problema.** Así, las excepciones antiguas ya no servirán como ejemplos para las funciones futuras.

**Ejemplo de una regla arquitectónica.** En el proyecto, existe un módulo de configuración que combina los valores provenientes del archivo, las variables de entorno y los parámetros de inicio. El argumento de la línea de comando tiene prioridad. Por ejemplo, si la variable de entorno `WORKERS=4` está configurada, y al ejecutar la tarea en segundo plano, el desarrollador especifica `--workers 8`. Si la tarea lee directamente la variable, se ejecutarán cuatro procesos de trabajo en lugar de ocho.

La tarea en segundo plano ignoró el módulo de configuración general e ignoró el parámetro `--workers 8`. Hay dos comprobaciones que deben realizarse. Una de ellas detectará si las variables del entorno se leen directamente, y la otra mostrará cuántos procesos recibirá el usuario.

| ¿Qué se debe conservar? | Una comprobación adecuada | Lo que la comprobación no puede demostrar |
| --- | --- | --- |
| Solo el módulo de configuración lee las variables de entorno de forma directa. | Análisis estático de las llamadas a las funciones de lectura de entorno que se encuentran en el código de la aplicación. | Que el módulo de configuración haya elegido el valor correcto. |
| Un argumento de línea de comando explícito tiene prioridad. | La prueba ejecuta el programa con diferentes valores para uno de los parámetros, tanto en el entorno como en la línea de comando. | Todos los demás puntos de acceso también utilizan el mismo módulo común. |
| La antigua solución ya no funcionará con otro nombre. | Un revisor independiente monitorea el proceso de configuración desde la fuente hasta la implementación real. | Que encontraste todo tipo de caminos posibles para llevar a cabo la ejecución. |

**Cómo introducir una regla en un proyecto de larga duración.** Supongamos que existen dos scripts antiguos que aún permiten el acceso directo al entorno. Definir las excepciones permitidas basándose en el nombre del módulo, la ubicación donde se produce la llamada y los ajustes que se leen. Para cada excepción, especifica quién puede eliminarla con qué cambios. Si uno de los scripts se corrige y un nuevo módulo añade su propia manejo, el número de infracciones seguirá siendo dos. Al comparar las listas, se podrá determinar qué excepción específica se ha introducido.

Antes de aplicar la regla a otro paquete, [compara sus requisitos con los de la implementación de referencia](#agent-rule-exceptions). Por ejemplo, puede que el script de configuración inicial se ejecute antes de instalar la biblioteca compartida. Averigua cómo recibe sus parámetros y si la regla del equipo se aplica también a ese script.

**Lo que se debe dejar para el próximo agente.** En el archivo `AGENTS.md`, nombre la función pública para leer la configuración, muestra cómo llamarla e incluya el orden de verificación. Añade también un análisis de dependencias repetibles y pruebas de la precedencia de las configuraciones en el proceso de integración continua antes de fusionarlos. Si los agentes investigan con frecuencia discrepancias similares, [convierta los pasos de investigación y verificación en una habilidad](#agent-skills).

!!! result-check "Cómo comprobar el resultado"
    Pídele al agente de revisión, en una copia separada del proyecto, que devuelva la lectura directa de las variables de entorno. Verifica si el informe de análisis indica un nuevo enfoque. Luego, restaure la invocación correcta y cambia únicamente el orden de selección de los valores dentro del módulo de configuración. Ahora, la prueba de comportamiento debería poder detectar los errores. Así, quedará claro contra qué regresiones cada prueba está protegiendo.
