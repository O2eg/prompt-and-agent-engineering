# Plantilla de prompt para clasificación {#11_1}

En el experimento con los prompts `A`, `B`, `C` y `D`, la decisión de publicar una foto dependía de un único dato. ¿Aparecía en ella una persona famosa? En todas las fotos se conocía el valor de `Famous person`. Ahora el servicio necesita cinco atributos. Pueden faltar campos y algunos pueden contener `UNKNOWN` en vez de `YES` o `NO`. El servicio debe distinguir tres resultados.

1. Si algún atributo conocido obliga a bloquear la foto, devuelve `false`. Los demás campos ya no cambian la decisión.
2. Si no consta ninguna infracción pero se desconoce algún atributo obligatorio, devuelve `null`. La aplicación envía la foto y los datos disponibles al equipo de moderación para que los revise.
3. Si conoces todos los atributos obligatorios y ninguno impide publicar la foto, devuelve `true`.

Actualiza el esquema de respuesta antes de probar la plantilla. En el [ejemplo con dos decisiones posibles](#103-classification-gbnf-json-schema), `can_be_used` es de tipo `boolean`. Ese esquema excluye `null` incluso cuando las instrucciones exigen revisión manual.

```text
## TASK
Classify this record using only the supplied fields.
1. Return {"can_be_used":false} if any known blocking condition holds:
   Famous person = YES, Real photo = NO, Violence = YES,
   Nudity = YES, or Hate symbols = YES.
2. Otherwise return {"can_be_used":null} if any of those five fields
   is absent or has a value other than YES or NO (including UNKNOWN).
3. Otherwise return {"can_be_used":true}.
Person count and Face visible do not affect the decision.
Return only the JSON object.

## INPUT
Famous person: YES
Real photo: YES
Violence: UNKNOWN
Nudity: NO
Hate symbols: NO
```

La respuesta esperada es `{"can_be_used":false}`. Bajo esta política, `Famous person: YES` solo bloquea la publicación. La información que falta sobre `Violence` no puede cambiar esa decisión.

En cada fila, solo variamos `Famous person` y `Violence` en la descripción de la foto. Mantenemos `Real photo` establecido en YES, y tanto `Nudity` como `Hate symbols` establecidos en NO. La tabla compara las decisiones esperadas con las respuestas obtenidas en una ejecución separada de [Qwen3.5-4B Q6_K](#prompt-order-reproduction). Enviamos el bloque de texto anterior a `/completion`, sin salir de la línea, utilizando los ajustes de la ejecución de control y el esquema que se detalla a continuación.

| Persona famosa | Violencia | Resultado según la regla | Respuesta de Qwen |
| --- | --- | --- | --- |
| YES | UNKNOWN | `false` | `false` |
| NO | UNKNOWN | `null` | `null` |
| NO | El campo se omite. | `null` | **`true`** |
| NO | NO | `true` | `true` |

En el tercer experimento, eliminamos el campo `Violence` de la descripción de la foto. El servidor devolvió JSON válido, pero el modelo permitía la publicación. Sin ese campo, no podemos saber si alguien revisó la foto en busca de contenido violento. Por lo tanto, las reglas requieren una reseña manual (`null`). Solo la cuarta fila indica explícitamente que `Violence: NO`. Comparemos tanto el tipo como el valor de `can_be_used` con la respuesta de referencia.

```json
{"type":"object","properties":{"can_be_used":{"type":["boolean","null"]}},"required":["can_be_used"],"additionalProperties":false}
```

El nuevo esquema requiere `can_be_used` en cada respuesta. Para referir un caso para reseña humana, devuelva exactamente `{"can_be_used":null}`. Un objeto vacío `{}` y la cadena `"null"` en lugar del valor null fallan en la validación. De acuerdo con el equipo que consume la respuesta sobre cómo manejar cada uno de los tres valores posibles.

**Una vez que tengas los atributos**, puede comprobar la decisión en código sin ejecutar un modelo. La función primero busca por alguna razón bloquear la publicación, luego verifica si los datos están completos. Revertir esos pasos enviaría incorrectamente el primer caso en la tabla para su reseña humana.

**Para esta actividad**, guarda la función en el archivo `policy.py`. Desde el mismo directorio, ejecuta el siguiente comando: `python3 -c "from policy import decide; print(decide({}), decide({'Famous person': 'YES'}))"`. Se espera que el resultado sea `None False`. Esto comprueba las reglas localmente, utilizando dos diccionarios de Python. No es necesario utilizar un servidor.

```python
def decide(record):
    blocking = {"Famous person": "YES", "Real photo": "NO",
                "Violence": "YES", "Nudity": "YES", "Hate symbols": "YES"}
    if any(record.get(k) == v for k, v in blocking.items()):
        return False
    if any(record.get(k) not in ("YES", "NO") for k in blocking):
        return None
    return True
```

Cuando se serializa el resultado en formato JSON, el valor `None` en Python se convierte en `null`. Es necesario evaluar la exactitud de la extracción de atributos por separado.

!!! analogy "Analogía cotidiana"
    Supongamos que la etiqueta de un paquete indica que contiene un artículo prohibido. El empleado rechaza el paquete, incluso si nadie ha registrado su peso. Si el contenido del paquete está permitido, pero falta el peso requerido, el empleado pesa primero el paquete. Dejar en blanco el mensaje de regalo opcional no afecta la procesión de envío.

## Cómo adaptar la plantilla a tus reglas de clasificación {#10_1}

<span id="102"></span><span id="104"></span>**Conserva el significado al extraer los campos.** Si falta información, usa `UNKNOWN`. El valor `NO` significa que se ha comprobado la ausencia de ese atributo.

<span id="103-override-"></span><span id="105"></span>**Indica qué atributos impiden publicar una imagen.** Prueba cada uno por separado. Por ejemplo, fija `Famous person: YES` y asigna al resto de los campos valores que permitan la publicación. El resultado esperado es el rechazo (`false`).

<span id="101"></span><span id="106"></span>**Prueba un cambio a la vez.** En la primera comparación, mueve todo el bloque de datos. Para comprobar si influye la posición de un campo dentro del bloque, haz otra prueba en la que solo cambies ese campo de lugar.

<span id="107-chain-of-thought"></span>**Indica cómo comprobar el fundamento de la decisión del modelo.** Si necesitas una explicación, pide que cite la regla que impide publicar la foto o un dato de su descripción (por ejemplo, `Famous person: YES`). Coteja la cita con el texto que enviaste al modelo. El esquema anterior solo admite `can_be_used`. Para añadir `rule` o `evidence`, amplía el esquema y actualiza el validador. También puedes pedir la explicación en otra solicitud.
