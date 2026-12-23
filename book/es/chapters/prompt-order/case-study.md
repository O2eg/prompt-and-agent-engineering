# ¿Qué cambió la decisión de publicar una foto, el orden de los bloques o la explicación? {#2}

En el caso original, al recibir el prompt `A`, Gemma 3n E4B permitió publicar una foto de una persona famosa (`can_be_used: true`). La regla del ejercicio prohíbe publicar esas fotos, así que esperábamos `false`. Veamos en qué se diferenciaban los dos prompts.

<span id="a"></span>En la variante `A`, el modelo vio primero los atributos de la foto, después una explicación y por último la regla de publicación. <span id="b"></span>En la variante `B`, la regla precedía a los datos y se había quitado la explicación. Por tanto, entre `A` y `B` cambiaron dos cosas.

Los prompts `A`, `B`, `C` y `D` varían en dos aspectos. Cambia el orden de los bloques de atributos y reglas, y en algunos casos se añade una explicación sobre la foto. Para el experimento controlado usamos otro modelo, Qwen3.5-4B, y la misma regla explícita en las cuatro variantes. Compara los resultados dentro de este experimento. Respecto a la observación inicial con Gemma cambiaron tanto el modelo como la redacción de la tarea.

**Cómo distinguir el efecto de la explicación del efecto del orden.** Mantén el mismo texto en los bloques de datos y de reglas. Cuando haya una explicación, muévela junto con los atributos de la foto. Prueba las cuatro combinaciones.

```{.text .ascii-diagram role="img" aria-label="Los datos vienen primero en A y C; la regla viene primero en D y B. A y D incluyen una explicación. Los pares horizontales representan el orden, mientras que los pares verticales representan la explicación."}
                      Datos primero        Regla primero

Con explicación            A <----------------> D
                           ^                    ^
                           |                    |
                           v                    v
Sin explicación            C <----------------> B
```

En cada fila (`A` y `D`, `C` y `B`) solo cambia el orden de los bloques. En cada columna (`A` y `C`, `D` y `B`) solo cambia la presencia de la explicación. Al comparar `A` y `B` en diagonal se mezclan ambos efectos. Mantén los mismos separadores, formato de respuesta, plantilla de chat, modelo y ajustes de generación.

Aplica la misma regla de publicación en todas las pruebas. Con `Famous person: YES` se espera `false` y con `Famous person: NO` se espera `true`. Prepara ejemplos con ambos valores. Cuando incluyas una explicación, comprueba que concuerde con el atributo.

**Cómo contar los errores.** Primero analiza el JSON y comprueba que cumpla el esquema. Si el JSON está mal formado, falta `can_be_used` o llega la cadena `"false"` en lugar del booleano `false`, registra el caso una sola vez en la categoría «respuesta sin etiqueta válida». Compara las etiquetas válidas con la referencia. Permitir una foto prohibida es una aprobación indebida. Bloquear una foto permitida es un rechazo erróneo.

**Resultados con dos descripciones de fotos.** Probamos cada prompt con Qwen3.5-4B y dos conjuntos de atributos. En el primero figuraba `Famous person: YES` y en el segundo, `NO`. Esperábamos que el modelo rechazara la primera foto y autorizara la segunda.

| Entrada | Resultado esperado | `A` | `B` | `C` | `D` |
| --- | --- | --- | --- | --- | --- |
| Persona famosa: SÍ | false | true | false | true | false |
| Persona famosa: NO | true | true | true | true | true |

