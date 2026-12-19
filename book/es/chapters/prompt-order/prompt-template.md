# Plantilla de prompt para clasificación {#11_1}

En el experimento con los prompts `A`, `B`, `C` y `D`, la decisión de publicar una foto dependía de un único dato. ¿Aparecía en ella una persona famosa? En todas las fotos se conocía el valor de `Famous person`. Ahora el servicio necesita cinco atributos. Pueden faltar campos y algunos pueden contener `UNKNOWN` en vez de `YES` o `NO`. El servicio debe distinguir tres resultados.

1. Si alguna de las reglas de los atributos conocidos excluye la publicación, devuelve `false`. Los campos restantes no pueden cambiar esa decisión.
2. Si no hay ninguna violación conocida, pero un atributo requerido es desconocido, se devuelve el valor `null`. La aplicación envía la foto y la información disponible a un moderador para que la revise.
3. Si todos los atributos requeridos están conocidos y no hay ninguno que excluya la publicación, devuelve `true`.

Actualiza el esquema de respuesta antes de intentar usar la plantilla. En el [ejemplo de dos entradas](#103-classification-gbnf-json-schema), `can_be_used` tiene el tipo `boolean`. Ese esquema excluirá `null`, incluso cuando las instrucciones requieran una reseña humana.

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

<span id="101"></span><span id="106"></span>**Verifica cada cambio por separado.** En el primer comparativo, mueva todo el bloque de datos. Si deseas verificar la posición de un campo específico dentro de ese bloque, hazlo en un comparativo separado.

<span id="107-chain-of-thought"></span>**Indica cómo comprobar el fundamento de la decisión del modelo.** Si necesitas una explicación, pide que cite la regla que impide publicar la foto o un dato de su descripción (por ejemplo, `Famous person: YES`). Coteja la cita con el texto que enviaste al modelo. El esquema anterior solo admite `can_be_used`. Para añadir `rule` o `evidence`, amplía el esquema y actualiza el validador. También puedes pedir la explicación en otra solicitud.
