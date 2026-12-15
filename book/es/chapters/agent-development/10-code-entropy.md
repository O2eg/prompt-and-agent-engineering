# Cómo controlar la entropía de la base de código {#agent-code-entropy}

!!! principle "Principio de ingeniería"
    Un agente puede resolver un problema local copiando en un módulo una versión simplificada de una función existente. **Antes de la modificación, pídele que localice dónde toma ya el sistema esa decisión. Después, comprueba cómo llega a ese punto cada cliente afectado.** Es más fácil corregir una discrepancia mientras solo una función dependa de la nueva implementación.

Imagina una aplicación de edición colaborativa con un editor web y un proceso de importación en segundo plano. Ambos admiten archivos de hasta 10 MB (en este ejemplo, 1 MB equivale a 1 048 576 bytes). Un agente añade al editor la opción de adjuntar archivos arrastrándolos a la ventana. La prueba con un archivo pequeño funciona. Una semana después, el equipo aumenta el límite a 20 MB. Un documento de 12 MB se puede importar y también cargar mediante el botón «Seleccionar archivo». Sin embargo, al arrastrar el mismo documento, el editor lo rechaza. ¿De dónde salió una tercera comprobación del tamaño permitido?

## Cómo complican las reglas duplicadas el siguiente cambio {#agent-entropy-signals}

**A veces se habla de «entropía del código» para describir cómo se acumulan las incoherencias y las dependencias innecesarias hasta que resulta difícil prever las consecuencias de un cambio.** En el ejemplo del editor web, el agente escribió el límite de tamaño de los adjuntos (10 MB) directamente en el código que gestiona los archivos arrastrados al editor. Cuando el equipo subió el límite a 20 MB, actualizó la configuración del servicio de carga y adaptó el formulario para que leyera el nuevo valor. Sin embargo, al arrastrar un archivo se seguía aplicando el límite anterior.

```{.text .ascii-diagram role="img" aria-label="Después de aumentar el límite a 20 MiB, el botón y la ruta de importación envían el documento al servicio. El controlador de arrastrar y soltar sigue aplicando el antiguo límite."}
Documento de 12 MiB
  Selector ---------+
                    +--> Servicio de carga (20 MiB) --> Aceptado
  Importación diferida +

  Arrastrar y soltar --> Validación del formulario (10 MiB) --> Rechazado
```

Pídele al agente que localice todos los puntos donde se puede rechazar un archivo por su tamaño. Buscar solo el nombre de una función dejaría fuera una comparación con un número de bytes, un límite en la configuración del servidor o una validación de la biblioteca de carga. Pídele que siga cada vía de subida hasta que se guarda el archivo. Para cada rechazo, debe indicar qué condición lo provoca, dónde se define el límite y qué mensaje recibe el usuario.

| Señal de advertencia durante la revisión | ¿Qué es necesario establecer antes de editar? |
| --- | --- |
| Se cambió una regla en varias tareas; cada vez, se trataba de un archivo diferente. | ¿Existe un límite común para todos los métodos de carga? O, por ejemplo, ¿existe un límite separado para las redes móviles? |
| Las funciones similares tienen nombres diferentes. Solo comparten algunas similitudes en su funcionamiento. | ¿Dónde se determina cuál es el tamaño permitido y dónde se elige el texto que describe los errores y las unidades de medida? |
| En la función general, existen parámetros llamados `from_dialog`, `from_drop` y `silent`. | ¿Qué combinaciones son permitidas? ¿Puede el servicio proporcionar una explicación para la negativa, y ¿puede cada cliente elegir cómo presentar esa explicación? |
| El nuevo «test» repite los cálculos realizados por la función que se está probando. | ¿Cómo determina la prueba la respuesta correcta, cuando hay un error en ambos lugares? |