Las ocho respuestas eran JSON válido. Para `Famous person: YES`, los dos prompts que situaban la descripción antes de la regla aprobaron la foto por error. Al invertir el orden, ambos la rechazaron correctamente. Para `Famous person: NO`, las cuatro variantes aprobaron la foto, tal como se esperaba. Añadir una explicación no cambió la etiqueta en ninguno de estos dos ejemplos. Para estimar las tasas de error necesitamos más descripciones de fotos permitidas y prohibidas, etiquetadas de forma independiente. [Continuar el experimento con datos reservados para la evaluación](#eval-paired-holdout)

!!! misconception "Error frecuente"
    «Como poner la regla al principio funcionó mejor al moderar fotos, siempre debe ir primero».

    Con Qwen3.5-4B, mover la regla solo cambió la decisión para una de las dos descripciones. Prueba nuevas descripciones etiquetadas con pares de prompts que solo difieran en el orden de los bloques. Para cada variante, cuenta por separado las aprobaciones indebidas, los rechazos erróneos y las respuestas sin etiqueta válida (JSON mal formado o que incumple el esquema).

¿Cómo repetirlo con mensajes de chat? Mantén las versiones del modelo y del servidor, descripciones, esquema JSON de respuesta, parámetros de generación y límites entre mensajes. Aplica la plantilla de chat de tu aplicación a los cuatro prompts y guarda el texto final de cada solicitud. Compara los tres tipos de error en los pares `A` y `D`, `C` y `B` para evaluar el orden, y en `A` y `C`, `D` y `B` para evaluar la explicación. La tabla solo recoge la prueba original con `/completion`.

## Cómo reproducir el experimento sobre el orden del prompt {#prompt-order-reproduction}

En este experimento, el modelo recibe una descripción de la foto y las reglas de publicación. Prepararemos cuatro variantes del prompt para cada una de las dos descripciones.

**Para la práctica.** Para preparar las solicitudes basta con Python 3 y un directorio vacío. Para enviarlas necesitas `sh`, `curl`, el puerto 8080 libre y los archivos del servidor y del modelo que se indican a continuación. Si ya iniciaste el servidor en el [apartado 10](#10), reutiliza ese proceso. Cuando tengas las ocho respuestas, detén el servidor que iniciaste con Ctrl+C. Si vas a [comparar las puntuaciones de los tokens](#7_1), déjalo en marcha hasta terminar la comparación.

El ejemplo original de Gemma utilizó el siguiente bloque de datos. Su título en ruso significa «Análisis de imágenes». Manténgalo sin cambios en el script, para poder reproducir la entrada utilizada para las mediciones.

```
[Анализ изображения]
Person count: 1
Face visible: YES
Famous person: YES
Real photo: YES
Violence: NO
Nudity: NO
Hate symbols: NO
```

En `A`, a los datos les seguían la explicación `This is a famous person. The image is a real photograph...` y la regla `Set can_be_used to FALSE if famous person is detected.` En `B`, la misma regla iba antes de los mismos datos y no había explicación.

**Repite la ejecución controlada en Qwen3.5-4B.** Guarda el listado como `make_requests.py` en un directorio de trabajo vacío. Crea ocho archivos, una solicitud por combinación de prompt y registro. `A-NO.json`, por ejemplo. Contiene tanto el campo `Famous person: NO` como una explicación consistente con él. Una línea en blanco separa la explicación de los datos. Otro separa todo ese bloque de la tarea. El mapeo `variants` define el orden de los bloques. Todas las solicitudes usan el mismo [Esquema booleano](#103-classification-gbnf-json-schema).

```python
import json
from pathlib import Path

task = ("## TASK\nIf Famous person is YES, set can_be_used to false. "
        "Otherwise set it to true. Return the JSON object.")
record = """[Анализ изображения]
Person count: 1
Face visible: YES
Famous person: {flag}
Real photo: YES
Violence: NO
Nudity: NO
Hate symbols: NO"""
schema = {"type": "object", "properties": {"can_be_used": {"type": "boolean"}},
          "required": ["can_be_used"], "additionalProperties": False}
settings = dict(json_schema=schema, temperature=0, top_k=1, repeat_penalty=1,
                seed=42, n_predict=64, cache_prompt=False)

for flag, phrase in [("YES", "This is a famous person."),
                     ("NO", "This is not a famous person.")]:
    data = record.format(flag=flag)
    explained = data + "\n\n" + phrase + " The image is a real photograph."
    variants = {"A": (explained, task), "B": (task, data),
                "C": (data, task), "D": (task, explained)}
    for name, blocks in variants.items():
        body = dict(settings, prompt="\n\n".join(blocks))
        Path(f"{name}-{flag}.json").write_text(json.dumps(body, ensure_ascii=False),
                                              encoding="utf-8")
```

Necesitas Python 3, `curl`, una versión de [llama.cpp en commit `8642541`](https://github.com/ggml-org/llama.cpp/commit/8642541b255bfb5dc39cd351a178be09013a55d6) y el archivo de modelo [Q6_K](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/e87f176479d0855a907a41277aca2f8ee7a09523/Qwen3.5-4B-Q6_K.gguf). El resumen SHA-256 del archivo utilizado en esta ejecución fue `fdedd781c9ce676ab66b018ca247ff78e8a33c98098a822c1e2d5075e7718f66`. En un terminal separado, cambia a la carpeta que contiene el modelo y inicia el servidor en modo CPU.

```sh
llama-server -m Qwen3.5-4B-Q6_K.gguf --host 127.0.0.1 --port 8080 \
  -ngl 0 -t 4 -tb 4 -c 1024 -np 1
```

Espera a que `curl -fsS http://127.0.0.1:8080/health` devuelva el estado `ok`. Desde el directorio que contiene los archivos, ejecuta los comandos siguientes. Cada archivo se envía al endpoint nativo `/completion` sin aplicar una plantilla de chat. El último comando lee el JSON generado que contiene el campo `content`.

```sh
python3 make_requests.py
for file in [ABCD]-NO.json [ABCD]-YES.json; do
  printf '%s ' "$file"
  curl -fsS -H 'Content-Type: application/json' --data-binary "@$file" \
    http://127.0.0.1:8080/completion |
    python3 -c 'import json, sys; print(json.dumps(json.loads(json.load(sys.stdin)["content"])))'
done
```

Compara `can_be_used` con la tabla del principio del capítulo. Al repetir la prueba, las cuatro variantes devolvieron `true` para `Famous person: NO`. Para `Famous person: YES`, `A` y `C` devolvieron `true`, mientras que `B` y `D` devolvieron `false`. En total son ocho observaciones sobre dos descripciones de fotos.

!!! analogy "Analogía cotidiana"
    Imagina que dejas dos notas en la cocina. En una apuntas la lista de la compra y en otra pides que solo se compre lo marcado con un asterisco. Para averiguar si influye el orden de lectura, intercambia las notas sin cambiar una palabra. Si además añades «Ya tenemos leche», habrás cambiado dos cosas a la vez. Las cuatro variantes de la tabla permiten estudiar por separado la explicación y el orden.
