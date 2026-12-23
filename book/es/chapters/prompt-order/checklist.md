# Lista de verificación antes de publicar un prompt {#14-}

<span id="15"></span>Primero, decide qué atributos el modelo debe extraer y qué decisiones se pueden tomar en el código. Luego, compara los prompts antiguos y los nuevos con ejemplos de respuestas conocidas, como descripciones de fotos junto con las decisiones tomadas por los moderadores.

- ¿Se ha determinado cuándo se debe permitir la publicación (`true`), cuándo se debe prohibirla (`false`), o cuándo se debe dejar la decisión en manos del moderador (`null`)?
- ¿Se han conservado las reglas para la publicación en el «request», así como todos los campos que describen la foto, después de aplicar la plantilla de chat y cortar la longitud del contenido?
- ¿Cuando cambiaste el orden de los bloques en el prompt, el texto de los bloques, los separadores, los roles de los mensajes y el formato de las respuestas seguían siendo los mismos?
- ¿Se han conservado las versiones del modelo y los tiempos de ejecución? ¿Se han conservado también los parámetros de decodificación y el conjunto de semillas para el muestreo aleatorio?
- ¿Has contado por separado las aprobaciones indebidas, los rechazos erróneos y las respuestas sin etiqueta válida? El último grupo incluye errores de sintaxis JSON e incumplimientos del esquema. Si el esquema admite `null`, esa etiqueta indica revisión manual.
- ¿Cuántas veces autorizó el sistema la publicación cuando debía solicitar una revisión manual? ¿Cuántas veces devolvió `null` pese a tener datos suficientes para decidir?
- ¿El conjunto de pruebas incluye fotografías con una única base para la prohibición, sin ninguna característica de bloqueo, y con datos incompletos?
- ¿Se indica cuántos ejemplos se usaron y cuál es el denominador de cada métrica? Repetir la generación con distintas semillas y la misma descripción permite medir la variación de las respuestas para esa foto concreta.

**¿Qué denominador hay que elegir?** En el experimento con cuatro descripciones de fotos, dos exigían revisión manual porque se desconocía el valor de `Violence`. Cuando faltaba el campo, el modelo devolvió `true` y autorizó la publicación. ¿Qué proporción de las revisiones obligatorias se omitió? Una de dos, el 50 %. ¿Qué proporción del total de registros representó ese error? Uno de cuatro, el 25 %. El mismo error da lugar a dos porcentajes porque las preguntas son distintas.

<span id="16"></span>Si a la vez que cambias el orden de los bloques eliminas la explicación sobre la foto, ya no sabrás a cuál de los dos cambios atribuir la nueva etiqueta. Para separar ambos efectos, compara [las cuatro variantes del experimento](#2).

<span id="17"></span>Guarda el prompt elegido junto con las consultas de prueba, las respuestas esperadas y la configuración del modelo. En la cuarta parte veremos [cómo funciona un agente de programación](#agent-development) y cómo comprobar que ha corregido el fallo que notificó el usuario. Para estudiar un caso concreto, consulta los [ejemplos de clasificación](#9_1) y la [referencia sobre el formato de la solicitud](#appendix-a_1).
