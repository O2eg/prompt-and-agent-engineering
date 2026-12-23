# 4. Cómo limitar el formato de la respuesta con una gramática GBNF {#4-grammar-gbnf}

## 4.1 Cómo restringe la gramática la elección del siguiente token {#41-grammar}

El GBNF describe qué cadenas son válidas. El decodificador registra cuánto de la gramática se ha cumplido en el prefijo generado, incluyendo cualquier estructura anidada. Un candidato solo puede ser aceptado si su texto se ajusta a esa gramática. Una respuesta completa debe seguir la gramática, pero una solicitud interrumpida puede dejar al cliente solo un prefijo.

!!! analogy "Analogía cotidiana"
    Supongamos que un número de vuelo debe consistir en dos letras seguidas de tres dígitos. Después de `AB`, la cadena `12` es una continuación válida, pero `1X` rompe el formato. El número completo `AB123` está bien formado. Todavía tienes que consultar el horario para ver si el vuelo se ejecuta hoy.

## 4.2 Cómo definir la estructura de la respuesta con JSON Schema {#42-json-schema}

La forma en que se transmite el esquema de respuesta depende del endpoint de la API que utiliza su aplicación en el servidor llama.cpp.

- Para `/completion`, ingresa `json_schema` o `grammar`. [Dos solicitudes completas](#103-classification-gbnf-json-schema) se describen en §10.
- Para `/v1/chat/completions`, coloque el campo `response_format` del ejemplo a continuación, en el mismo nivel que los campos `messages` en el cuerpo de la solicitud.

llama.cpp convierte la parte del JSON Schema que está soportada en una gramática. Sin embargo, es posible que algunas limitaciones se pierdan durante este proceso. Verifica que el objeto resultante sea válido utilizando las herramientas de validación proporcionadas por su esquema. [Soporte para JSON Schema en llama.cpp](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/grammars/README.md#json-schemas--gbnf)

!!! misconception "Error frecuente"
    «Si la respuesta pasa la validación de JSON Schema, la clasificación es correcta».

    Supón que el esquema admite `positive`, `negative` y `neutral`. Para «Llegó roto y lo devolví enseguida», `positive` pasa la validación de valores permitidos. Contrasta la etiqueta con la reseña para detectar el error.

Para este ejemplo, considera una tarea de clasificación separada con tres posibles etiquetas de sentimiento (`positive`, `negative` y `neutral`) y un campo numérico requerido llamado `confidence`. La tarea de cinco etiquetas en la Parte 1, que incluye `mixed`, necesita su propio esquema.

```json
{
  "response_format": {
    "type": "json_schema",
    "json_schema": {
      "name": "classification",
      "strict": true,
      "schema": {
        "type": "object",
        "properties": {
          "label": { "type": "string", "enum": ["positive", "negative", "neutral"] },
          "confidence": { "type": "number" }
        },
        "required": ["label", "confidence"],
        "additionalProperties": false
      }
    }
  }
}
```

¿Cumple `{"label":"positive","confidence":2}` el esquema que exige un campo numérico `confidence`? Sí. El esquema exige que aparezca `confidence` y el tipo `number` admite el valor 2. El nombre del campo no impone ningún intervalo. Si la aplicación espera un valor entre 0 y 1, indica esos límites en el esquema y compruébalos al recibir la respuesta. Aun así, tendrás que medir hasta qué punto esos valores predicen que la etiqueta es correcta.

## 4.3 Cómo combinar GBNF con la decodificación voraz {#43-greedy}

La gramática GBNF puede limitar las continuaciones permitidas, tanto en el modo de selección voraz como en el modo de selección aleatoria. El primer modo selecciona a un líder entre los candidatos permitidos restantes. El segundo modo permite la selección de diferentes continuaciones, si se aplican filtros a ellas.

### ¿Qué pasa si la gramática excluye el token más probable? {#_8}

Supón que después de `{"answer":` el candidato con mayor puntuación es `maybe`, pero el campo exige un booleano. Si se aplica la máscara de la gramática antes de elegir, `maybe` queda excluido. Si llama.cpp prueba primero ese candidato y comprueba que no es válido, repite la selección con la máscara aplicada. Ambos procedimientos funcionan también con temperatura cero. [Orden de evaluación de los candidatos](#11)

### Cómo validar el JSON generado {#_9}

En primer lugar, analiza la respuesta del modelo en formato JSON. Luego, verifica los tipos de campos y las restricciones del esquema. Finalmente, compara los valores de los campos con los datos originales y con las reglas establecidas para la tarea. Por ejemplo, si un producto no puede ser publicado de acuerdo con su descripción, entonces la respuesta `{"can_be_used":true}` aún pasará la verificación del esquema, ya que solo hay un campo booleano obligatorio: `can_be_used`.

## 4.4 Cómo depurar una gramática GBNF {#44-grammar}

1. Cuando un JSON se interrumpe, verifica la razón de la interrupción, `n_predict`, el contexto disponible y las cadenas `stop`. Asegúrate de que la aplicación haya recopilado todas las partes de la respuesta transmitida.
2. Si la respuesta es completa, pero los campos no cumplen con las expectativas, verifica la dirección de la API y los nombres de los parámetros: `json_schema` para `/completion`, `response_format` para `/v1/chat/completions`. Además, asegúrate de que las palabras clave del esquema JSON estén correctamente soportadas.
3. Si, durante una verificación separada, la gramática rechaza una línea válida, deja de lado una regla sospechosa. En cuanto a la regla «dos letras y tres dígitos», verifica que `AB123` sea aceptado, mientras que `AB12` sea rechazado como una línea incompleta. Si se esperan ambos resultados, vuelve a la regla anterior y repite la verificación.
4. Si los tipos son correctos, pero los valores son incorrectos, entonces verifique el prompt y los datos en los ejemplos que tienen respuestas conocidas. La extensión «top-K» en sí no corrige tales errores.

---
