# Parte 4. Cómo funciona un agente de programación y qué puedes controlar {#agent-development}

Imagina que un usuario abre los ajustes de su perfil en una aplicación, elige el inglés y pulsa «Guardar». El menú pasa de inmediato del español al inglés. Sin embargo, cuando el usuario cierra la sesión y vuelve a iniciarla, el menú aparece otra vez en español.

En tu equipo, eres tú quien se encarga de los ajustes del perfil. Desde soporte te reenvían el mensaje del usuario y le pides a un agente de programación que corrija el fallo. Un minuto después, el agente te dice que ha modificado el código y que todas las pruebas han pasado.

**¿Ha comprobado el agente en qué idioma aparece el menú la próxima vez que el usuario inicia sesión?** Si la prueba termina en cuanto el usuario pulsa «Guardar», es posible que ya pasara antes de la corrección.

!!! principle "Principio de ingeniería"
    **Explícale al agente qué resultado necesita el usuario, qué puede modificar y cómo comprobar el resultado.** Así el agente podrá decidir qué pasos seguir y tú tendrás un criterio para evaluar su trabajo.

Volvamos al momento en que recibiste el aviso. Aún no conoces la causa del fallo. Podrías empezar con este encargo.

> El usuario quiere elegir una sola vez el idioma del menú para su cuenta. Al guardar el perfil, el menú pasa al inglés, pero al volver a iniciar sesión aparece otra vez en español. Reproduce el fallo con una cuenta de prueba. Compara el idioma que la aplicación envía al servidor al guardar el perfil, el que recibe al iniciar sesión de nuevo y el que muestra en pantalla. De momento, no modifiques el código.

Puedes seguir el ejemplo del menú sin instalar nada. En el ejercicio de búsqueda de pedidos podrás ejecutar un programa en Python y contrastar los resultados con el informe del agente.

## Cómo trabaja un agente en un repositorio {#agent-loop}

Un **agente de programación** es un programa que usa un modelo de lenguaje para decidir el siguiente paso de una tarea. El propio agente se encarga de ejecutar ese paso. Con una sola petición, el agente puede localizar un archivo en el repositorio, modificarlo y ejecutar una prueba. Llamaremos **sesión de trabajo con el agente** a la conversación y a las acciones que el agente realiza durante ella.

Imagina que envías al agente el mensaje «Averigua por qué cambia el idioma del menú al iniciar sesión». ¿Qué ocurre desde que recibe tu mensaje hasta que encuentra la primera línea de código?

