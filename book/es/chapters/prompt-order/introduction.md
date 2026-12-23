# Parte 3. Cómo afecta el orden del prompt a la respuesta {#llm}

## ¿Qué prompts de moderación de fotos vamos a comparar? {#_11}

Supongamos que las reglas de moderación de tu aplicación prohíben publicar fotos de personas famosas, pero el clasificador a veces las permite. ¿Cambiaría su decisión si pusieras la regla antes de la descripción de la foto? Empieza por [comparar cuatro variantes del prompt](#2), prueba la [plantilla de clasificación](#11_1) y repasa la [lista de comprobación](#14-).

!!! use-cases "Cuándo te será útil"
    - Comprobar si mover la instrucción al principio cambió la exactitud del clasificador.
    - Aislar qué mejoró la clasificación cuando alguien movió la regla y recortó la descripción a la vez.

Para medir el efecto del orden, prepara dos solicitudes por foto. En la primera, coloca la regla que prohíbe publicar fotos de personas famosas antes de la descripción. En la segunda, coloca esa misma regla después de la descripción. Conserva el modelo, los roles de los mensajes, los separadores y el texto de cada bloque. Compara ambas respuestas con la decisión que tomó de antemano el equipo de moderación.

## Cuándo conviene aplicar en el código una regla de publicación de fotos {#1-llm}

Si el único motivo para bloquear la foto es que aparezca una persona famosa, basta con conocer el valor booleano de `famous_person`. En Python, convierte primero `YES` en `True` y `NO` en `False`. Después calcula `can_be_used = not famous_person`. Aplicar `not` directamente a `"YES"` o `"NO"` da `False` en ambos casos porque ninguna cadena está vacía. Si falta el dato o se desconoce su valor, envía la foto a revisión.

!!! distinction "Conceptos que suelen confundirse"
    - **Extracción del atributo.** El modelo deduce de la descripción de la foto si aparece alguien famoso. Verifica el campo `famous_person`.
    - **Aplicación de la regla.** Prueba la función sin llamar al modelo. Con `famous_person = True` debe bloquear la publicación (`can_be_used = False`). Con `famous_person = False` debe permitirla (`can_be_used = True`).

En el [siguiente ejemplo](#2), dejamos que el modelo decida si se puede publicar una foto. Así podemos observar qué ocurre cuando intercambiamos la posición de la regla y la descripción.
