# Cómo mantener la coherencia de la interfaz gráfica de usuario (UI) al trabajar con agentes {#agent-ui-consistency data-edition-fallback="agent-harness-interfaces"}

Imagina que tus usuarios conocen de memoria el cuadro de diálogo «Crear carpeta». Saben dónde escribir el nombre y qué botón pulsar. Le pides a un agente que añada el cuadro de diálogo «Crear grupo». El agente reutiliza los campos y botones del proyecto, y el grupo se guarda correctamente. ¿Por qué tienen que buscar los usuarios un botón que ya conocían tan bien?

**UI** viene del inglés *user interface* y significa «interfaz de usuario». Vamos a comparar dos diálogos para ver cómo describirle al agente la interfaz gráfica de una aplicación. ¿Qué elementos puede tomar de la biblioteca de componentes del proyecto? ¿Dónde debe colocarlos? ¿Cómo deben responder a las acciones del usuario?

## Por qué un kit de UI no basta para que los diálogos de la aplicación sean coherentes {#agent-ui-composition}

!!! principle "Principio de ingeniería"
    **Muéstrale al agente el diálogo completo y explica para qué sirve cada elemento.** El kit de UI puede ofrecer varios tipos de botones. Lo que el usuario quiere hacer determina qué botón destacar y dónde explicar por qué ha fallado la operación.

**Prueba a revisar los dos prototipos.** En ambos, el usuario ha escrito un nombre que ya está en uso. El equipo aprobó el primer diseño. El agente usó los mismos componentes en el segundo. ¿Qué diferencias obligan al usuario a buscar de nuevo cómo realizar una acción que ya conoce?

<div role="img" aria-label="En «Crear carpeta», el título está a la izquierda y el error debajo del campo. Abajo a la derecha aparecen «Cancelar» y «Crear», con «Crear» resaltado. En «Crear grupo» el título está centrado, los botones aparecen a la izquierda en orden inverso, se resalta «Cancelar» y el error queda debajo de los botones.">
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,21rem),1fr));gap:1rem;margin:1rem 0">
  <div style="display:grid;gap:.45rem">
    <strong><code>A</code>. Cuadro de diálogo aprobado</strong>
    <div style="background:var(--panel);border:1px solid var(--line-strong);border-radius:.5rem;padding:1.2rem">
      <div style="font-size:1.15em;font-weight:700;margin-bottom:1rem">Crear carpeta</div>
      <div style="font-size:.9em;color:var(--muted)">Nombre</div>
      <div style="margin-top:.25rem;padding:.45rem .7rem;border:1px solid var(--line-strong);border-radius:.3rem;background:var(--input-bg)">Materiales</div>
      <div style="color:var(--quiz-incorrect);font-size:.9em;margin-top:.25rem">Ya se utiliza este nombre</div>
      <div style="display:flex;flex-wrap:wrap;justify-content:flex-end;gap:.6rem;margin-top:1rem">
        <span style="padding:.3rem .9rem;border:1px solid var(--line-strong);border-radius:.3rem">Cancelar</span>
        <span style="padding:.3rem .9rem;border:1px solid var(--accent);border-radius:.3rem;background:var(--accent);color:var(--accent-contrast);font-weight:700">Crear</span>
      </div>
    </div>
  </div>
  <div style="display:grid;gap:.45rem">
    <strong><code>B</code>. Nuevo cuadro de diálogo</strong>
    <div style="background:var(--panel);border:1px solid var(--line-strong);border-radius:.5rem;padding:1.2rem">
      <div style="font-size:1.15em;font-weight:700;margin-bottom:1rem;text-align:center">Crear grupo</div>
      <div style="font-size:.9em;color:var(--muted)">Nombre</div>
      <div style="margin-top:.25rem;padding:.45rem .7rem;border:1px solid var(--line-strong);border-radius:.3rem;background:var(--input-bg)">Materiales</div>
      <div style="display:flex;flex-wrap:wrap;gap:.6rem;margin-top:1rem">
        <span style="padding:.3rem .9rem;border:1px solid var(--line-strong);border-radius:.3rem">Crear</span>
        <span style="padding:.3rem .9rem;border:1px solid var(--accent);border-radius:.3rem;background:var(--accent);color:var(--accent-contrast);font-weight:700">Cancelar</span>
      </div>
      <div style="color:var(--quiz-incorrect);font-size:.9em;margin-top:.25rem">Ya se utiliza este nombre</div>
    </div>
  </div>
