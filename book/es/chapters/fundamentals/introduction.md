# Escribimos código más rápido. ¿Seguimos entendiendo cómo funciona? {#- data-toc-label="Cómo leer este libro"}

«Si sigo escribiendo cada línea de código por mi cuenta, ¿cómo voy a seguir el ritmo de quienes ya usan la IA? Y si cada vez dejo más trabajo en manos de un agente, **¿de dónde voy a sacar la experiencia que necesito?**»

¿Has pasado alguna vez un día entero buscando un error que se corregía con una sola línea de código? Imagina que intentas averiguar por qué la interfaz vuelve al idioma predeterminado cada vez que alguien guarda su perfil. Al acabar el día sabes cómo pasa la solicitud por tres servicios, dónde se pierde la preferencia de idioma y por qué los tres servicios indican que todo ha ido bien.

Ahora imagina que un agente de IA encuentra y corrige el fallo en un minuto. Apenas has empezado la jornada y ya puedes cerrar la incidencia. Es fácil calcular cuánto tiempo has ahorrado. Cuesta mucho más saber qué te has perdido.

**Al desarrollar software cambian dos cosas. Cambia el programa y cambia tu manera de entender cómo funciona.** El primer cambio queda en el historial de Git. El segundo se hace evidente un mes después, cuando alguien del equipo comenta que a los usuarios se les borra la configuración de la zona horaria y tú ya sabes dónde buscar.