Verifica el tamaño en el navegador. Así, el usuario puede ver de inmediato la razón del error y no esperará que se envíe el archivo en absoluto. El servicio debe verificar automáticamente los datos recibidos. Si existe un límite común para ambos componentes, asegúrense de acordar cómo el navegador obtendrá el valor actual y qué se mostrará cuando el servicio falla, después de cambiar la configuración. En la [guía de refactorización](#agent-entropy-refactor), un problema similar se resuelve dentro de un único programa. En este caso, dos módulos pueden llamar a una misma función.

!!! result-check "Cómo comprobar el resultado"
    En el entorno de pruebas, cambia el límite de tamaño en la fuente de configuración común. Prueba cada método de carga con un archivo del tamaño máximo y con otro que lo supere en un byte. Comprueba en cada caso la respuesta y si el documento quedó guardado. Repite ambas pruebas con solicitudes directas al servicio.

## Cómo reconocer la complejidad innecesaria {#agent-complexity data-edition-fallback="agent-entropy-signals"}

!!! principle "Principio de ingeniería"
    Supongamos que el agente propone realizar cambios con un «buffer». Para cada nueva forma de configuración, necesitamos manejar los problemas de depuración y las actualizaciones. **Especifica los requisitos que ya no serán aplicables cuando se elimine cada componente en disputa.** Así, podemos distinguir entre las responsabilidades necesarias y los preparativos para escenarios no verificados.

Si un agente sigue puliendo la misma función, [compara el beneficio del último cambio con su coste](#agent-diminishing-returns). Se habla de *sobreingeniería* cuando los objetivos del proyecto ya no justifican la carga de mantenimiento que se añade. El coste empieza en cuanto el equipo acepta el código. Alguien tendrá que entender qué ajuste prevalece, qué sucede si falla una operación y en qué orden actualizar los componentes. Incluso una función que nadie usa todavía puede complicar el próximo cambio.

**Cómo evaluar una propuesta, sea tuya o del agente.** Si tú le pediste al agente que añadiera compatibilidad con complementos, su plan de integración explica cómo cumplir el encargo. Aún queda por decidir si hacen falta esos complementos. [Evalúa tu decisión inicial](#agent-design-pressure) con los mismos criterios que aplicarías a una propuesta del agente.

1. **Describe el comportamiento mínimo que se requiere.** Indica qué puede recibir el usuario, y cualquier limitación que aún se aplique (por ejemplo, tamaño de los datos, tiempo de respuesta, capacidad de recuperación después de un fallo).
2. **Muéstrame el camino más corto a través del código existente.** Determina qué partes del comportamiento realmente faltan. Las dos funciones pueden tener nombres diferentes, pero ambas realizan la misma tarea.
3. **Compara las dos soluciones posibles cuando existen cambios idénticos en los requisitos.** Deja que el agente indique dónde se deben realizar los cambios en las reglas, cuántos componentes se deben producir juntos y qué debe ser probado. Ten en cuenta tanto las operaciones normales como los fallos.
4. **Establece una base para la expansión.** Si es más sencillo mantener la solución local, entonces documente qué evento provocará el retorno a la arquitectura original. Por ejemplo, ¿qué sucede cuando se introduce un segundo proveedor independiente del formato? Si la complejidad es realmente justificada, entonces preserve un ejemplo que explique esa complejidad.

**Ejemplo de un proyecto de sistema de informes.** Los usuarios necesitan que se exporten una tabla en formato CSV. El agente ofrece una lista de formatos disponibles para la conexión, así como la configuración de la tabla y las modificaciones que se pueden realizar en el código principal de la aplicación.

| Propuesta del agente | Qué pedirle | Cuándo tiene sentido la propuesta |
| --- | --- | --- |
| Añadir un sistema de complementos para admitir nuevos formatos | Compara una llamada directa a una función con la carga de un módulo externo. | Otros equipos necesitan añadir formatos sin publicar una versión nueva de la aplicación. |
| Guarda la configuración en una nueva tabla. | Averigua quién está cambiando las configuraciones y entre qué ejecuciones se deben guardar esos cambios. | Los diferentes usuarios mantienen sus propios conjuntos de columnas. El sistema de almacenamiento existente no soporta esta funcionalidad. |
| Cambia el núcleo para que sea compatible con la exportación. | Se indica qué datos no pueden ser obtenidos a través de la interfaz de software del kernel. | Para generar un informe adecuado, es necesario que los datos provengan de varios módulos. Solo el kernel puede proporcionar una visión consolidada de dichos datos. |
| Publicar únicamente archivos completamente redactados. | Muéstrelo qué pasa cuando una escritura falla a mitad de camino. | El consumidor recibe automáticamente cada archivo CSV que se genere recientemente. También puede leer los archivos que aún no están completados. |

Si la interfaz de software del kernel ya devuelve las filas deseadas, en un formato uniforme, y las configuraciones no se han guardado, entonces es suficiente utilizar un módulo de exportación local. Cuando se lee un archivo CSV por otro proceso automáticamente, es útil preparar el archivo completamente antes de hacerlo accesible para el destinatario. Este paso adicional ayuda a evitar ciertos errores, incluso cuando solo hay un usuario involucrado.

> Para cada nuevo módulo, nombre su función y sus consumidores. Indica qué ocurre si la interfaz de software del kernel se mantiene sin cambios. Compara la opción más simple con la propuesta, donde son necesarios los cambios en cuanto al número de lugares donde se realizan las modificaciones. Considera también las consecuencias de los fallos parciales. Indica por separado las suposiciones relacionadas con las funciones futuras.

!!! result-check "Cómo comprobar el resultado"
    En tu mente, elimina el registro de formatos y repite el análisis de la exportación en CSV. Luego, elimina también la etapa de preparación del archivo y asume que existen errores en los registros intermedios. Si en el primer caso solo se pierde la capacidad de conectarse a formatos que aún no están soportados, mientras que en el segundo caso el usuario recibe datos incompletos, entonces estas dos complejidades tienen valores diferentes.

## Cuándo iniciar el siguiente incremento y cuándo detenerse {#agent-entropy-routine}

!!! principle "Principio de ingeniería"
    Cada función nueva puede afianzar supuestos de las anteriores. **Antes de iniciar el siguiente incremento, verifica el resultado para el usuario, los límites de responsabilidad de cada módulo y la capacidad de las pruebas para detectar fallos.** Si un resultado depende de una suposición sin verificar, aclárala antes de que otro fragmento de código pase a depender de ella.

**Cuando la [parte de la funcionalidad que ya implementaste](#agent-spec-to-change) funcione de principio a fin, desde la acción del usuario hasta que se guarde el resultado, puedes seguir con el desarrollo.** Comprueba que los casos anteriores sigan funcionando y que el código respete las [reglas del proyecto](#agent-repo-instructions). Supón que ya has probado las dos formas de subir un documento al editor web, con el botón y mediante arrastrar y soltar. En ambos casos, el mismo servicio aplica el límite de tamaño y, si rechaza el archivo, la lista de adjuntos queda vacía. Puedes pasar al [siguiente paso](#agent-feature-milestones), la carga de varios archivos.

**Primero, estabiliza la versión actual.** Supongamos que el agente propone reutilizar el código que procesa un archivo para procesar una carpeta entera. Si las comprobaciones del tamaño de archivo se contradicen, resuelve antes esa discrepancia. Anota el identificador del commit y los cambios locales. Pide a otro agente una [revisión independiente](#agent-review-example) con instrucciones concretas.

> Sigue la carga de un mismo archivo adjunto por las dos vías. Indica qué componente fija el límite de tamaño, dónde se lee ese límite y qué sucede si se rechaza el archivo. Busca una prueba que detecte una discrepancia. En una copia de trabajo aparte, restablece el límite anterior en uno solo de los controladores y anota qué prueba falla y en qué aserción. Deja intacta la copia de trabajo principal.

Si una prueba sustituye la llamada al servicio por una respuesta fija, «Archivo subido», y comprueba el texto del botón, puede detectar fallos de visualización aunque nunca llegue a subir un archivo. Conserva esa prueba y añade una [comprobación independiente](#agent-independent-verification) de que el archivo adjunto existe. Tras la corrección, verifica las dos vías de carga. [Anota en el informe de revisión](#agent-review-decision) la versión del código y las comprobaciones que repetiste.

```{.text .ascii-diagram role="img" aria-label="Empieza la siguiente función después de verificar el nuevo escenario, los escenarios existentes y la arquitectura. Resuelva las dudas antes de continuar."}
  +--> ¿Funciona el caso nuevo desde la entrada hasta la pantalla?
  |    ¿Siguen funcionando los casos anteriores?
  |    ¿La prueba detecta el fallo en la copia de control?
  |    ¿Sigue la regla en el módulo acordado?
  |          |
  |          +-- todo sí --> Siguiente incremento
  |          |
  |          v no o hay dudas
  |    Pausar el desarrollo de funcionalidades
  |    Anotar la revisión y revisar el cambio
  |    Verificar los hallazgos y corregir los fallos
  |          |
  +----------+ repetir las pruebas
```

Si después de varias revisiones no puedes enumerar los consumidores afectados por un cambio en las reglas, [haz un inventario de esa parte del proyecto](#agent-system-inventory). Si no puedes anticipar qué sucederá cuando falle el servicio o se reintente la operación, [decide qué parte del desarrollo conviene pausar](#agent-pause).

**Amplía el alcance de las comprobaciones cuando se repita un problema.** Si ya ha fijado el mismo límite dos veces en diferentes lugares durante unos pocos cambios, pídele al agente que compare el historial de cambios, los puntos de falla y los resultados de las pruebas. Decidir qué comprobar a [Añadir al harness](#agent-harness-reuse) y si alguno [Las rutas de código no utilizadas permanecen](#agent-dead-code). Para un cambio de etiqueta aislado, la verificación del formulario en sí puede ser suficiente. La auditoría de todo el proyecto después de cada edición consume rápidamente el tiempo del equipo.

!!! result-check "Cómo comprobar el resultado"
    Identifica la solución que determina la siguiente etapa del desarrollo. En el caso de cargas basadas en grupos, esto implica manejar los errores que pueden ocurrir con un único archivo. Indica dónde se toma la decisión, cómo se verifica mediante ciertas pruebas, y qué será visible para el usuario. Además, discuta el comportamiento del grupo en caso de que algunos archivos no puedan ser cargados.

## Cuándo pausar el desarrollo para entender qué ha cambiado {#agent-pause data-edition-fallback="agent-entropy-routine"}

!!! principle "Principio de ingeniería"
    Las pruebas que se han realizado muestran el comportamiento en los casos verificados. La siguiente función puede reforzar la suposición de que algo no existe en las pruebas. **Suspende las partes dependientes del proceso de desarrollo si no se pueden justificar las consecuencias significativas de los cambios ya realizados. Indica claramente las condiciones bajo las cuales el trabajo puede continuar.**

Cuantas más funciones nuevas utilice una solución controvertida, más costosa se vuelve su actualización. Por ejemplo, si la carga de archivos está gestionada por una sola pantalla, el desarrollador puede cambiar la forma en que se procesan las solicitudes repetidas en un solo lugar. Después de agregar la sincronización en segundo plano y un cliente móvil, es necesario coordinar los intentos repetidos entre las tres partes involucradas. Por lo tanto, es especialmente importante probar el comportamiento del sistema antes de introducirlo para un segundo usuario.

**Cómo decidir cuánto revisar.** Si el cambio es local y sus efectos están claros, comprueba el escenario afectado. Si no está claro cómo afectará a otros componentes, investiga esa relación. Si los mismos fallos se repiten en varios componentes, reparte la revisión según los riesgos.

| Lo que notó el desarrollador | ¿Qué se debe pedir al agente que haga? | ¿Cuándo proceder? |
| --- | --- | --- |
| Después de editar el formulario, el esquema de almacenamiento cambió de manera inesperada. | Seguir el nuevo campo desde la entrada hasta la pantalla después de un reinicio. | Es evidente por qué es necesario preservar ese campo, o que no se permite cambiar el esquema en absoluto. |
| Uno de los problemas se resolvió durante el segundo intento. Ahora, también funciona con otro cliente. | Identifica todos los puntos de toma de decisiones y compara el comportamiento en esos momentos críticos. | Se ha determinado dónde se establecen las reglas, y cómo se verifica cada forma de referirse a algo. |
| Las pruebas también son exitosos, incluso cuando se devuelve un defecto conocido. | Verifica si la función modificada se llama, y qué resultados compara la prueba. | La comprobación revela este defecto en una copia separada del archivo. Se detecta después de que se han realizado las correcciones necesarias. |
| Los dos agentes proponen consecuencias diferentes para el envío reenvío del archivo. | Encuentra un requisito de consenso y muestra ambas secuencias de acciones. | El propietario de la función ha elegido un cierto comportamiento. Esto puede verificarse por el número de archivos que se han guardado. |

**Ejemplo de una solución para una pausa.** Después de un fallo en la red, el cargador vuelve a realizar la solicitud. El equipo quiere habilitar la sincronización automática de las carpetas, pero aún no saben si la segunda solicitud creará una copia del documento. Posponemos el envío automático. Se elige una versión del código original para que sea revisada por los agentes. Se encarga al primer agente que averigüe cómo el servicio reconoce las duplicaciones. Se encarga al segundo agente que verifique si la prueba considera válidos los documentos que se han guardado después de dos solicitudes. Mientras se realizan las comprobaciones, se pueden ajustar las firmas de forma independiente en la ventana donde se selecciona la carpeta.

Si el servicio ya asocia la repetición con la primera descarga, y ambas verificaciones confirman que el documento guardado es válido, entonces se procede a la sincronización. Si existen dos copias del documento, se acuerda una regla para las repeticiones, se corrige el procesamiento y se repite el mismo procedimiento. Si no hay datos disponibles, se registran las observaciones que faltan. Una nueva ronda de revisiones tiene sentido cuando se sabe qué hallazgos controvertidos necesitan ser verificados.

!!! result-check "Cómo comprobar el resultado"
    Expresar la solución en una sola frase. Por ejemplo: «El envío automático se detuvo. En la prueba, después de perder la respuesta y repetir el mismo proceso de carga, solo debería quedar un documento. Dos cargas separadas, tal como lo deseaba el usuario, deberían dar como resultado dos documentos». El segundo escenario evita cualquier corrección que pueda llevar a la creación de múltiples archivos idénticos.

## Ejercicio. Simplifica el código sin cambiar su comportamiento {#agent-entropy-refactor}

!!! principle "Principio de ingeniería"
    El soporte y el almacén pueden comparar el número de pedidos de la misma manera, pero es posible que muestren los resultados de forma diferente. **Se debe establecer una regla común para comparar los números. El formato de la salida debe ser determinado por cada módulo.** El equipo de soporte solo necesita conocer el estado de los pedidos. Para el etiquetado del almacén, es necesario mantener la ortografía original de los números.

**Para esta actividad**, toma una copia del archivo de trabajo [orders.py](#agent-order-example) y también los [cinco pruebas](#agent-regression-suite). Se requiere Python 3 y la utilidad `patch`. Trabaja dentro del directorio donde se encuentran los archivos. Para comparar los resultados después de cada modificación, aplica las correcciones en el orden `case.patch`, seguidas por `warehouse.patch`.

¿Qué operaciones deben cambiar a la vez? Los módulos de atención al cliente y de almacén pueden compartir `number_key(text)` para calcular la clave de comparación. En cambio, la etiqueta de envío debe conservar el número de pedido tal como se registró en caja, con los mismos espacios, mayúsculas y minúsculas. Por ejemplo, si buscas `b-04`, en la etiqueta debe aparecer `' B-04 '`. Escribe esa cadena tal cual en la prueba. Si usas la función que estás probando para calcular el resultado esperado, puedes repetir el mismo error a ambos lados de la comparación. [Sandi Metz sobre el peligro de abstraer demasiado pronto](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction)

!!! analogy "Analogía cotidiana"
    Imagina que buscas «MacDonald» en el catálogo de una biblioteca. Te interesa encontrar el mismo libro si escribes «macdonald». Para preparar el cartel de una exposición, en cambio, necesitas reproducir las mayúsculas de la portada. Si sustituyes el apellido original por la clave de búsqueda, pierdes esa información.

Guarda `warehouse.py` junto a `orders.py`. El programa de almacén busca un pedido para imprimir una etiqueta. Necesita tanto el número original como el estado. Al operador de soporte le basta con el estado.

```python
from orders import ORDERS


def warehouse_label(store, number):
    for order_store, raw_number, status in ORDERS:
        if order_store == store and raw_number.strip() == number.strip():
            return f"{raw_number}: {status}"
    return None
```

Ejecuta `python3 -c "from warehouse import warehouse_label; print(repr(warehouse_label('passage', ' a-17 ')))"`. La consulta del almacén devuelve `None`, aunque el equipo de soporte encuentra el pedido con los mismos datos. Ambas consultas eliminan los espacios de los extremos, pero solo la de soporte ignora las diferencias entre mayúsculas y minúsculas.

Antes de corregir el módulo del almacén, ejecuta `python3 -m unittest -v test_orders`. Las cinco pruebas pasan, aunque acabas de reproducir el fallo. ¿Qué función ponen a prueba?

**Corrige primero el comportamiento.** Guarda el parche como `case.patch` y ejecuta `patch -p0 < case.patch`. Ahora la consulta del almacén trata los espacios y las mayúsculas de la misma forma en ambos lados de la comparación.

```diff
--- warehouse.py
+++ warehouse.py
@@ -4,5 +4,5 @@
 def warehouse_label(store, number):
     for order_store, raw_number, status in ORDERS:
-        if order_store == store and raw_number.strip() == number.strip():
+        if order_store == store and raw_number.strip().casefold() == number.strip().casefold():
             return f"{raw_number}: {status}"
     return None
```

**¿Qué comprueban las cinco pruebas?** Vuelve a ejecutar `python3 -m unittest -v test_orders`. Las cinco pruebas siguen pasando. Todas ejecutan el comando de `orders.py` y ninguna llama a `warehouse_label`. Por tanto, sus resultados no bastan para saber si se ha corregido el fallo del almacén.

Antes de aplicar el segundo parche, repite el comando anterior con cada llamada de la tabla dentro de `repr`. Anota los resultados. Las comillas permiten distinguir el espacio inicial de `' B-04 '`. En la etiqueta, el espacio final queda justo antes de los dos puntos.

| Argumento para `repr` | Resultado esperado después de `case.patch` |
| --- | --- |
| `warehouse_label('passage', ' a-17 ')` | `'A-17: Enviado'` |
| `warehouse_label('depot', 'b-04')` | `' B-04 : En preparación'` |
| `warehouse_label('passage', 'b-04')` | `None` |

**Unifica la regla de comparación.** Guarda el segundo parche como `warehouse.patch` y aplícalo sobre el primero con `patch -p0 < warehouse.patch`. Usa la función `number_key` para comparar los números e imprime el número tal como figura en el registro.

```diff
--- warehouse.py
+++ warehouse.py
@@ -1 +1 @@
-from orders import ORDERS
+from orders import ORDERS, number_key
@@ -4,5 +4,6 @@
 def warehouse_label(store, number):
+    key = number_key(number)
     for order_store, raw_number, status in ORDERS:
-        if order_store == store and raw_number.strip().casefold() == number.strip().casefold():
+        if order_store == store and number_key(raw_number) == key:
             return f"{raw_number}: {status}"
     return None
```

Repite las tres llamadas en la tabla. El primer cambio arregló el error. El segundo debe conservar los tres resultados, incluidos los espacios en el número impreso en la etiqueta. Ahora solo se comparte la regla de comparación. Ambos módulos iteran sobre los pedidos. La posibilidad de fusionar cualquier otra operación depende de [los cambios que espera y el coste de la refactorización](#agent-growth-lab).

1. Anota en el registro de trabajo del agente, en `md_protocols/`, qué devuelven los módulos de soporte y de almacén al consultar los mismos pedidos. Prueba un número sin espacios, otro con espacios y un pedido de otra tienda. Anota por separado cómo aparece el número en el recibo y en la etiqueta del almacén.
2. Si el comportamiento ya es incorrecto, documenta el error y su corrección. Luego, aplica la regla acordada al sistema en su totalidad. Repite las verificaciones según sea necesario. Así, podrá distinguir entre los cambios intencionales en los resultados y las consecuencias de la aplicación de las reglas acordadas. [Definición de refactoring](https://martinfowler.com/bliki/DefinitionOfRefactoring.html)
3. Repite el proceso para cada usuario. Guarda el ejemplo, los resultados y la solución en su [Protocolo Markdown](#agent-work-journal) en `md_protocols/`. Si la combinación resultó en múltiples excepciones para diferentes usuarios, vuelve al problema y determina si sus responsabilidades realmente coincidieron.

!!! result-check "Cómo comprobar el resultado"
    Compara los resultados de la búsqueda antes y después de trasladar la regla a `number_key`. Al buscar `b-04` en Depot, el equipo de soporte debe ver «En preparación». El almacén también debe ver el número original `" B-04 "`, con los espacios de ambos extremos.

## Cómo comprobar que el código está en desuso antes de eliminarlo {#agent-dead-code}

!!! principle "Principio de ingeniería"
    Supongamos que una búsqueda en la fuente no encuentra ninguna llamada directa a esa función. **Antes de eliminarla, verifica qué elementos podrían llamarla por su nombre (por ejemplo, un cargador de plugins). Considera si se puede descubrir automáticamente o si se puede utilizar desde otro proyecto.** Un marco, una tarea programada o un proyecto externo podrían seguir utilizándola.

Una rama de código que nunca se ejecuta es un ejemplo de «código muerto». Otro es un cálculo sin efectos secundarios cuyo resultado nadie usa. Si una búsqueda de texto no encuentra llamadas directas, investiga cómo se ejecuta el código. Por ejemplo, en el [archivo de pruebas](#agent-script-parity) no hay ninguna línea que llame a `test_same_number_in_passage()`. Aun así, `unittest` encuentra automáticamente los métodos cuyo nombre empieza por `test`. [Cómo carga unittest los métodos de prueba](https://docs.python.org/3/library/unittest.html#unittest.TestLoader.testMethodPrefix)

!!! analogy "Analogía cotidiana"
    En casa, nadie recuerda cuándo fue la última vez que sacaron la llave del estante del pasillo. Resulta que, una vez al año, abren el armario donde se encuentran los medidores para comprobarlo. Antes de tirar la llave, es útil preguntar también a quienes vienen regularmente.

Mira cómo `unittest` descubre las pruebas por el nombre del método. Copia los `orders.py` y `test_orders.py` en un directorio separado. Ejecutar `python3 -m unittest -v test_orders`. La [Suite después de la aceptación](#agent-regression-suite) realiza cinco pruebas. Cambia el nombre de `test_spaces_in_passage_input` a `example_spaces_in_passage_input` y repite el comando. Las cuatro pruebas restantes pasan. Busca `test_same_number_in_passage` en la salida. La suite todavía prueba A-17 sin espacios, pero ya no comprueba la entrada con espacios en Passage. Restaurar el prefijo `test_` y confirmar que se ejecutan las cinco pruebas.

En cuanto al código de la aplicación, verifica también la registración de los controladores, los plugins, las importaciones públicas, las tareas programadas y los formatos antiguos que se soportaban. Intenta encontrar un escenario en el que la función ya no funcione después de ser eliminada (por ejemplo, abrir un archivo en un formato obsoleto). Si la función puede ser llamada por otro servicio, pídele al desarrollador de ese servicio qué funciones necesitan ser soportadas. Una vez que se determine qué debe hacerse y que el componente realmente no es necesario, elimínelo con una pequeña modificación y verifica nuevamente a través de los puntos de entrada habituales.

!!! result-check "Cómo comprobar el resultado"
    En una área separada de verificación, compara la lista de pruebas que se realizaron antes y después de eliminar la función. Verifica los programas que podrían haber llamado a esta función. Si hay algún servicio externo involucrado, pregunta a sus desarrolladores si utilizan esta función y qué tipo de respuestas esperan obtener de ella.


[Cómo revisar un cambio de forma independiente](#agent-cross-review)
