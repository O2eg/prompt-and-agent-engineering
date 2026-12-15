# Cuando un agente llama a un servicio externo {#agent-external-tools}

!!! principle "Principio de ingeniería"
    «Descubra por qué la construcción falló». Esto podría significar leer los registros de actividad, ejecutar nuevamente la tarea de control de integración o cambiar la configuración del proyecto. **Decide qué acciones necesita el agente, cuál identidad utiliza cada llamada y dónde el sistema verifica los permisos para los recursos específicos.** Una solicitud bien formulada por sí sola no garantiza el acceso.

Consideremos un problema de un proyecto en GitHub. El desarrollador solicita que el agente determine por qué la construcción del archivo de solicitud de fusión falló. El agente necesita una lista de los archivos que fueron modificados, los resultados del proceso de control de integridad y un fragmento del registro de errores. Para esta tarea, se pueden realizar tres operaciones: escribir comentarios en nombre del desarrollador, ejecutar la construcción nuevamente o publicar el paquete. Estas operaciones requieren soluciones separadas.

| Tarea | ¿Qué herramienta debería ofrecer el agente? | ¿Qué se debe restringir y verificar? |
| --- | --- | --- |
| Localizar un fallo en CI | Obtén el resultado de la tarea y las líneas del registro, basado en el identificador de ejecución. | Verifica si la ejecución pertenece al repositorio permitido. Indica qué parte del registro ha sido recibida. |
| Verifica si la importación se ha completado. | Consulta el estado de la tarea a través de la API, o mediante la representación en base de datos preparada. | Limita el muestreo al proyecto y a los campos relevantes. Para que la respuesta sea suficiente, basta con tener un cierto número de filas procesadas y conocer el motivo del cierre. |
| Relacionar una publicación con un aumento en los errores. | Por favor, solicita al sistema de monitoreo que informe las tasas de error de la aplicación, de su versión y del intervalo de tiempo correspondiente. | Compara los mismos intervalos y el volumen de solicitudes. Distingue entre la ausencia de datos y cero errores. |