</div>
</div>

**¿Qué cambió en el diálogo `B`?** «Cancelar» pasó a la derecha de «Crear» y adoptó el color de la acción principal. Quien corrija el nombre y pulse por costumbre el botón resaltado puede perder lo que acaba de escribir. Además, los botones se desplazaron a la izquierda, el título quedó centrado y el mensaje de error aparece debajo de los botones, lejos del campo que hay que corregir.

<details open>
  <summary style="cursor:pointer;color:var(--accent-fg);font-weight:700">Cuadro de diálogo «Crear grupo» tras la revisión</summary>
  <div role="img" aria-label="Diálogo corregido. Título a la izquierda, error debajo del campo y botones abajo a la derecha, con «Crear» resaltado." style="max-width:32rem;margin:1rem auto;background:var(--panel);border:1px solid var(--line-strong);border-radius:.5rem;padding:1.2rem">
    <div style="font-size:1.15em;font-weight:700;margin-bottom:1rem">Crear grupo</div>
    <div style="font-size:.9em;color:var(--muted)">Nombre</div>
    <div style="margin-top:.25rem;padding:.45rem .7rem;border:1px solid var(--line-strong);border-radius:.3rem;background:var(--input-bg)">Materiales</div>
    <div style="color:var(--quiz-incorrect);font-size:.9em;margin-top:.25rem">Ya se utiliza este nombre</div>
    <div style="display:flex;flex-wrap:wrap;justify-content:flex-end;gap:.6rem;margin-top:1rem">
      <span style="padding:.3rem .9rem;border:1px solid var(--line-strong);border-radius:.3rem">Cancelar</span>
      <span style="padding:.3rem .9rem;border:1px solid var(--accent);border-radius:.3rem;background:var(--accent);color:var(--accent-contrast);font-weight:700">Crear</span>
    </div>
  </div>
</details>

Ambos diálogos sirven para crear un objeto con solo escribir su nombre. Por eso tiene sentido compartir una plantilla. En un diálogo de eliminación irreversible, el equipo debe decidir por separado qué acciones ofrecer y cuál es la opción más segura por defecto.

**Qué decisiones conviene documentar en el sistema de diseño del proyecto**

| Nivel | Qué buscar en el proyecto | Cómo puede desviarse el agente |
| --- | --- | --- |
| Tokens de diseño (valores de estilo con nombre) | El color de los errores en el tema activo, la tipografía del título y el espaciado entre campos. | Fija en el código el color del tema claro. Con el tema oscuro, el texto apenas se lee. |
| Kit de UI | Un campo con etiqueta y mensaje de error. Botones para acciones principales y secundarias. | Crea una copia local del botón y omite el estado de espera. |
| Plantilla de diálogo | La disposición del título, el contenido y las acciones. | Reorganiza el diálogo y cambia el orden habitual de las acciones. |
| Reglas de interacción | ¿Dónde queda el foco? ¿Qué hace la tecla Intro? ¿Cómo se conserva lo escrito si hay un error? | Reproduce el aspecto del formulario, pero un doble clic envía dos solicitudes. |

La posición y los nombres de los elementos corresponden a esta aplicación. El orden puede cambiar según la plataforma y el sentido de escritura del idioma. Compara diálogos que cumplan la misma función en las mismas condiciones.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que le pides al agente que sustituya todos los botones por los del kit de UI. ¿Arreglaría el diálogo `B`? Los botones ya son de la biblioteca. Restablece la acción principal, el orden de los botones y la posición del error. Después, comprueba qué sucede al corregir el nombre.

## Cómo pedir al agente un diálogo que encaje en tu aplicación {#agent-ui-brief}

!!! principle "Principio de ingeniería"
    **Antes de editar el código, pide al agente que busque un diálogo en el que el usuario haga algo parecido.** Pídele que señale qué puede reutilizar y qué falta. Si empieza con una ventana vacía, tendrá que volver a tomar decenas de pequeñas decisiones que el equipo ya resolvió.