1. El **cliente del agente** es la aplicación que utilizas para trabajar con él (por ejemplo, [Claude Code](https://code.claude.com/docs/en/overview) u [OpenCode](https://opencode.ai/docs/)). El cliente prepara la solicitud para el modelo. A tu mensaje le añade instrucciones y descripciones de las herramientas disponibles, como la que permite buscar texto en archivos.
2. El **modelo de lenguaje** propone el siguiente paso. En este ejemplo, pide que se busque `language` en los archivos del proyecto para averiguar dónde lee la aplicación el idioma del perfil.
3. **El cliente comprueba los permisos.** Si tiene permiso para buscar en ese directorio, ejecuta la búsqueda. Si no tiene acceso, puede solicitar permiso o informar de que se le ha denegado el acceso.
4. La **herramienta de búsqueda** devuelve las rutas de los archivos y las líneas de código que contienen `language`. El cliente pasa los resultados al modelo, que ya puede elegir qué función examinar primero.

Así funciona el **bucle del agente**. Cada llamada a una herramienta puede aportar información nueva al modelo. Si para continuar hace falta que tomes una decisión, el agente puede detenerse y preguntarte.

```{.text .ascii-diagram role="img" aria-label="El cliente prepara la solicitud para el modelo. El modelo responde al ingeniero o propone usar una herramienta. El cliente comprueba los permisos e incluye el resultado de la llamada autorizada en la siguiente solicitud."}
Tu encargo
  |
  v
El cliente prepara la solicitud <-----------------+
  |                                               |
  v                                               |
El modelo elige el siguiente paso                 |
  |                                               |
  +--> Pregunta o informe de resultados           |
  |                                               |
  +--> Propuesta de usar una herramienta          |
         |                                        |
         v                                        |
       El cliente comprueba los permisos          |
         |                                        |
         +--> Con permiso --> Herramienta --> Resultado
         |
         +--> Sin acceso --> Pedir permiso o informar de la denegación
```

**Cómo saber qué hizo realmente el agente.** Busca en el registro de actividad del agente (la traza) el comando con el que se ejecutó la prueba, el texto que mostró y su código de salida. Si solo consta que el modelo pidió ejecutar la prueba, aún no sabes si llegó a ejecutarse. Aunque haya pasado, lee la prueba para ver si llega a cerrar la sesión y a iniciarla de nuevo. [Cómo llama la aplicación a una herramienta a petición del modelo](#43-tool-use-function-calling)

**Qué ve el modelo.** La información que recibe el modelo para el paso actual constituye su **contexto**. Por ejemplo, el cliente puede indicarle que tiene una herramienta para buscar en el directorio del proyecto sin haberle enviado todavía una sola línea de código fuente.

Supongamos que, tras ejecutar la prueba, el cliente envía al modelo el mensaje «Prueba superada» y la ruta del registro detallado. El modelo conoce la ruta, pero aún no ha visto el contenido del archivo. Para averiguar si la prueba incluyó un nuevo inicio de sesión, el agente puede pedir las líneas del registro que indican a qué hora se cerró la sesión y cuándo se volvió a iniciar.

**¿Por qué una conversación nueva ya ocupa espacio?** La **ventana de contexto** limita la cantidad de información que el modelo puede procesar en una llamada. Incluso antes de tu primera pregunta, el cliente puede haber preparado las reglas del proyecto, las descripciones de las herramientas y la lista de habilidades disponibles para el agente.

Si el cliente muestra cómo se reparte el espacio de la ventana de contexto, consulta ese desglose al empezar la sesión. Pídele al agente que busque `language` en el proyecto y vuelve a consultar el desglose. ¿Qué ocupaba espacio desde el principio? ¿Cuánto han añadido los resultados de la búsqueda? Acortar la conversación no libera el espacio que ocupan las descripciones de las herramientas.

**Cómo elegir qué información enviar al modelo.** Retomemos el caso del menú que vuelve a aparecer en español. Supongamos que el agente ha repetido los pasos del usuario y ha recogido tres observaciones con la misma cuenta de prueba. En esta aplicación, `en` es el código del inglés.

| Dónde se comprobó el idioma | Qué se observó | Qué se pudo confirmar |
| --- | --- | --- |
| En la solicitud que envía la aplicación al guardar el perfil | `en` | La aplicación envió al servidor el código del idioma elegido |
| En la respuesta del servidor al volver a iniciar sesión | `en` | El servidor devolvió el idioma esperado |
| En la pantalla tras cargar el perfil | Español | La aplicación mostró un idioma distinto |

¿Dónde buscarías ahora el fallo? El servidor ha devuelto `en`. Pídele al agente que siga el recorrido de ese valor en la aplicación. Es posible que la aplicación use primero el inglés y después cambie al idioma del dispositivo. Para comprobar esta hipótesis, averigua qué función cambia el idioma del menú y en qué momento se ejecuta.

Elegir qué información recibe el modelo en cada paso y cómo presentársela se conoce como **ingeniería de contexto** (*context engineering*). Si el agente vuelve a leer un registro largo en cada intento, configura el comando de prueba para que muestre los tres valores de la tabla y la ruta del registro completo. Así el agente podrá ir directamente al código pertinente y consultar los detalles si se le ocurre otra hipótesis.

**Qué puedes controlar.** La instrucción «De momento, no modifiques el código» orienta al modelo. Si necesitas impedir cualquier cambio en el código fuente, dale al agente acceso de solo lectura. En cada tarea, decide qué conviene explicar en el mensaje y qué debes configurar en el propio proyecto.

| Decisión que debes tomar | Cómo aplicarla en el proyecto |
| --- | --- |
| Qué encargarle ahora al agente | Si desconoces la causa del fallo, [empieza por investigar](#agent-design-brief). Indica si el agente ya puede modificar el código. |
| Qué nivel de razonamiento elegir | Si el cliente permite ajustar el esfuerzo de razonamiento del modelo (`effort`), compara dos niveles con la misma tarea y las mismas pruebas. Cuenta el tiempo y el coste de todos los intentos hasta que aceptes el resultado. |
| Qué necesita saber el agente de antemano | Indica en las reglas del proyecto (`AGENTS.md`) dónde están las pruebas del perfil y cómo ejecutarlas. Comprueba que el cliente haya cargado las reglas. |
| Cómo repetir la comprobación | Guarda en el repositorio la prueba que cierra la sesión y vuelve a iniciarla. Si el agente tiene que elegir a menudo qué prueba ejecutar y analizar por qué falla, describe el procedimiento en el archivo de la habilidad (`SKILL.md`). |
| Qué acciones permitir | Prepara una cuenta de prueba. Configura el [entorno de trabajo del agente (harness)](#agent-harness) para que pueda ejecutar las pruebas y tenga acceso limitado a los datos de los usuarios. |
| Qué encargarle a un segundo agente | Mientras un agente busca en qué punto la aplicación cambia de idioma, otro puede averiguar por su cuenta qué pruebas incluyen un nuevo inicio de sesión. Pídele que te las muestre y te explique qué comprueban. |
| Cuándo detener el trabajo | Define una [condición de parada](#agent-autonomy-run). Por ejemplo, si el agente no puede volver a iniciar sesión, pídele que indique qué ha podido verificar y qué le falta para continuar. |
| Cuándo aceptar la corrección | Repite los pasos del usuario en la versión original y en la corregida. Asegúrate de que [la prueba detecta el fallo original](#agent-test-audit). |

**Si la investigación se alarga.** Si los registros se acumulan en la conversación y queda poco espacio para el código, anota lo que has confirmado y lo que te queda por verificar antes de [compactar la conversación (compact)](#agent-compact). Por ejemplo, «el servidor devolvió `en`» es una observación. «La aplicación cambió al idioma del dispositivo» sigue siendo una hipótesis. Comprueba que el resumen conserve esa distinción.

**Cuándo modificar el código.** Supongamos que el agente encuentra en el registro de la aplicación dos entradas del mismo inicio de sesión. A las 10:15:02 la aplicación usó el inglés, el idioma del perfil. A las 10:15:03 cambió al español, el idioma del dispositivo. Ya sabemos por qué el menú volvió al español. Pero si el usuario abre la aplicación en otro dispositivo, ¿qué ajuste debe tener prioridad?

Supongamos que el equipo acuerda respetar la elección del usuario en todos sus dispositivos. Ahora puedes darle al agente un segundo encargo.

> Corrige la selección del idioma del menú al iniciar sesión. Si el usuario ha elegido un idioma en su perfil, úsalo. Si aún no ha elegido ninguno, conserva el comportamiento predeterminado y usa el idioma del dispositivo. Añade una prueba que reproduzca el fallo al volver a iniciar sesión. Ejecútala antes y después de la corrección y muéstrame ambos resultados.

!!! result-check "Cómo comprobar el resultado"
    Imagina que, tras la corrección, vuelves a iniciar sesión y el menú aparece en inglés. ¿Y si ahora la aplicación se abre siempre en inglés, elija el usuario el idioma que elija?

    Usa dos dispositivos, uno con el sistema en español y otro con el sistema en inglés. En el primero, elige el español en tu perfil y guarda los cambios. Inicia sesión con la misma cuenta en el segundo dispositivo. El menú debería aparecer en español. Ahora elige el inglés en tu perfil desde el segundo dispositivo y guarda los cambios. En el primero, cierra la sesión y vuelve a iniciarla. El menú debería aparecer en inglés.

    Para comprobar el comportamiento predeterminado, inicia sesión en ambos dispositivos con una cuenta nueva en la que aún no hayas elegido un idioma. El menú debería aparecer en español en el primero y en inglés en el segundo.

## Ejercicio práctico. Cómo comprobar la búsqueda de pedidos en dos tiendas {#agent-first-observation}

!!! principle "Principio de ingeniería"
    Un algoritmo con un fallo puede acertar por casualidad. **Elige dos consultas que se diferencien en un solo parámetro importante y deban dar resultados distintos. Por ejemplo, mantén el número de pedido y cambia de tienda.** Así verás si el programa tiene en cuenta ese parámetro.

Imagina que mantienes el sistema de búsqueda de pedidos de dos tiendas de una cadena, Depot y Passage. El equipo de soporte recibe este aviso de un operador de Passage. «Al buscar el pedido A-17, la pantalla muestra “Listo para recoger”, pero el cliente ya ha recibido la notificación de envío». Al consultar los registros, el equipo confirma que el pedido de Passage ya se ha enviado. En Depot hay **otro pedido con el mismo número**, y ese sí está listo para recoger.

**Para el ejercicio**, crea un directorio vacío. Necesitarás un editor, un terminal y Python 3 con su biblioteca estándar. Basta con saber leer funciones de Python y ejecutar un comando desde el directorio que contiene el archivo. Ejecuta `python3 --version`. Comprueba que el comando muestre la versión de Python y termine con el código 0. Los ejemplos se probaron con Python 3.12.

Guarda primero [orders.py](#agent-order-example). Si trabajas con un agente, dale permiso para acceder al directorio del ejercicio y ejecutar Python en tu equipo para reproducir el fallo. También puedes ejecutar todos los comandos por tu cuenta. La búsqueda entre los tres pedidos ficticios funciona sin conexión a la red, sin credenciales de las tiendas y sin acceso a la base de datos de producción. Más adelante añadirás [las pruebas](#agent-script-parity). Conserva ambos archivos para los ejercicios de aceptación y revisión.

### El programa de búsqueda orders.py y sus datos de prueba {#agent-order-example}

<span id="agent-index-example"></span>

Empieza con la **versión correcta del programa de búsqueda de pedidos**. Cada tienda tiene un pedido A-17 y los dos pedidos tienen estados distintos. Luego cambiarás una línea en una copia de `orders.py` para reproducir el fallo por el que la búsqueda devuelve el estado del pedido de otra tienda. Los códigos de las dos tiendas a las que tiene acceso el operador son `depot` y `passage`. Fíjate también en el tercer pedido. El sistema de caja guardó el número con espacios al principio y al final.

| Tienda | Número de pedido tal como se guardó | Estado |
| --- | --- | --- |
| `depot` (Depot) | `A-17` | Listo para recoger |
| `passage` (Passage) | `A-17` | Enviado |
| `depot` (Depot) | `" B-04 "` | En preparación |

Guarda el ejemplo como `orders.py`. La función `main` pasa la lista de pedidos, el código de la tienda y el número de pedido a `find_status`. Esta función devuelve el estado del primer registro en el que coinciden la tienda y el número de pedido normalizado. La función `number_key` trata del mismo modo el número de la consulta y el del registro. Elimina los espacios en blanco de ambos extremos y permite comparar los números sin distinguir entre mayúsculas y minúsculas. Si encuentra el pedido, el comando muestra el estado y termina con el código 0. Si la tienda seleccionada no tiene ese pedido, muestra «Pedido no encontrado» y termina con el código 1.

```python
import argparse

ORDERS = [
    ("depot", "A-17", "Listo para recoger"),
    ("passage", "A-17", "Enviado"),
    ("depot", " B-04 ", "En preparación"),
]


def number_key(text):
    return text.strip().casefold()


def find_status(orders, store, number):
    key = number_key(number)
    for order_store, order_number, status in orders:
        if order_store == store and number_key(order_number) == key:
            return status
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--store", required=True)
    parser.add_argument("--number", required=True)
    args = parser.parse_args()
    status = find_status(ORDERS, args.store, args.number)
    if status is None:
        print("Pedido no encontrado")
        return 1
    print(status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

!!! result-check "Cómo comprobar el resultado"
    Usa la tabla de pedidos para predecir qué estado debería ver el operador de cada tienda al consultar A-17. Con la versión correcta de `orders.py`, ejecuta `python3 orders.py --store depot --number A-17`. Sustituye `depot` por `passage` y vuelve a ejecutar el comando. Compara cada resultado con los datos del pedido A-17 de la tienda correspondiente.

### Cómo reproducir el fallo de búsqueda y comprobar la corrección {#agent-first-run}

!!! principle "Principio de ingeniería"
    Si no consigues reproducir el fallo, es difícil saber si el cambio ha servido de algo. **Antes de modificar el código, guarda un ejemplo mínimo que reproduzca el fallo. Anota el comando, los datos de prueba, el resultado esperado y el que obtuviste.** Al repetir el ejemplo tras la corrección, verás qué ha cambiado.

Guarda una copia de la versión correcta de `orders.py` en otro directorio para poder compararla después. En el directorio del ejercicio, abre `orders.py` y elimina solo `order_store == store and` de la condición de búsqueda. Comprueba que en esa línea solo quede `if number_key(order_number) == key:`.

En el directorio del ejercicio, ejecuta `python3 orders.py --store depot --number A-17` y `python3 orders.py --store passage --number A-17`. Al faltar la comprobación de la tienda, ambas consultas devuelven «Listo para recoger». Sin embargo, el pedido de Passage ya se ha enviado. Abre ese directorio en el cliente del agente y asígnale la siguiente tarea.

> El pedido A-17 de Passage ya se ha enviado, pero la búsqueda muestra «Listo para recoger». Reproduce el fallo que ha comunicado el operador y corrige la búsqueda. Anota en el registro de sesión en Markdown `md_protocols/20261210T101500Z-order-status-claude.md` los comandos y las respuestas reales de las dos tiendas antes y después del cambio. Conserva intactos los registros de pedidos originales.

Puedes ejecutar estos dos comandos por tu cuenta para comprobar los resultados antes y después de la corrección.

```bash
python3 orders.py --store depot --number A-17
python3 orders.py --store passage --number A-17
```

Antes de la corrección, ambas consultas encuentran el primer registro con el número A-17. Los dos comandos muestran «Listo para recoger» y terminan con el código 0. Compara la versión corregida con el ejemplo original. La tienda y el número deben coincidir en un mismo registro. Repite los dos comandos. En Bash, ejecuta `echo $?` inmediatamente después de cada uno para ver su código de salida.

!!! result-check "Cómo comprobar el resultado"
    Compara los resultados de la búsqueda de A-17 en las dos tiendas antes y después de corregir `orders.py`. Tras la corrección, `depot` debe seguir devolviendo «Listo para recoger» y `passage` debe devolver «Enviado». Ambos comandos deben terminar con el código 0.

## Qué hacer si el agente sigue modificando el código y el fallo persiste {#agent-debug-hypotheses}

!!! principle "Principio de ingeniería"
    Supongamos que el agente ha modificado varias veces un módulo y el fallo persiste. **Pídele que deje de editar el código y siga una sola solicitud de un módulo a otro. Por ejemplo, ¿qué código de tienda envió el formulario y cuál recibió la función de búsqueda?** La primera diferencia con los datos esperados te ayudará a decidir qué hipótesis comprobar a continuación.

Imagina que el servicio ya tiene un formulario web. Al consultar A-17 en Passage desde la línea de comandos, obtienes «Enviado». En la pantalla del operador sigue apareciendo «Listo para recoger». El agente propone reescribir `find_status` otra vez. Quizá el formulario envíe el código de otra tienda. También podría recibir la respuesta correcta y mostrar la anterior. Volver a modificar la búsqueda no aclara cuál de las dos cosas está pasando.

!!! analogy "Analogía cotidiana"
    Imagina que pides té y te sirven café. En la comanda pone «té» y el barista ha dejado una taza de té en la barra. Ya sabes por dónde seguir investigando. ¿Qué taza ha recogido el camarero y a qué mesa la ha llevado?

> Deja de modificar el código por ahora. Selecciona Passage en el formulario de prueba e introduce A-17. Para una misma consulta, anota en el registro de sesión en Markdown del directorio `md_protocols/` el código de tienda que envió el formulario, el estado que devolvió la API y el texto que apareció en pantalla.

Supongamos que la solicitud contiene `passage` y la respuesta indica «Enviado». Si el formulario muestra «Listo para recoger», pide al agente que siga el recorrido de la respuesta en la interfaz. Si la propia solicitud ya contiene `depot`, averigua primero cómo se incorpora la tienda elegida a la consulta. Si el agente solo tiene acceso al terminal, puedes capturar tú la solicitud y la respuesta en el navegador de pruebas. Hasta ver esos datos, no puedes saber qué causó el fallo. Tras la corrección, repite los pasos del operador.

!!! result-check "Cómo comprobar el resultado"
    Sigue una consulta de A-17 e identifica el primer punto en el que aparece un estado incorrecto. Si solo sabes qué muestra la pantalla, comprueba también la respuesta del servidor. Así podrás distinguir un error de búsqueda de un problema de visualización.

**Cómo leer la cuarta parte.** Si estás preparando tu proyecto para trabajar con agentes, empieza por [la estructura de directorios](#agent-project-records). Tras el primer cambio, decide [si conviene seguir desarrollando o comprobar antes la fiabilidad de la corrección](#agent-entropy-routine). Usa la [lista de comprobación para el desarrollo con agentes](#agent-practice-checklist) para evaluar cómo trabaja tu equipo.

Si ya delegas tareas de desarrollo, [elige qué habilidades de ingeniería quieres seguir ejercitando](#agent-core-skills) y [comprueba si entiendes los cambios del proyecto](#agent-engineering-control). Para aprender una tecnología nueva, [prueba a usar el agente como mentor](#agent-learning).

En el ejercicio de búsqueda de pedidos conocías la respuesta correcta de antemano. En el ejemplo del menú, el equipo tuvo que acordar primero cómo debía comportarse la aplicación. En el próximo capítulo veremos [cómo elegir el enfoque adecuado para la tarea del agente](#agent-methods) en cada caso.