Considera el coste de obtener una respuesta. Para leer las cinco versiones en páginas de dos, un agente necesita tres llamadas, si el servicio marca la última página. Si se conoce el número de la versión, una búsqueda directa podría requerir solo una llamada. Primero, [verifique cuáles son los permisos aplicables](#agent-tool-identity), luego, [compare dos formas de búsqueda](#agent-tool-evals).

## Cómo identifica el servicio externo a quien realiza la llamada {#agent-tool-identity}

Supongamos que un desarrollador puede leer los resultados de la prueba del proyecto `editor`, pero no tiene acceso al componente `renderer`. Cuando un agente propone la solicitud `get_run(project="editor", run=42)`, el nombre del proyecto y el número de ejecución identifican el resultado que se debe obtener. En este ejemplo, el gateway obtiene la identidad del desarrollador a partir de la sesión autenticada de la aplicación.

```text
Inicio de sesión en la aplicación --> cuenta verificada
                                           |
El agente propone proyecto y ejecución ----+
                                           v
                             La puerta de enlace verifica
                                el permiso de lectura
                                   |              |
                               permitido       denegado
                                   v              v
                           Llamar a la API    Sin datos
                               de CI
```

!!! analogy "Analogía cotidiana"
    El empleado conoce el número de la habitación donde se encuentra el archivo. El sistema de control de acceso ayuda a determinar quién ha entrado en el edificio. Basándose en la lista de permisos, se puede determinar si este empleado tiene permiso para entrar en el archivo.

**Cuando se llama a un servicio en nombre de un usuario**, el servicio debe identificar a quien hace la llamada y comprobar si tiene permiso para esa operación en el proyecto. Por ejemplo, puede tener permiso para consultar el estado de una ejecución sin poder volver a iniciarla. Una tarea en segundo plano puede usar su propia cuenta de servicio. Averigua a qué proyectos tiene acceso esa cuenta y cómo limita la aplicación las acciones que la tarea puede realizar en nombre de cada usuario.

**Cuando se trabaja a través de un intermediario (por ejemplo, una puerta de enlace API antes del servicio CI), la puerta de enlace puede verificar los permisos del desarrollador en función de la información de su sesión.** La pasarela utiliza entonces el token de servicio para comunicarse con el servicio CI. Si el token cubre varios proyectos, la puerta de enlace debe asegurarse de que la operación solicitada realmente se relaciona con el proyecto permitido. De lo contrario, el servicio verá como si se hubiera llamado a la cuenta autorizada, aunque el desarrollador no tenga acceso al resultado.

El token se almacena fuera del proceso en el que se ejecutan los scripts del agente. El servicio verifica si el token está destinado a ese proceso y qué operaciones se permiten con él. Por ejemplo, cuando se utiliza OAuth con MCP, el token del servidor MCP proporciona acceso al servidor específico. Si el servidor necesita llamar a la API del sistema de CI, requiere permisos para esa API. En el registro, se puede almacenar el identificador de la solicitud, el iniciador, el proyecto, la acción y las decisiones relacionadas con el acceso, sin tener que incluir el propio token. [Autorización en MCP](https://modelcontextprotocol.io/specification/latest/basic/authorization)

!!! result-check "Cómo comprobar el resultado"
    En el entorno de prueba, bajo un único cuenta, intenta ejecutar el comando. Solicita los datos necesarios del proyecto que no se puede acceder. Luego, intenta ejecutar el comando nuevamente, pero esta vez con solo acceso de lectura. En el primer caso, compara el resultado con los datos del proceso de comprobación. En los otros dos casos, verifica si hay algún error, asegúrate de que no haya entradas de datos cerradas en el mensaje, y verifica que el número de ejecuciones se mantiene constante.

## Ejercicio. Compara dos herramientas de búsqueda de pedidos para un agente {#agent-tool-evals}

!!! principle "Principio de ingeniería"
    Para averiguar el estado de un pedido, el agente puede recorrer la lista de pedidos de la tienda o consultar directamente el pedido por su número. El número de llamadas puede variar. **Compara ambos métodos con las mismas tareas y los mismos permisos.** Cuenta cuántas llamadas hace falta realizar y cuántos datos innecesarios recibe el agente antes de dar una respuesta correcta.

**Para esta actividad**, necesitas Python 3 y el archivo [orders.py](#agent-order-example), que contiene tres ejemplos de pedidos. En el resultado, cada par contiene tanto el resultado como el número de llamadas realizadas. Todas las páginas de la lista se generan localmente.

En este ejercicio local vamos a comparar dos formas de consultar pedidos desde el código. Damos por hecho que el acceso a los datos de prueba ya está autorizado. El script no comprueba las cuentas de los usuarios. El operador necesita consultar un solo pedido. Podemos ofrecer al agente la función `list_orders`, que devuelve una fila de la tienda seleccionada y una referencia a la página siguiente, o la función `find_order`, que también admite el número de pedido. Las dos herramientas solo leen datos de una tienda a la que ya se ha concedido acceso. ¿Cómo averiguar cuál resulta más adecuada para consultar un único pedido?

Guarda el archivo `compare_tools.py` junto al archivo `orders.py` correcto. Se trata de una simulación local de las respuestas que dan las herramientas. El tamaño de la página se establece en una sola unidad, de modo que la transición entre páginas sea visible, incluso en tres registros de aprendizaje. El script muestra qué datos recibiría un agente si procesara secuencialmente la lista hasta que se encuentre una coincidencia o se llegue a la última página.

```python
from orders import ORDERS, find_status, number_key


def list_orders(store, offset, page_size=1):
    if page_size < 1:
        raise ValueError("page_size debe ser positivo")
    rows = [(number, status) for shop, number, status in ORDERS if shop == store]
    end = offset + page_size
    page = rows[offset:end]
    next_page = end if end < len(rows) else None
    return page, next_page


def find_order(store, number):
    return find_status(ORDERS, store, number)


def scan(store, number):
    offset = 0
    calls = 0
    while offset is not None:
        page, offset = list_orders(store, offset)
        calls += 1
        for raw_number, status in page:
            if number_key(raw_number) == number_key(number):
                return status, calls
    return None, calls


for shop, number in [("depot", "b-04"), ("passage", "B-04"), ("passage", " a-17 ")]:
    status, calls = scan(shop, number)
    direct = find_order(shop, number)
    print(shop, repr(number), (status, calls), (direct, 1))
```

Ejecuta `python3 compare_tools.py`. Cada línea corresponde a una consulta. La primera tupla indica el resultado y el número de llamadas al recorrer la lista por páginas con `list_orders`. La segunda muestra los mismos datos para la consulta directa con `find_order`.

| Solicitud | Respuesta de referencia | Llamadas a `list_orders` | Llamadas a `find_order` |
| --- | --- | ---: | ---: |
| `depot / b-04` | En preparación | 2 | 1 |
| `passage / B-04` | Pedido no encontrado (`None`) | 1 | 1 |
| `passage / ' a-17 '` | Enviado | 1 | 1 |

**¿Qué medimos?** Ambos métodos dieron el resultado esperado en las tres consultas. En la primera, `list_orders` devuelve A-17 en la primera página y B-04 en la segunda. Para confirmar que un pedido no figura en la lista, hay que recorrerla hasta el final.

**¿Qué cambia al aumentar el tamaño de página?** En tu copia del ejemplo, establece `page_size=2` en la definición de `list_orders`. El mismo valor `end` determina dónde termina la página actual y dónde empieza la siguiente. Ahora basta una llamada a cada herramienta para consultar `depot / b-04`. ¿Recibe el agente la misma cantidad de datos con ambas herramientas?

En la función `scan`, justo después de `page, offset = list_orders(store, offset)`, añade `print(page)` con la misma sangría. Vuelve a ejecutar `python3 compare_tools.py` e inspecciona la primera página. Contiene tanto A-17 como B-04. La consulta directa solo devolvió el estado de B-04. Quita las impresiones temporales. Aumenta por separado el número de pedidos y el tamaño de página. Observa si al reducir el número de llamadas aumenta la cantidad de datos innecesarios.

**¿Qué falta por comprobar con el agente?** El script `compare_tools.py` cuenta las llamadas a las funciones de búsqueda sin utilizar un modelo. Hace falta un experimento aparte para saber con qué herramienta obtiene mejores resultados el agente.

1. Mantén constantes el modelo, las instrucciones, los permisos del operador, el límite de tiempo y el presupuesto de tokens. Anota de antemano el resultado esperado de cada consulta. En un grupo de ejecuciones, da al agente acceso solo a `list_orders` y en el otro, solo a `find_order`.
2. Asigna las mismas tareas al agente en ambos grupos. Incluye una consulta de B-04 en Passage, donde ese pedido no existe, y otra de A-17 sin indicar la tienda. Si el operador tiene acceso a ambas tiendas y no ha elegido ninguna, el agente debe preguntar en cuál buscar.
3. En `md_protocols/20261211T130000Z-order-tools-eval.md`, anota el porcentaje de aciertos, el número de llamadas y reintentos, el consumo real de tokens de entrada y salida según las estadísticas del modelo y el tiempo hasta que se acepta la respuesta.

Si has cambiado la descripción de la herramienta de búsqueda, verifica cómo el agente utiliza dicha descripción en las nuevas consultas. Cuenta tanto los casos en los que el agente proporciona una respuesta correcta, como aquellos en los que cumple con las restricciones de acceso establecidas por el operador. [Ejemplos de herramientas de puntuación](https://www.anthropic.com/research/writing-tools-for-agents)

!!! result-check "Cómo comprobar el resultado"
    Compara la búsqueda por lista y la búsqueda por número de pedidos que existen en la tienda seleccionada, así como aquellos que no existen allí. Para cada herramienta, calcula el porcentaje de respuestas correctas, el número de llamadas realizadas y la cantidad de datos transmitidos al agente. Además, medie el número de tokens utilizados hasta que se obtiene una respuesta aceptable.