Si estás empezando, quizá te preocupe que [desaparezcan las tareas sencillas](#agent-mentoring). Esas tareas te permiten tomar tus primeras decisiones por tu cuenta. Con años de experiencia, la preocupación puede ser otra. En una semana, tu equipo ha modificado con ayuda de los agentes más código del que has podido leer. Si te llaman de madrugada, ¿sabrás restablecer el servicio?

**¿Quién se queda con el tiempo que ahorras?** Si cada incidencia que cierras deja paso de inmediato a la siguiente, quizá tengas aún menos tiempo para pensar. Podrías reservar una parte para experimentar y [pedirle al agente que haga de mentor](#agent-learning-roles).

> Muéstrame cómo reproducir la pérdida de la preferencia de idioma en la versión anterior a la corrección. De momento no me digas la causa. Voy a predecir qué datos recibe y envía cada uno de los tres servicios. Después ayúdame a comprobar mis hipótesis una por una.

Hay otro motivo para reservarte parte del trabajo. Ese instante en el que, después de varias hipótesis fallidas, por fin entiendes lo que ocurre quizá sea justo lo que más te gusta de programar.

Para decidir qué delegar en un agente solemos empezar por lo que sabe hacer hoy. También merece la pena preguntarse **¿qué quiero saber hacer dentro de un año y qué parte de la tarea de hoy debería resolver por mi cuenta para conseguirlo?**

**Cómo leer este libro**

Las tres primeras partes explican cómo genera una respuesta un modelo de lenguaje, por qué puede cambiar si reordenas las instrucciones y cómo averiguar si un prompt nuevo funciona mejor.

La cuarta parte trata del desarrollo de software con agentes. Veremos [cómo funciona un agente de programación y qué puedes controlar](#agent-development) al investigar por qué una aplicación pierde el idioma elegido por el usuario. Si ya programas con agentes, descubre [qué errores pueden pasar por alto las pruebas de un agente](#agent-test-audit) y [cómo seguir entendiendo el sistema a medida que crece](#agent-system-understanding).

**¿Es tu primer contacto con el aprendizaje automático?** Empieza con cinco ejemplos breves. Basta con saber leer tablas y JSON. Encontrarás todos los datos en el libro. Intenta predecir el resultado antes de leer la explicación.

1. [Clasifica cuatro reseñas](#task-acceptance). ¿Qué palabras expresan la opinión de quien escribe sobre el producto?
2. [Compara dos prompts con 100 incidencias de soporte](#eval-paired-holdout). ¿Cuántos errores corrigió el nuevo prompt? ¿Cuántos introdujo?
3. [Busca el fragmento del documento P2 que nunca llegó al modelo](#rag-evidence). ¿Por qué una cita exacta dio lugar a una respuesta incorrecta?
4. [Sigue la selección de un token](#greedy-sampling). ¿Cuándo puede elegir el modelo el segundo token más probable?
5. [Examina una respuesta JSON truncada](#11-temperature00-top_k1-grammar). ¿Por qué puede quedar incompleta aunque empiece bien?

El **curso básico** reúne los capítulos del itinerario principal. Después de los cinco ejemplos, empieza por [cómo funciona un modelo](#i). Usa «Continuar el curso básico» para saltarte los capítulos opcionales. Puedes dejar los de **ampliación** para una segunda lectura y acudir a los de **consulta** cuando los necesites. La barra de progreso indica cuántos temas has completado en todo el libro.

**Cuánto tiempo reservar.** Calcula entre 17 y 30 horas para el curso básico con sus pruebas de conocimientos y entre 22 y 38 horas para el libro completo, incluidos los capítulos de ampliación y consulta. Añade de 4 a 8 horas para los ejercicios prácticos. Estas estimaciones se basan en la edición rusa y tienen en cuenta la lectura del texto, las tablas, el código, las preguntas y los repasos. Reserva tiempo aparte para instalar el software y descargar el modelo.

**¿Ya tienes una tarea en mente?** Elige un itinerario en la tabla.

| Qué quieres hacer | Por dónde empezar y qué leer después |
| --- | --- |
| Dar una tarea al modelo y comprobar su respuesta | [Define qué cuenta como respuesta correcta](#task-acceptance), [comprueba que la solicitud cabe en la ventana de contexto](#11-context-window) y [compara dos prompts con los mismos datos](#eval-paired-holdout). Si la respuesta se basa en documentos, [coteja la cita con el original](#rag-evidence). |
| Controlar la generación de texto | Averigua [cómo se elige un token](#greedy-sampling), [qué cambia con la temperatura](#21-temperature) y [cuándo termina la generación](#6). Usa el ejemplo de JSON para [comprobar qué garantiza una gramática](#11-temperature00-top_k1-grammar). |
| Elegir cómo redactar el prompt | Decide [si conviene aplicar la regla en el código](#1-llm), [compara dos órdenes de los bloques del prompt](#2) y prueba la [plantilla de clasificación](#11_1) y la [lista de verificación del prompt](#14-). |
| Decidir qué delegar y revisar el cambio propuesto | [Revisa el planteamiento de la tarea](#agent-spec-challenge), [acuerda quién toma cada decisión](#agent-delegation-scope) y [sigue el recorrido de los datos](#agent-trace-behavior). Intenta [predecir las consecuencias de la corrección](#agent-review-prediction). |
| Decidir cuándo insistir si el agente discrepa | [Distingue un requisito de una hipótesis](#agent-design-brief), [examina las consecuencias de imponer una solución](#agent-design-pressure) y [pon a prueba los dos argumentos](#agent-design-evidence). |
| Mantener tu autonomía al trabajar con IA | Identifica [qué decisiones te corresponden](#agent-skill-priorities), [localiza el paso en el que necesitas una pista](#agent-independence) y [elige un ejercicio](#agent-skill-practice). |
| Aprender una tecnología con un agente | [Elige el papel del agente](#agent-learning-roles), [pídele que revise tu solución](#agent-reverse-review) y [ponte a prueba con otra tarea](#agent-learning-lab). |
| Orientar a quien empieza a programar | [Elige una tarea y decide cuánta ayuda ofrecer](#agent-mentoring-steps). Pide a la persona que [lea el contrato del método por su cuenta](#agent-reading-docs) y [vuelve a evaluar esa habilidad más adelante](#agent-mentoring-assessment). |
| Preparar un proyecto para trabajar con agentes | Estudia la [estructura de directorios del proyecto](#agent-project-records). Documenta [las reglas en `AGENTS.md`](#agent-repo-instructions) y [los pasos para explorar el código en `S.md`](#agent-session-warmup). |
| Convertir una buena solución en una regla reutilizable | Pide al agente que [compare ejemplos](#agent-rule-examples), [distinga las convenciones vigentes de las excepciones heredadas](#agent-rule-exceptions) y [pruebe la regla en una sesión nueva](#agent-rule-adoption). |
| Añadir un diálogo a la interfaz gráfica de usuario (UI) | [Compara dos diseños](#agent-ui-composition), [indica al agente qué componentes del kit de UI debe usar](#agent-ui-brief) y [revisa el resultado visualmente](#agent-ui-review). Después, [guarda una captura de referencia](#agent-ui-golden). |
| Detectar incoherencias con el sistema de diseño | [Pide al agente que revise las pantallas](#agent-ui-audit), identifica los estados que faltan en los componentes comunes y [comprueba cómo se comportan los diálogos](#agent-ui-review) tras la corrección. |
| Mantener al día la documentación | Decide [cuándo actualizar las especificaciones e instrucciones](#agent-docs-timing), [incluye el procedimiento de verificación en las reglas del proyecto](#agent-docs-rules) y [busca contradicciones en los archivos Markdown](#agent-docs-audit). |
| Configurar y probar el entorno de trabajo del agente (harness) | Prepara [datos y comandos de prueba](#agent-harness), [limita los permisos del agente](#agent-action-permissions) y [averigua por qué no arrancó una comprobación](#agent-harness-levels). |
| Crear un harness a partir de los scripts temporales del agente | [Identifica las operaciones comunes](#agent-harness-growth), [conecta las pruebas de la API y de la interfaz gráfica](#agent-harness-interfaces) y [mide el ahorro de tokens](#agent-harness-cost). |
| Obtener antes los resultados de cada cambio | [Mide la duración de cada etapa](#agent-cycle-timing), [selecciona pruebas de los componentes afectados](#agent-affected-tests), [investiga qué trabajo se repite](#agent-cycle-cache) e [incorpora al harness el método más rápido](#agent-cycle-harness). |
| Probar la misma versión en local, en CI y en preproducción | [Prepara datos comunes y un caso de prueba](#agent-test-environments), [despliega una imagen ya probada en una máquina virtual](#agent-stage-delivery) e identifica qué versión atendió la solicitud. |
| Encargar una tarea larga a un agente | [Elige una tarea adecuada](#agent-autonomy-fit), [fija un objetivo verificable](#agent-autonomy-coverage) y [limita el tiempo de ejecución y los permisos](#agent-autonomy-run). |
| Continuar una conversación larga con un agente | [Decide si debes compactar el contexto](#agent-compact) y [comprueba que el agente recuerda las restricciones](#agent-compact-check). |
| Practicar la corrección de un error con un agente | [Reproduce el error de búsqueda del pedido A-17](#agent-first-observation), [documenta los requisitos](#agent-spec-example) y [automatiza la comprobación](#agent-script-parity). |
| Entregar una funcionalidad en pequeños incrementos | [Elige un escenario](#agent-feature-milestones), [pruébalo desde la perspectiva del usuario](#agent-order-criteria) y decide [si conviene iniciar el siguiente incremento](#agent-entropy-routine). |
| Seguir entendiendo un sistema que los agentes modifican a gran velocidad | [Compara varios cambios](#agent-system-understanding), [actualiza el mapa de componentes](#agent-architecture-map) y [haz inventario con los agentes](#agent-system-inventory). Decide [cuándo retomar el desarrollo de funcionalidades](#agent-development-pace). |
| Saber cuándo una funcionalidad ya es suficientemente buena | [Define qué significa «terminado»](#agent-done-criteria), [valora la utilidad de otra iteración](#agent-diminishing-returns) y [limita el número de intentos](#agent-iteration-budget). Añade el [criterio de parada a AGENTS.md](#agent-good-enough-rules). |
| Estabilizar un cambio y preservar la arquitectura | [Busca implementaciones duplicadas de una regla](#agent-entropy-signals), [contrasta los hallazgos de las revisiones](#agent-review-example) y [comprueba que la refactorización mantuvo el comportamiento](#agent-entropy-refactor). |
| Preparar un proyecto en crecimiento para la siguiente funcionalidad | [Decide cuándo reorganizar el código](#agent-growth-timing), [delimita los módulos](#agent-growth-boundaries) y [estima si compensará refactorizar](#agent-growth-lab). Si cada equipo publica sus componentes por separado, [planifica una migración por etapas](#agent-growth-migration). |
| Decidir qué cambios aplazar | [Comprueba si la complejidad está justificada](#agent-complexity), [aclara los compromisos con los clientes actuales](#agent-growth-legacy) y [define cuándo reanudar el desarrollo](#agent-pause). |
| Evaluar qué aporta un agente al equipo | [Calcula el esfuerzo hasta la aceptación](#agent-team-effort) y [comprueba si otra persona puede continuar sin el historial del chat](#agent-human-handoff). |
| Organizar el uso de la IA en un equipo | [Determina qué datos y herramientas se pueden usar](#agent-team-data), [asigna responsabilidades](#agent-team-ownership) e [incluye el tiempo de verificación en las estimaciones](#agent-team-deadlines). |
| Mostrar tu contribución al proyecto | [Compara lo que pide el usuario con su objetivo real](#agent-value-decisions) y [comprueba el efecto de tu decisión](#agent-value-evidence). |
| Proteger una corrección con una prueba de regresión | [Introduce un fallo conocido en una copia del código](#agent-independent-verification), [añade la prueba que falta](#agent-regression-suite) y [comprueba de dónde sale el resultado esperado](#agent-verifier-audit). |
| Revisar las pruebas escritas por un agente | [Busca pruebas que no detecten un fallo](#agent-test-audit) y examina qué cambió el agente en ellas. |
| Aumentar la cobertura con pruebas útiles | [Interpreta un informe de cobertura](#agent-coverage-report), [busca un fallo que se escape incluso con el 100 % de cobertura](#agent-coverage-lab) y [fija un objetivo para el proyecto](#agent-coverage-target). |
| Organizar revisiones independientes | [Reparte los enfoques de revisión y entrega a los agentes la misma versión del código](#agent-review-input), [compara sus conclusiones sobre un caso](#agent-review-example) y [verifica las correcciones antes de integrar los cambios](#agent-review-decision). |
| Revisar un cambio grande escrito por un agente | [Decide con qué detalle leer el código](#agent-review-depth) y [comprueba tu predicción con un caso nuevo](#agent-review-prediction). |
| Retomar el trabajo en una sesión nueva | [Guarda el registro de trabajo del agente](#agent-work-journal), [repite la última comprobación documentada](#agent-resume-journal) y [retoma el plan de desarrollo](#agent-next-milestone). |
| Cambiar de modelo o de cliente de agentes | [Traslada las comprobaciones del cliente al proyecto](#agent-portable-workflow), [prueba la alternativa y prepara un plan de vuelta atrás](#agent-switch-trial). |

Si no conoces un término, abre el [mapa de conceptos](#vi). Cada término enlaza con la sección que lo explica. Para consultar parámetros concretos de generación, usa la [guía de decodificación](#appendix-a).

Para el ejercicio de búsqueda del pedido A-17 necesitarás Python 3 y un directorio vacío. Para el [experimento sobre el orden del prompt](#prompt-order-reproduction), puedes preparar los datos sin un modelo y después iniciar un servidor local.

En este libro, expresiones como «el modelo sabe» o «el modelo elige» describen el comportamiento que observamos con una entrada concreta. Los experimentos con prompts conservan las instrucciones originales en inglés. Traducir una instrucción cambia el experimento. Si tu aplicación usa otro idioma, repite la comparación en ese idioma con los mismos registros.
