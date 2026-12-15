# Pruebas de aceptación desde la perspectiva del usuario {#agent-acceptance}

!!! principle "Principio de ingeniería"
    Supongamos que cada prueba se pasa. ¿Puede el usuario realmente completar la tarea? **Intenta esto con los permisos del usuario y a través de la misma interfaz, como un formulario de búsqueda o una línea de comandos. Decide de antemano qué debería ver el usuario.** Un llamado directo a una función interna puede pasar por alto errores en el manejo de la entrada, la selección de registros o la visualización.

**Para este ejercicio.** Copia `orders.py` y [test_orders.py](#agent-script-parity) en una carpeta separada. Empieza por ejecutar `python3 -m unittest -v test_orders`. Cuatro pruebas deben pasar. Para modificar el código, lee las líneas con `-` y `+` como reemplazos de las líneas antiguas. Al final de este capítulo, vuelve a la implementación correcta y guarda las cinco pruebas.

Volvamos a la tarea educativa de buscar un pedido adecuado. El agente informa que se han superado cuatro pruebas automatizadas. El equipo de soporte pregunta si se puede publicar la solución del problema. El comprador se llama A-17, y el operador eligió «Passage». ¿Qué estado tendrá la versión que vamos a publicar?

## Qué debe ver el operador al consultar un pedido {#agent-order-criteria}

En el ejemplo utilizado en el tutorial, el operador busca los pedidos a través de la línea de comandos. Considera la versión corregida de [program orders.py](#agent-order-example). El operador ya ha seleccionado uno de los almacenes disponibles. Para aceptar los pedidos, anota de antemano las respuestas esperadas de los registros de pedidos. Ahora, ejecuta los comandos en la carpeta que contiene `orders.py`, y compara los resultados reales con cada línea del código.

| Comando | Mensaje mostrado al operador | Código de salida |
| --- | --- | ---: |
| `python3 orders.py --store depot --number ' a-17 '` | Listo para recoger | 0 |
| `python3 orders.py --store passage --number A-17` | Enviado | 0 |
| `python3 orders.py --store depot --number b-04` | En preparación | 0 |
| `python3 orders.py --store passage --number B-04` | Pedido no encontrado | 1 |

Lee juntas las dos últimas filas. La primera confirma que B-04 existe en Depot y que los espacios en el número guardado no impiden encontrarlo. La respuesta «Pedido no encontrado» en Passage permite comprobar si la búsqueda respeta la tienda seleccionada. Si B-04 no existiera en ninguna de las dos tiendas, obtendrías esa misma respuesta incluso sin filtrar por tienda.

!!! result-check "Cómo comprobar el resultado"
    Busca el B-04 en ambas tiendas. Compara el mensaje y el código de salida con la tabla. El pedido no está presente en Passage; por lo tanto, un código de salida de 1 indica que la verificación se realizó con éxito.

## Cómo documentar que la búsqueda de pedidos funciona {#agent-acceptance-evidence}

Al probar la búsqueda de pedidos en local, anota la versión del código y los cambios pendientes de commit. En un entorno compartido de preproducción, [vincula la solicitud de prueba con la versión del servicio que la atendió](#agent-stage-delivery). De lo contrario, podrías estar dando por válida una versión anterior.

!!! principle "Principio de ingeniería"
    Una consulta puede devolver la respuesta correcta y a la vez modificar otro pedido. **Antes de llamar a la función de búsqueda, guarda una copia independiente de la lista de pedidos. Después de la llamada, compara la lista completa con la copia.** Si cambia el estado de un pedido, el número total de pedidos seguirá siendo el mismo.

Guarda los resultados de aceptación en un archivo Markdown, por ejemplo, `md_protocols/20261210T111000Z-order-status-acceptance.md`. Para cada comando, anota la versión del programa, la entrada, la salida esperada, la salida real y el código de salida. También puedes [automatizar los cuatro casos](#agent-script-parity). La [especificación](#agent-spec-example) exige algo más. Consultar el estado de un pedido debe dejar intactos todos los registros. El programa podría mostrar la respuesta correcta y, al mismo tiempo, modificar otro pedido. En este prototipo, cada ejecución vuelve a crear la lista desde cero.

Guarda este fragmento junto con `orders.py`, bajo el nombre de `check_readonly.py`. Luego, ejecuta `python3 check_readonly.py`. El script llama a `find_status` y compara la lista de pedidos `ORDERS` con su copia original, en un único proceso Python. Esto permite detectar cambios en la memoria antes de que el programa termine.

```python
from copy import deepcopy
from orders import ORDERS, find_status

before = deepcopy(ORDERS)
for store, number, expected in [
    ("passage", "A-17", "Enviado"),
    ("passage", "B-04", None),
]:
    actual = find_status(ORDERS, store, number)
    if actual != expected:
        raise AssertionError((store, number, expected, actual))
    if ORDERS != before:
        raise AssertionError("La consulta ha modificado los registros de pedidos")
print("Order records unchanged after a hit and a miss")
```

Vuelve a ejecutar el control con `python3 -O check_readonly.py`. En el modo optimizado, [Python elimina las sentencias `assert`](https://docs.python.org/3/using/cmdline.html#cmdoption-O), incluyendo cualquier llamada dentro de ellos. Aquí la búsqueda se ejecuta en una línea separada. Las instrucciones `if` comprueban el resultado y verifican que los registros estén intactos en ambos modos.

Las cuatro ejecuciones de `orders.py` comprueban los resultados del comando de búsqueda. Las dos llamadas a `find_status` desde `check_readonly.py` confirman que la lista de pedidos sigue intacta. Si la entrega también incluye un formulario web, entra en el entorno de pruebas con la cuenta del operador y abre el formulario. Selecciona «Passage», escribe «A-17», comprueba el código de la tienda y lee el estado **en pantalla**. El prototipo local solo incluye la función de búsqueda y la interfaz de línea de comandos. Para comprobar el formulario y los permisos del usuario hace falta otro escenario de prueba.

!!! result-check "Cómo comprobar el resultado"
    En una copia de `check_readonly.py`, añade `ORDERS[0] = ("depot", "A-17", "Canceled")` justo antes de `if ORDERS != before:`, con la misma sangría. Cada pedido se guarda en una tupla. Para cambiar un campo sustituimos la tupla completa. El número de registros queda intacto.

    Ejecuta `python3 check_readonly.py`. Hemos buscado pedidos en Passage y hemos cambiado su estado en Depot. El resultado de la búsqueda sigue siendo el mismo, pero al comparar toda la lista, debería indicar «El estado de los pedidos ha cambiado después de la búsqueda». Elimina el marcador de posición y asegúrate de realizar la comprobación nuevamente.

## Cómo comprobar si las pruebas de aceptación detectan un fallo de búsqueda {#agent-independent-verification}

!!! principle "Principio de ingeniería"
    Si la prueba calcula el estado esperado del pedido utilizando la misma función de búsqueda que se utiliza para verificarlo, podría devolver una respuesta incorrecta como correcta. **Se debe obtener el resultado esperado a partir de los datos de entrada y de los requisitos, independientemente del código que esté siendo probado.** En este caso, cualquier error en la implementación no afectará el resultado del benchmark.

Supongamos que un operador de Passage copia el número de pedido de un recibo. En el campo de búsqueda aparece `' a-17 '` (las comillas delimitan lo que ha introducido). El pedido existe. La [especificación de búsqueda](#agent-spec-example) exige que ambas tiendas comparen los números de la misma manera. Veamos si las pruebas de aceptación detectan un fallo en esta combinación de condiciones.

Copia en una carpeta aparte la versión correcta de [orders.py](#agent-order-example), [test_orders.py con sus cuatro pruebas](#agent-script-parity) y [check_readonly.py](#agent-acceptance-evidence). Localiza la línea `key = number_key(number)` **dentro de `find_status`**. Para introducir un fallo deliberado, cambia solo esa línea como se muestra a continuación.

```diff
-    key = number_key(number)
+    key = number_key(number) if store == "depot" else number.casefold()
```

Ahora, al buscar en Passage, la función conserva los espacios que el operador introduce al principio y al final del número de pedido. Antes de ejecutar cada comando, intenta predecir el resultado.

| Comando | Versión en funcionamiento | Versión con la línea modificada |
| --- | --- | --- |
| `python3 -m unittest -v test_orders` | Pasan las 4 pruebas | Pasan las mismas 4 pruebas |
| `python3 check_readonly.py` | Los registros no han cambiado. | Los registros no han cambiado. |
| `python3 orders.py --store passage --number ' a-17 '` | «Enviado», código de salida 0 | «Pedido no encontrado», código de salida 1 |

Las pruebas existentes solo buscan un número con espacios en Depot. En Passage usan un número sin espacios. El script `check_readonly.py` comprueba si la búsqueda modifica los registros de pedidos. En un archivo Markdown de `md_protocols/`, anota las dos versiones de `orders.py`, el comando de búsqueda del número con espacios y la salida de cada versión.

**¿Cómo se determina el resultado esperado de la quinta prueba?** Supongamos que la prueba calcula el código de salida esperado a partir del resultado de la propia función defectuosa `find_status`. Como la función devuelve `None`, la prueba espera el código 1. Compara las dos formas de comprobar el resultado para `passage / " a-17 "`.

```{.text .ascii-diagram role="img" aria-label="El error genera el código de salida 1. El valor esperado, calculado mediante el mismo procedimiento, también es 1, y por lo tanto el test pasa. La especificación para A-17 requiere un valor de 0 y “Enviado”. Por lo tanto, un test independiente falla."}
passage / " a-17 "  -->  “Pedido no encontrado”, código 1
  |
  +--> Resultado esperado obtenido del mismo find_status
  |    “Pedido no encontrado”, código 1  --> la prueba no detecta el fallo
  |
  +--> Resultado previsto según la especificación y el pedido A-17
       “Enviado”, código 0             --> la prueba detecta el fallo
```

La especificación exige ignorar los espacios al principio y al final del número de pedido. En Passage, el estado de A-17 es «Enviado». Comprueba que se muestre ese mensaje y que el código de salida sea 0.

### Una quinta prueba para los espacios al principio y al final del número de pedido {#agent-regression-suite}

En la copia experimental de `orders.py`, `find_status` conserva por error los espacios al principio y al final del número de pedido al buscar en Passage. Las cuatro pruebas existentes no detectan el fallo. Déjalo en el código hasta que ejecutes la nueva prueba por primera vez. Añade el siguiente método al final de la clase `OrderLookupTests` en [test_orders.py](#agent-script-parity).

```python
    def test_spaces_in_passage_input(self):
        self.check_lookup("passage", " a-17 ", "Enviado", 0)
```

Ejecuta `python3 -m unittest -v test_orders`. Solo debe fallar la prueba nueva porque el comando de búsqueda devuelve el código 1 en lugar de 0. Restaura la línea `key = number_key(number)` y repite la ejecución. Ahora deben pasar las cinco pruebas. Copia el archivo `test_orders.py` actualizado al proyecto de trabajo, junto a la versión correcta de `orders.py`, y vuelve a ejecutar las pruebas allí. Conserva estas pruebas para verificar los próximos cambios.

!!! result-check "Cómo comprobar el resultado"
    Abre el informe `unittest` para `test_spaces_in_passage_input`. La prueba debe fallar porque la búsqueda en Passage maneja mal los espacios iniciales o posteriores en el número de pedido. Si falla al importar el módulo, nunca llega tan lejos como la búsqueda.

### Cómo evaluar las propias pruebas de aceptación {#agent-verifier-audit}

!!! principle "Principio de ingeniería"
    Una prueba demasiado estricta puede rechazar una solución correcta. **Comprueba el comportamiento que exige la especificación.** Si solo importa que se devuelva el estado correcto del pedido, son válidos tanto el recorrido secuencial de los registros como la búsqueda por índice. Así podrás cambiar el algoritmo sin modificar los criterios de aceptación.

Dale al agente responsable de la aceptación las especificaciones y las pruebas existentes. Las cinco pruebas ya cubren todas las combinaciones posibles de los dos números de tienda y los números de pedido A-17 y B-04. Para una verificación independiente, variar una condición de entrada más además de las permitidas por las especificaciones. En una sesión separada, pídele a otro agente que determine el estado esperado a partir de los registros de pedido originales. Compara esa respuesta con las reglas de búsqueda acordadas con el operador.

**Se realiza la prueba con dos espacios.** En el directorio que contiene los archivos `orders.py` y `test_orders.py`, busca el valor `b-04` en Depot, teniendo dos espacios a cada lado. En Bash, las comillas preservan los espacios en los argumentos. Imprime el código de salida inmediatamente después de la búsqueda.

```sh
python3 orders.py --store depot --number '  b-04  '
echo $?
```

Según la especificación, ni los espacios en los extremos ni las diferencias entre mayúsculas y minúsculas deben afectar a la búsqueda. El pedido B-04 de Depot está «En preparación». El comando debe mostrar ese texto y terminar con el código 0.

**¿Detectan las cinco pruebas que solo se recorta parte de los espacios?** En una copia aparte, con Python 3.9 o posterior, busca `number_key` y sustituye `text.strip().casefold()` por `text.removeprefix(" ").removesuffix(" ").casefold()`. La expresión nueva quita como máximo un espacio de cada extremo. Ejecuta `python3 -m unittest -v test_orders` y repite la búsqueda con dos espacios a cada lado. Las cinco pruebas pasan, pero la búsqueda muestra «Pedido no encontrado» y termina con el código 1. Restaura `text.strip().casefold()` y comprueba que el caso adicional vuelva a funcionar. Conserva las cinco pruebas originales para los próximos ejercicios.

Prueba **la versión que tiene intención de lanzar** en una carpeta limpia del código fuente. Por ejemplo, eche un vistazo al commit de Git correspondiente sin realizar ninguna modificación local. Haz que el ejecutor de pruebas envíe el número de pedido a `orders.py`, capture el estado y el código de salida, y compara ambos con los valores esperados. Dale al programa sometido a prueba una carpeta separada para sus archivos. Esa carpeta no debe tener ninguna forma de cambiar las respuestas esperadas o el informe final.

Si el agente sugiere que el estado esperado del pedido debería cambiarse durante las pruebas, pídele al responsable del soporte que confirme si las reglas para la búsqueda han cambiado, o si el propio pedido ha cambiado.

| ¿Cómo puede fallar la comprobación? | Cómo detectarlo antes de su lanzamiento |
| --- | --- |
| Se aceptó un programa que tenía un error conocido. | Busca `" a-17 "` en Passage con las dos versiones. La defectuosa mostrará «Pedido no encontrado» y la corregida mostrará «Enviado». |
| Se rechazó un programa correcto. | Imagina que la búsqueda usa un índice por tienda y número de pedido. Si la especificación solo exige devolver el estado correcto, deben pasar la prueba tanto la búsqueda por índice como el recorrido secuencial de los registros. Exigir un número concreto de llamadas a una función interna requiere una justificación aparte. |

El acuerdo con el usuario permite decidir si una prueba adicional es justa. Si la especificación no dice nada sobre los guiones dentro del número de pedido, una prueba oculta que imponga una regla sobre ellos introduce un requisito a posteriori. Que se haya omitido un caso tampoco revela las intenciones del autor. El término *reward hacking* describe cómo se puede aprovechar la forma de evaluar para conseguir una puntuación alta sin resolver la tarea real. Una diferencia entre los resultados de las pruebas públicas y los de las reservadas justifica investigar la causa.

!!! analogy "Analogía cotidiana"
    Imagina que acabas de reparar una maleta. La levantas vacía por el asa, la llenas y la llevas rodando. Ambas pruebas salen bien. Sin embargo, al levantarla llena, el asa se afloja. Quien compra una maleta espera poder levantarla con todo el equipaje dentro. Para comprobar si el asa resiste esa carga, hay que levantar la maleta llena. El color de los tornillos no influye en la resistencia del asa.

Registra la revisión probada y la respuesta real en el registro de aceptación, en la carpeta `md_protocols/`. Envía un resumen breve a los departamentos de soporte. Si otro agente toma el control, dele el [contexto de la tarea](#agent-context) y el [registro de las comprobaciones completadas](#agent-work-journal).

Hemos determinado qué es lo que devuelve el programa. El siguiente capítulo muestra [cómo verificar si las pruebas del agente detectarían una respuesta incorrecta](#agent-test-audit).

!!! result-check "Cómo comprobar el resultado"
    Imagina reemplazar el bucle sobre los pedidos por una búsqueda por índice. Si la prueba comienza a fallar, a pesar de que los mensajes y los códigos de salida se mantienen iguales, ¿qué requisito realmente se está verificando? Si la especificación deja que el algoritmo de búsqueda sea decidido por el desarrollador, eliminen la dependencia de esa opción en la prueba.