Supongamos que el agente debe crear el diálogo «Crear grupo». ¿Qué modelo le conviene seguir? «Crear carpeta» tiene un único campo para el nombre y comprueba que esté disponible. «Gestionar miembros del grupo» contiene una tabla, un buscador y acciones por lotes. La palabra «grupo» puede llevar al agente a elegir el segundo. Si se fija en los pasos que sigue el usuario, el primero encaja mejor.

**Ejemplo de instrucciones antes de escribir código**

> Estudia las reglas de diseño de los diálogos de la aplicación. Revisa el kit de UI y dos diálogos con un comportamiento similar. Busca la plantilla común para crear objetos a partir de un nombre. Indica en qué archivos está, qué componentes usa y qué estados admite. Averigua qué diálogos antiguos se consideran excepciones.
>
> Para «Crear grupo», muestra cómo quedarán el título, los márgenes, los campos, los botones y los mensajes de error. Describe cómo introducir el nombre con el teclado, esperar la respuesta del servidor y volver a enviar la solicitud tras corregirlo. Explica qué diferencias habrá respecto a «Crear carpeta» y qué requisito justifica cada una.
>
> De momento, deja el código intacto. Si falta algún componente, especifica qué comportamiento necesitas y en qué otros lugares haría falta.

En la aplicación del ejemplo, el agente encuentra `CreateByNameDialog`. El componente ya define la cabecera, los campos, los errores y el orden de los botones. Solo hay que pasarle los textos traducidos y la operación de guardado para cada tipo de objeto. El formulario de grupos puede reutilizarlo con su propia llamada a la API. Copiar las comprobaciones de permisos de las carpetas sería un error.

**Al aprobar el plan, indica qué diferencias son aceptables.** Pide que el agente muestre el nuevo diálogo en las mismas condiciones que el original. La lista de componentes reutilizados facilita la revisión del código. Las capturas y las pruebas de interacción permiten comprobar qué ve el usuario y qué puede hacer.

**Qué dejarle al siguiente agente.** Una vez aprobado el diálogo «Crear grupo», pide al agente que [redacte una regla para el proyecto](#agent-rule-adoption). Puedes incluirla en el archivo `AGENTS.md` del directorio que contiene el código de los diálogos.

> Si para crear un objeto basta con escribir su nombre, usa `CreateByNameDialog`. Consulta los diálogos «Crear carpeta» y «Crear grupo». La plantilla determina el orden de los botones y la posición de los errores. Si el nombre ya está en uso, conserva el texto para que el usuario pueda corregirlo. Mientras el servidor procesa la solicitud, pulsar Intro de nuevo no debe enviar otra. Si necesitas más campos, busca primero un formulario del proyecto que tenga campos similares.

!!! result-check "Cómo comprobar el resultado"
    Pide al agente que diseñe un diálogo para cambiar el nombre de un grupo. ¿En qué se diferencia de «Crear grupo»? Hay que mostrar el nombre actual, decidir qué ocurre si se confirma sin modificarlo y comprobar qué pasa al cancelar. Si el diálogo de creación deja estas cuestiones abiertas, el agente debe buscar otro ejemplo de cambio de nombre o pedir que se aclaren los requisitos.

## Cómo revisar el aspecto de un diálogo con un agente {#agent-ui-review}

!!! principle "Principio de ingeniería"
    **Revisa qué componentes eligió el agente, cómo los distribuyó y cómo reacciona la aplicación a las acciones del usuario.** El código te dice de dónde sale un color. Una captura permite ver si el texto se lee bien. Para comprobar si el teclado funciona como esperas, ejecuta la aplicación.

| Comprobación | Qué pedirle al agente | Qué defecto puede detectar |
| --- | --- | --- |
| Análisis estático | Busca componentes prohibidos y valores de color o espaciado escritos a mano donde corresponda usar tokens de diseño. Ten en cuenta las excepciones permitidas. | El diálogo usa un color fijo para los errores en vez del que define el tema. |
| Revisión de arquitectura | Compara el formulario con la plantilla común y busca comportamientos que se hayan implementado dos veces. | Ahora hay que mantener en dos sitios la elección del botón principal y la lógica que evita los envíos duplicados. |
| Comparación visual | Abre los dos diálogos en el mismo estado con el [harness de UI](#agent-harness-interfaces). Guarda las capturas por pares. | Un mensaje de error largo tapa los botones o hace que parte del diálogo quede fuera de la pantalla. |
| Prueba de interacción | Rellena el formulario con el teclado. Prueba a enviarlo otra vez mientras esperas la respuesta del servidor de pruebas. Cuenta las solicitudes. | Se pierde el foco, desaparece el nombre escrito o se crean dos grupos. |

**Escenarios de comparación.** Prepara una carpeta y un grupo que ya tengan el mismo nombre largo. Abre cada formulario vacío, escribe ese nombre y espera a que aparezca el error. Corrige el nombre y guarda los cambios. Repite la prueba con los temas claro y oscuro, en una ventana estrecha y en otro idioma de la aplicación con etiquetas más largas. Prueba también qué ocurre si el servidor tarda en responder. Da prioridad a las combinaciones que ya hayan causado problemas en el producto.

**Instrucciones para un agente de revisión independiente**

> Abre los cuadros de diálogo «Crear carpeta» y «Crear grupo» en la misma versión de la aplicación, con el mismo tamaño de ventana y la misma escala de texto. Compara los títulos, los campos, los mensajes de error, los botones y el orden del foco. Documenta cada diferencia con dos capturas o un registro de las acciones. Indica qué componente interviene, cómo afecta al usuario y qué regla usaste para compararlo. Enumera aparte las diferencias permitidas. Conserva intactos el código y las capturas de referencia.

Si el cliente del agente no permite abrir la aplicación o el modelo no admite imágenes, pídele al agente que revise el script de prueba y deja la revisión de las capturas en manos de un desarrollador. Distingue en el informe qué se comprobó en el código y qué se verificó al comparar las imágenes.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que una captura muestra «Crear» desactivado mientras se espera la respuesta del servidor. Pide al agente que vuelva a pulsar Intro durante la espera. Comprueba en los registros y en los identificadores de los grupos creados si esa segunda pulsación creó otro grupo. La captura por sí sola no responde a esa pregunta.

## Cómo usan las pruebas de regresión visual las capturas de referencia {#agent-ui-golden}

!!! principle "Principio de ingeniería"
    **Primero acuerda con el equipo cómo debe verse el nuevo diálogo.** Guarda una captura de la versión aprobada como referencia. La comparación automática detecta los cambios de aspecto. El equipo decide si son aceptables.

Una prueba de regresión visual compara el aspecto actual de un diálogo con una captura de ese mismo diálogo en el mismo estado. A la captura de referencia se la conoce como *golden image* y a la prueba como *golden test*. Para diseñar «Crear grupo» puedes guiarte por la disposición de «Crear carpeta». Compararlos píxel a píxel daría diferencias incluso en un diseño correcto, porque los títulos cambian.

1. **Prepara un estado reproducible.** Fija los datos, el idioma, el tema, las fuentes, la escala y el tamaño de la ventana. Espera a que se cargue el contenido y terminen las animaciones. Si aparece un reloj, fija la hora de prueba. Cuando haga falta, mantén referencias distintas para cada plataforma.
2. **Guarda la primera captura de referencia tras la revisión.** Por ejemplo, `create-group/duplicate-name.dark.ru.png` puede mostrar el error de nombre duplicado con el tema oscuro y la interfaz en ruso. Anota el comando para ejecutar la prueba y las características del entorno. Puedes usar [las capturas de Playwright](https://playwright.dev/docs/test-snapshots) o [matchesGoldenFile de Flutter](https://api.flutter.dev/flutter/flutter_test/matchesGoldenFile.html) para comparar imágenes.
3. **Si la prueba falla, examina las tres imágenes.** Abre la referencia, la captura actual y la imagen de diferencias. Si se desplazaron todas las etiquetas, revisa las fuentes y la escala. Si solo se corta una línea, comprueba el ancho del contenedor y la traducción. Aumentar la tolerancia puede ocultar un defecto real.
4. **Distingue entre corregir un defecto y actualizar la referencia.** Si el cambio fue accidental, recupera el aspecto acordado. Si fue deliberado, muestra los estados afectados en la revisión y actualiza las referencias aprobadas junto con el código. Evita que el agente regenere todas las capturas automáticamente cada vez que falle una prueba.

!!! result-check "Cómo comprobar el resultado"
    En una copia de la aplicación, intercambia los botones principal y secundario. La comparación visual debería detectarlo. Devuélvelos a su sitio y modifica solo el código que responde a la tecla Intro para que envíe dos solicitudes. La captura puede seguir coincidiendo con la referencia. La prueba de teclado debería detectar el envío duplicado.

## Cuándo ampliar el kit de UI y cómo revisar las pantallas de la aplicación {#agent-ui-audit}

!!! principle "Principio de ingeniería"
    **Antes de modificar muchas pantallas, averigua por qué los desarrolladores y los agentes prescinden de los componentes del kit de UI.** Si la biblioteca no admite un estado necesario, prohibir las soluciones locales deja a todos los equipos con el mismo problema.

| Qué se repite en varias pantallas | Qué comprobar antes de modificar el kit de UI |
| --- | --- |
| El componente existe, pero el agente no lo encuentra. | ¿Hay en el catálogo un ejemplo que se pueda buscar por la tarea del usuario? ¿Incluye un enlace a las reglas del proyecto? |
| Cada uso exige escribir el mismo código adicional. | ¿Se puede simplificar la llamada o trasladar el comportamiento común a una plantilla? |
| El formulario no muestra los errores del servidor junto al campo correspondiente. | ¿Les pasa también a otros formularios? ¿Se puede añadir ese estado sin alterar el comportamiento actual? |
| Las instrucciones apuntan a un componente obsoleto. | Una vez corregido el enlace, ¿encuentra un agente nuevo la versión correcta sin ayuda? |
| Falta el componente necesario. | ¿Para qué tareas hace falta? ¿Qué estados y formas de interacción debe admitir? |

**Cómo ampliar la biblioteca.** Imagina que tres equipos han añadido por separado un botón «Reintentar» que aparece cuando falla la carga de una lista. Comprueba primero que repetir la lectura sea seguro en los tres formularios. Si lo es, permite que el componente común reciba como parámetro opcional la función que vuelve a cargar la lista. Muestra en el catálogo tanto el estado normal como el de error con la opción de reintentar. Migra un formulario y comprueba que los demás sigan funcionando sin el nuevo parámetro antes de migrarlos. Si una operación crea registros, estudia por separado el riesgo de duplicarlos al reintentar.

**Cómo encargar una auditoría autónoma.** Supongamos que la aplicación tiene 150 pantallas. Empieza por cinco distintas. Incluye una que siga las reglas, otra con un defecto conocido y otra con una excepción justificada. Compara los hallazgos del agente con los de un desarrollador de la interfaz antes de iniciar la [auditoría de larga duración](#agent-autonomy-fit).

> Enumera las pantallas a las que se llega siguiendo los flujos de la aplicación. Busca también los diálogos que se abren desde el código. Compara cada pantalla con su plantilla. Trabaja en modo de solo lectura y usa datos de prueba. Guarda el informe cada diez pantallas. Dedica un máximo de dos horas a la auditoría. Detente antes si pierdes el acceso a la aplicación o encuentras reglas contradictorias.
>
> Para cada hallazgo, indica la pantalla, el archivo, el componente, la regla incumplida y las pruebas que lo demuestran. Señala qué pantallas solo pudiste revisar en el código. Agrupa los problemas que tengan la misma causa y enumera los estados pendientes de comprobar. Conserva intactos el código y las capturas de referencia.

**Cómo interpretar el informe.** En el ejemplo, el agente localizó 150 pantallas y revisó el código de cada una. Se pudieron abrir 120. En 18, una etiqueta larga tapaba el botón principal. Si 15 de ellas comparten plantilla, empieza por reproducir el problema en esa plantilla. Revisa las otras tres por separado. Quedan pendientes de inspección visual las 30 que no se pudieron abrir.

Una vez acordada la solución, corrige la plantilla común en una rama aparte. Muestra el resultado con una etiqueta normal y con una traducción larga. Comprueba las pantallas que ya usan la plantilla, incluidas las que nadie había señalado. Después, extiende el cambio a las demás. Corrige también las carencias detectadas en el kit de UI y en las pruebas automáticas.

!!! result-check "Cómo comprobar el resultado"
    Repite la auditoría con las mismas pantallas y las excepciones acordadas. Si ahora el agente solo consigue abrir 90 de las 120 pantallas que abrió antes, una lista de problemas más corta puede deberse a que ha revisado menos casos. Indica qué fallos se han corregido, cuáles son nuevos y qué casos han quedado sin comprobar.
